"""REST-сервис пиццерии: пользователи, меню и заказы. Данные хранятся в MariaDB."""
import hashlib
import os
import re
import time
from pathlib import Path
from typing import List, Literal, Optional

import json

import pymysql
import redis
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from app.openapi30 import to_openapi30

app = FastAPI(
    title="Сервис заказа пиццы",
    description="REST API для работы с пользователями, меню и заказами пиццерии",
    version="1.0.0",
)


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


@app.on_event("startup")
def on_startup():
    init_database()


# ---------- Модели данных ----------

class UserCreate(BaseModel):
    login: str
    password: str
    first_name: str
    last_name: str
    email: str
    phone: str
    address: str


class User(BaseModel):
    id: int
    login: str
    first_name: str
    last_name: str
    email: str
    phone: str
    address: str


class UserUpdate(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: str
    address: str


class ProductCreate(BaseModel):
    name: str
    description: str
    category: str
    size: str
    price: float


class Product(ProductCreate):
    id: int


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int


class OrderCreate(BaseModel):
    user_id: int
    delivery_address: str
    items: List[OrderItemCreate]


class OrderItem(BaseModel):
    product_id: int
    quantity: int
    price: float


class Order(BaseModel):
    id: int
    user_id: int
    status: str
    total_price: float
    delivery_address: str
    created_at: str
    items: List[OrderItem]


class StatusUpdate(BaseModel):
    status: Literal["NEW", "COOKING", "DELIVERING", "DELIVERED", "CANCELLED"]


USER_FIELDS = "id, login, first_name, last_name, email, phone, address"


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")


# ---------- Пользователи ----------

@app.post("/user", response_model=User, status_code=201, tags=["Пользователи"],
          summary="Создание нового пользователя")
def create_user(user: UserCreate):
    if query_all_shards("SELECT id FROM users WHERE login = %s", (user.login,)):
        raise HTTPException(409, "Пользователь с таким логином уже существует")
    password_hash = hashlib.sha256(user.password.encode()).hexdigest()
    new_id = execute("INSERT INTO user_ids VALUES ()")  # новый id из основной БД
    execute(
        "INSERT INTO users (id, login, password, first_name, last_name, email, phone, address) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (new_id, user.login, password_hash, user.first_name, user.last_name,
         user.email, user.phone, user.address),
        shard=shard_of(new_id),
    )
    # сквозная запись: сразу кладём нового пользователя в кеш
    saved = load_user_from_db(new_id)
    cache_set_user(saved)
    return saved


@app.put("/user/{user_id}", response_model=User, tags=["Пользователи"],
         summary="Изменение данных пользователя",
         description="Сквозная запись: изменения сохраняются в БД и сразу обновляются в кеше")
def update_user(user_id: int, user: UserUpdate):
    load_user_from_db(user_id)  # 404, если пользователя нет
    execute(
        "UPDATE users SET first_name = %s, last_name = %s, email = %s, phone = %s, address = %s "
        "WHERE id = %s",
        (user.first_name, user.last_name, user.email, user.phone, user.address, user_id),
        shard=shard_of(user_id),
    )
    saved = load_user_from_db(user_id)
    cache_set_user(saved)
    return saved


@app.get("/user/search", response_model=List[User], tags=["Пользователи"],
         summary="Поиск пользователя по маске имени и фамилии",
         description="Маска: начало имени или фамилии, можно использовать * или %. "
                     "Например first_name=Ив* и last_name=Иван*. Поиск идёт по всем шардам")
def search_users(first_name: str = "*", last_name: str = "*"):
    fn = first_name.replace("*", "%")
    ln = last_name.replace("*", "%")
    return query_all_shards(
        f"SELECT {USER_FIELDS} FROM users WHERE first_name LIKE %s AND last_name LIKE %s", (fn, ln))


@app.get("/user", response_model=User, tags=["Пользователи"],
         summary="Поиск пользователя по логину")
def get_user_by_login(login: str):
    users = query_all_shards(f"SELECT {USER_FIELDS} FROM users WHERE login = %s", (login,))
    if not users:
        raise HTTPException(404, "Пользователь не найден")
    return users[0]


@app.get("/user/{user_id}", response_model=User, tags=["Пользователи"],
         summary="Получение пользователя по идентификатору",
         description="Сквозное чтение: сначала ищем в кеше Redis, если нет, берём из БД "
                     "(с нужного шарда, id % 2) и кладём в кеш. "
                     "Параметр use_cache=false отключает кеш (для сравнения скорости)")
