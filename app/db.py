"""Общий код для работы с БД (через ProxySQL, с шардами) и кешем Redis.
Используется и REST-сервисом, и сервисом записи из очереди."""
import json
import os
import re
import time
from pathlib import Path

import pymysql
import redis

# ---------- Подключение к БД ----------
# Приложение подключается к ProxySQL. Запросы к пользователям помечаются
# комментарием /* shard_0 */ или /* shard_1 */, по нему ProxySQL выбирает сервер.
# Запросы без комментария идут в основную БД (товары и заказы).

SHARD_COUNT = 2
DB_DIR = Path(__file__).resolve().parent.parent / "db"


def get_conn():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "6033")),
        user=os.getenv("DB_USER", "pizza"),
        password=os.getenv("DB_PASSWORD", "pizza"),
        database=os.getenv("DB_NAME", "pizza"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def shard_of(user_id: int) -> int:
    """Номер шарда по первичному ключу: чётные id на шард 0, нечётные на шард 1."""
    return user_id % SHARD_COUNT


def with_hint(sql, shard):
    return sql if shard is None else f"/* shard_{shard} */ {sql}"


def query(sql, params=(), one=False, shard=None):
    """Выполнить SELECT и вернуть одну строку или список строк."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(with_hint(sql, shard), params)
        return cur.fetchone() if one else cur.fetchall()


def execute(sql, params=(), shard=None):
    """Выполнить INSERT/UPDATE и вернуть id новой записи."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute(with_hint(sql, shard), params)
        return cur.lastrowid


def query_all_shards(sql, params=()):
    """Выполнить запрос на всех шардах и объединить результат."""
    rows = []
    for shard in range(SHARD_COUNT):
        rows.extend(query(sql, params, shard=shard))
    return sorted(rows, key=lambda r: r["id"])


def run_sql_file(name, shard=None):
    for statement in (DB_DIR / name).read_text(encoding="utf-8").split(";"):
        lines = [l for l in statement.splitlines() if not l.strip().startswith("--")]
        sql = "\n".join(lines).strip()
        if sql:
            execute(sql, shard=shard)


def init_database():
    """При старте создаёт таблицы во всех экземплярах СУБД и загружает тестовые данные."""
    for attempt in range(60):
        try:
            for shard in range(SHARD_COUNT):
                query("SELECT 1", shard=shard)
            query("SELECT 1")
            break
        except pymysql.MySQLError:
            print("Жду базы данных...", flush=True)
            time.sleep(2)

    run_sql_file("main.sql")
    for shard in range(SHARD_COUNT):
        run_sql_file("shard.sql", shard=shard)

    # тестовые пользователи: каждый пользователь уходит на свой шард
    text = (DB_DIR / "users.sql").read_text(encoding="utf-8")
    for statement in text.split(";"):
        match = re.search(r"VALUES\s*\((\d+)", statement)
        if match:
            sql = "\n".join(l for l in statement.splitlines() if not l.strip().startswith("--"))
            execute(sql.strip(), shard=shard_of(int(match.group(1))))
    print("Таблицы созданы во всех экземплярах СУБД", flush=True)


# ---------- Кеш (Redis) ----------
# Пользователи кешируются по ключу user:<id> со сроком жизни CACHE_TTL секунд.

CACHE_TTL = int(os.getenv("CACHE_TTL", "60"))
cache = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"),
                    port=int(os.getenv("REDIS_PORT", "6379")), decode_responses=True)


def cache_get_user(user_id: int):
    data = cache.get(f"user:{user_id}")
    return json.loads(data) if data else None


def cache_set_user(user: dict):
    cache.set(f"user:{user['id']}", json.dumps(user, ensure_ascii=False), ex=CACHE_TTL)


USER_FIELDS = "id, login, first_name, last_name, email, phone, address"


def find_user(user_id: int):
    """Пользователь из БД (с нужного шарда) или None."""
    return query(f"SELECT {USER_FIELDS} FROM users WHERE id = %s", (user_id,), one=True,
                 shard=shard_of(user_id))
