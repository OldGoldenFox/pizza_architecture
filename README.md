# Сервис заказа пиццы. Архитектура современных ИС

Практическая работа по дисциплине «Архитектура современных информационных систем».

## Задание 1: Проектирование программной системы (C4, PlantUML)

| Файл | Содержание |
|------|------------|
| [task.md](task.md) | Описание задания |
| [context.md](context.md) | Контекстная диаграмма C4 (уровень C1) |
| [components.md](components.md) | Контейнерная диаграмма C4 (уровень C2), API сервисов, модель данных |

## Задание 2: Stateful сервис (REST + MariaDB)

REST-сервис на Python (FastAPI), данные хранятся в MariaDB.

| Файл | Содержание |
|------|------------|
| [app/main.py](app/main.py) | Код REST-сервиса |
| [db/init.sql](db/init.sql) | Скрипт создания БД, таблиц и тестовых данных |
| [index.yaml](index.yaml) | Спецификация API в формате OpenAPI 3.0 |
| [Dockerfile](Dockerfile) | Сборка образа сервиса |
| [docker-compose.yml](docker-compose.yml) | Запуск сервиса вместе с MariaDB |

### Таблицы БД

* `users` - пользователи (клиенты)
* `products` - товары (меню)
* `orders` - заказы
* `order_items` - позиции заказа

### Запуск

```
docker compose up --build
```

После запуска откройте в браузере http://localhost:8080/docs. Там можно выполнить любой запрос кнопкой «Try it out».

Остановка: `Ctrl+C`, затем `docker compose down`.

### Основные запросы

| Метод | Адрес | Что делает |
|-------|-------|------------|
| POST | /user | Создание пользователя |
| GET | /user?login=ivanov | Поиск пользователя по логину |
| GET | /user/search?first_name=И*&last_name=Иван* | Поиск по маске имени и фамилии |
| GET | /user/{id} | Пользователь по id |
| POST | /product | Добавление товара в меню |
| GET | /product | Меню (можно фильтр ?category=pizza) |
| GET | /product/{id} | Товар по id |
| POST | /order | Создание заказа |
| GET | /order?user_id=1 | Заказы пользователя |
| GET | /order/{id} | Заказ по id |
| PUT | /order/{id}/status | Изменение статуса заказа |

Тестовые пользователи: ivanov, petrova, sidorov, akhmetov и другие (пароль у всех 12345).
