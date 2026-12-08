# Компонентная архитектура
<!-- Состав и взаимосвязи компонентов системы между собой и внешними системами с указанием протоколов, ключевые технологии, используемые для реализации компонентов.
Диаграмма контейнеров C4 и текстовое описание.
-->
## Компонентная диаграмма

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

AddElementTag("microService", $shape=EightSidedShape(), $bgColor="CornflowerBlue", $fontColor="white", $legendText="microservice")
AddElementTag("storage", $shape=RoundedBoxShape(), $bgColor="lightSkyBlue", $fontColor="white")

Person(client, "Клиент")
Person(staff, "Сотрудник пиццерии")

System_Ext(web_site, "Клиентский веб-сайт / приложение", "HTML, CSS, JavaScript, React", "Веб-интерфейс")
System_Ext(payment, "Платёжная система", "REST", "Приём оплаты")
System_Ext(notify, "Сервис уведомлений", "REST", "SMS / push")

System_Boundary(pizza_system, "Сервис заказа пиццы") {
   Container(user_service, "Сервис пользователей", "C++, POCO", "Регистрация и поиск клиентов", $tags = "microService")
   Container(catalog_service, "Сервис каталога", "C++, POCO", "Управление меню (товарами)", $tags = "microService")
   Container(order_service, "Сервис заказов", "C++, POCO", "Оформление заказов и смена статусов", $tags = "microService")
   ContainerDb(db, "База данных", "MariaDB", "Хранение пользователей, товаров и заказов", $tags = "storage")
}

Rel(client, web_site, "Регистрация, просмотр меню, оформление и отслеживание заказов")
Rel(staff, web_site, "Ведение меню, изменение статусов заказов")

Rel(web_site, user_service, "Работа с пользователями", "REST HTTP /user")
Rel(web_site, catalog_service, "Работа с меню", "REST HTTP /product")
Rel(web_site, order_service, "Работа с заказами", "REST HTTP /order")

Rel(order_service, user_service, "Проверка существования пользователя", "REST HTTP /user")
Rel(order_service, catalog_service, "Получение цен товаров", "REST HTTP /product")
Rel(order_service, payment, "Оплата заказа", "REST HTTPS")
Rel(order_service, notify, "Уведомление о смене статуса", "REST HTTPS")

Rel(user_service, db, "INSERT/SELECT/UPDATE", "SQL")
Rel(catalog_service, db, "INSERT/SELECT/UPDATE", "SQL")
Rel(order_service, db, "INSERT/SELECT/UPDATE", "SQL")

SHOW_LEGEND()
@enduml
```

## Список компонентов

### Сервис пользователей
**API**:
- Создание нового пользователя — `POST /user`
  - Входные параметры: login, пароль, имя, фамилия, email, телефон, адрес доставки
  - Выходные параметры: идентификатор пользователя
- Поиск пользователя по логину — `GET /user?login={login}`
  - Входные параметры: login
  - Выходные параметры: идентификатор, имя, фамилия, email, телефон, адрес доставки
- Поиск пользователя по маске имени и фамилии — `GET /user/search?first_name={mask}&last_name={mask}`
  - Входные параметры: маска имени, маска фамилии
  - Выходные параметры: массив пользователей (идентификатор, login, имя, фамилия, email, телефон)
- Получение пользователя по идентификатору — `GET /user/{id}` (используется сервисом заказов)
  - Входные параметры: идентификатор пользователя
  - Выходные параметры: login, имя, фамилия, email, телефон, адрес доставки

### Сервис каталога
**API**:
- Добавление товара в меню — `POST /product`
  - Входные параметры: название, описание, категория, размер, цена
  - Выходные параметры: идентификатор товара
- Получение списка товаров (меню) — `GET /product`
  - Входные параметры: категория (необязательно)
  - Выходные параметры: массив товаров (идентификатор, название, описание, категория, размер, цена)
- Получение информации о товаре — `GET /product/{id}` (используется сервисом заказов)
  - Входные параметры: идентификатор товара
  - Выходные параметры: название, описание, категория, размер, цена

### Сервис заказов
**API**:
- Создание заказа — `POST /order`
  - Входные параметры: идентификатор пользователя, список позиций (идентификатор товара, количество), адрес доставки
  - Выходные параметры: идентификатор заказа, итоговая сумма
  - Вызовы: сервис пользователей (проверка пользователя), сервис каталога (цены товаров)
- Получение списка заказов пользователя — `GET /order?user_id={id}`
  - Входные параметры: идентификатор пользователя
  - Выходные параметры: массив заказов (идентификатор, дата, сумма, статус)
- Получение информации о заказе — `GET /order/{id}`
  - Входные параметры: идентификатор заказа
  - Выходные параметры: пользователь, позиции заказа (товар, количество, цена), сумма, адрес доставки, статус, дата создания
- Изменение статуса заказа — `PUT /order/{id}/status`
  - Входные параметры: идентификатор заказа, новый статус (NEW, COOKING, DELIVERING, DELIVERED, CANCELLED)
  - Выходные параметры: отсутствуют

### Модель данных
```plantuml
@startuml

class User {
  id
  login
  password
  first_name
  last_name
  email
  phone
  address
}

class Product {
  id
  name
  description
  category
  size
  price
}

class Order {
  id
  user_id
  status
  total_price
  delivery_address
  created_at
}

class OrderItem {
  id
  order_id
  product_id
  quantity
  price
}

User "1" -- "0..*" Order
Order "1" -- "1..*" OrderItem
Product "1" -- "0..*" OrderItem

@enduml
```

| Сущность | Описание |
|----------|----------|
| User | Клиент пиццерии |
| Product | Товар в меню (пицца, напиток и т.п.) |
| Order | Заказ клиента со статусом и суммой |
| OrderItem | Позиция заказа: какой товар и сколько штук; цена фиксируется на момент заказа |
