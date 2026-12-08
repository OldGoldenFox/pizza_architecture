"""Сервис записи: читает команды из Kafka (топик user-commands) и сохраняет их в БД.

Команды присылает REST-сервис (app/main.py):
  {"action": "create", "user": {...}}  - новый пользователь
  {"action": "update", "user": {...}}  - изменение пользователя

Пользователь пишется на свой шард (id % 2), после этого обновляется кеш Redis.
"""
import json
import os
import time

from confluent_kafka import Consumer, KafkaError
from confluent_kafka.admin import AdminClient, NewTopic

from app.db import cache_set_user, execute, find_user, init_database, shard_of

KAFKA_SERVERS = os.getenv("KAFKA_SERVERS", "localhost:9092")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "user-commands")


def save_user(action: str, user: dict):
    shard = shard_of(user["id"])
    if action == "create":
        # INSERT IGNORE: если сообщение придёт повторно, дубль не создастся
        execute(
            "INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (user["id"], user["login"], user["password"], user["first_name"], user["last_name"],
             user["email"], user["phone"], user["address"]),
            shard=shard,
        )
    elif action == "update":
        execute(
            "UPDATE users SET first_name = %s, last_name = %s, email = %s, phone = %s, address = %s "
            "WHERE id = %s",
            (user["first_name"], user["last_name"], user["email"], user["phone"], user["address"],
             user["id"]),
            shard=shard,
        )
    else:
        print(f"Неизвестная команда: {action}", flush=True)
        return

    saved = find_user(user["id"])
    if saved:
        cache_set_user(saved)  # сквозная запись в кеш
    print(f"{action}: пользователь {user['id']} сохранён на шард {shard}", flush=True)


def create_topic():
    admin = AdminClient({"bootstrap.servers": KAFKA_SERVERS})
    for attempt in range(60):
        try:
            if KAFKA_TOPIC in admin.list_topics(timeout=5).topics:
                return
            admin.create_topics([NewTopic(KAFKA_TOPIC, num_partitions=1, replication_factor=1)])
            time.sleep(2)
        except Exception:
            print("Жду Kafka...", flush=True)
            time.sleep(2)


def main():
    init_database()
    create_topic()

    consumer = Consumer({
        "bootstrap.servers": KAFKA_SERVERS,
        "group.id": "user-writer",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    })
    consumer.subscribe([KAFKA_TOPIC])
    print(f"Читаю топик {KAFKA_TOPIC}", flush=True)

    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            if msg.error().code() != KafkaError._PARTITION_EOF:
                print(f"Ошибка Kafka: {msg.error()}", flush=True)
            continue
        try:
            command = json.loads(msg.value().decode("utf-8"))
            action, user = command["action"], command["user"]
        except (ValueError, KeyError):
            print("Пропускаю сообщение в неверном формате", flush=True)
            consumer.commit(msg)
            continue

        # если БД временно недоступна, повторяем, пока не получится
        while True:
            try:
                save_user(action, user)
                break
            except Exception as error:
                print(f"Не удалось сохранить, повтор через 2 сек: {error}", flush=True)
                time.sleep(2)
        consumer.commit(msg)  # подтверждаем сообщение только после записи в БД


if __name__ == "__main__":
    main()