def get_user(user_id: int, use_cache: bool = True):
    if use_cache:
        user = cache_get_user(user_id)
        if user:
            return user
    user = load_user_from_db(user_id)
    if use_cache:
        cache_set_user(user)
    return user


def load_user_from_db(user_id: int):
    user = query(f"SELECT {USER_FIELDS} FROM users WHERE id = %s", (user_id,), one=True,
                 shard=shard_of(user_id))
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    return user


# ---------- Меню (товары) ----------

@app.post("/product", response_model=Product, status_code=201, tags=["Меню"],
          summary="Добавление товара в меню")
def create_product(product: ProductCreate):
    new_id = execute(
        "INSERT INTO products (name, description, category, size, price) VALUES (%s, %s, %s, %s, %s)",
        (product.name, product.description, product.category, product.size, product.price),
    )
    return get_product(new_id)


@app.get("/product", response_model=List[Product], tags=["Меню"],
         summary="Получение списка товаров (меню)")
def list_products(category: Optional[str] = Query(None, description="Например pizza, drink, snack")):
    if category:
        return query("SELECT * FROM products WHERE category = %s", (category,))
    return query("SELECT * FROM products")


@app.get("/product/{product_id}", response_model=Product, tags=["Меню"],
         summary="Получение информации о товаре")
def get_product(product_id: int):
    product = query("SELECT * FROM products WHERE id = %s", (product_id,), one=True)
    if not product:
        raise HTTPException(404, "Товар не найден")
    return product


# ---------- Заказы ----------

def load_order(order_id: int):
    order = query("SELECT * FROM orders WHERE id = %s", (order_id,), one=True)
    if not order:
        raise HTTPException(404, "Заказ не найден")
    order["created_at"] = str(order["created_at"])
    order["items"] = query(
        "SELECT product_id, quantity, price FROM order_items WHERE order_id = %s", (order_id,))
    return order


@app.post("/order", response_model=Order, status_code=201, tags=["Заказы"],
          summary="Создание заказа",
          description="Проверяет пользователя и берёт цены товаров из меню")
def create_order(order: OrderCreate):
    if not order.items:
        raise HTTPException(400, "Заказ должен содержать хотя бы один товар")
    get_user(order.user_id)  # вызов "сервиса пользователей": проверка, что пользователь есть

    total = 0.0
    prices = {}
    for item in order.items:
        if item.quantity <= 0:
            raise HTTPException(400, "Количество должно быть больше нуля")
        product = get_product(item.product_id)  # вызов "сервиса каталога": цена товара
        prices[item.product_id] = float(product["price"])
        total += prices[item.product_id] * item.quantity

    order_id = execute(
        "INSERT INTO orders (user_id, status, total_price, delivery_address) VALUES (%s, 'NEW', %s, %s)",
        (order.user_id, total, order.delivery_address),
    )
    for item in order.items:
        execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
            (order_id, item.product_id, item.quantity, prices[item.product_id]),
        )
    return load_order(order_id)


@app.get("/order", response_model=List[Order], tags=["Заказы"],
         summary="Получение списка заказов пользователя")
def list_orders(user_id: int):
    ids = query("SELECT id FROM orders WHERE user_id = %s ORDER BY id", (user_id,))
    return [load_order(row["id"]) for row in ids]


@app.get("/order/{order_id}", response_model=Order, tags=["Заказы"],
         summary="Получение информации о заказе")
def get_order(order_id: int):
    return load_order(order_id)


@app.put("/order/{order_id}/status", response_model=Order, tags=["Заказы"],
         summary="Изменение статуса заказа")
def update_status(order_id: int, body: StatusUpdate):
    load_order(order_id)
    execute("UPDATE orders SET status = %s WHERE id = %s", (body.status, order_id))
    return load_order(order_id)


# Отдаём спецификацию в формате OpenAPI 3.0 (по заданию)
def custom_openapi():
    if not app.openapi_schema:
        from fastapi.openapi.utils import get_openapi
        schema = get_openapi(title=app.title, version=app.version,
                             description=app.description, routes=app.routes)
        app.openapi_schema = to_openapi30(schema)
    return app.openapi_schema


app.openapi = custom_openapi
