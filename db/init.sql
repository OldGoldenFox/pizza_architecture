-- Создание таблиц и тестовые данные для сервиса заказа пиццы

SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS pizza CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pizza;

CREATE TABLE IF NOT EXISTS users (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    login      VARCHAR(50)  NOT NULL UNIQUE,
    password   VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name  VARCHAR(100) NOT NULL,
    email      VARCHAR(100) NOT NULL,
    phone      VARCHAR(20)  NOT NULL,
    address    VARCHAR(255) NOT NULL,
    INDEX idx_name (first_name, last_name)
) CHARACTER SET utf8mb4;

CREATE TABLE IF NOT EXISTS products (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100)  NOT NULL,
    description VARCHAR(255)  NOT NULL,
    category    VARCHAR(50)   NOT NULL,
    size        VARCHAR(20)   NOT NULL,
    price       DECIMAL(10,2) NOT NULL
) CHARACTER SET utf8mb4;

CREATE TABLE IF NOT EXISTS orders (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    user_id          INT           NOT NULL,
    status           VARCHAR(20)   NOT NULL DEFAULT 'NEW',
    total_price      DECIMAL(10,2) NOT NULL,
    delivery_address VARCHAR(255)  NOT NULL,
    created_at       DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
) CHARACTER SET utf8mb4;

CREATE TABLE IF NOT EXISTS order_items (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    order_id   INT           NOT NULL,
    product_id INT           NOT NULL,
    quantity   INT           NOT NULL,
    price      DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id)   REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
) CHARACTER SET utf8mb4;

-- Тестовые пользователи (пароль у всех: 12345, хранится в виде SHA-256)
INSERT INTO users (login, password, first_name, last_name, email, phone, address) VALUES
('ivanov',    '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Иван',     'Иванов',     'ivanov@mail.kz',    '+77011112233', 'Павлодар, ул. Ленина 1'),
('petrova',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Анна',     'Петрова',    'petrova@mail.kz',   '+77012223344', 'Павлодар, ул. Торайгырова 10'),
('sidorov',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Сергей',   'Сидоров',    'sidorov@mail.kz',   '+77013334455', 'Павлодар, ул. Естая 25'),
('akhmetov',  '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Арман',    'Ахметов',    'akhmetov@mail.kz',  '+77014445566', 'Павлодар, ул. Кутузова 5'),
('nurlanova', '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Айгерим',  'Нурланова',  'nurlanova@mail.kz', '+77015556677', 'Павлодар, ул. Сатпаева 40'),
('ivanova',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Ирина',    'Иванова',    'ivanova@mail.kz',   '+77016667788', 'Павлодар, ул. Ленина 15'),
('kim',       '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Дмитрий',  'Ким',        'kim@mail.kz',       '+77017778899', 'Павлодар, ул. Камзина 72'),
('bekova',    '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Динара',   'Бекова',     'bekova@mail.kz',    '+77018889900', 'Павлодар, ул. Луначарского 3'),
('smirnov',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Алексей',  'Смирнов',    'smirnov@mail.kz',   '+77019990011', 'Павлодар, ул. Толстого 8'),
('omarov',    '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Ерлан',    'Омаров',     'omarov@mail.kz',    '+77010001122', 'Павлодар, ул. Академика Бектурова 4');

-- Тестовые товары (меню)
INSERT INTO products (name, description, category, size, price) VALUES
('Пепперони',        'Пикантная пепперони, моцарелла, томатный соус', 'pizza', '30 см', 2990.00),
('Маргарита',        'Моцарелла, томаты, итальянские травы',          'pizza', '30 см', 2490.00),
('Четыре сыра',      'Моцарелла, чеддер, пармезан, блю чиз',          'pizza', '30 см', 3290.00),
('Ветчина и грибы',  'Ветчина, шампиньоны, моцарелла',                'pizza', '30 см', 2890.00),
('Барбекю',          'Курица, бекон, лук, соус барбекю',              'pizza', '30 см', 3390.00),
('Кола',             'Газированный напиток',                          'drink', '0.5 л', 590.00),
('Морс',             'Клюквенный морс',                               'drink', '0.5 л', 690.00),
('Картофель из печи','Запечённый картофель с травами',                'snack', 'стандарт', 990.00);

-- Тестовые заказы
INSERT INTO orders (user_id, status, total_price, delivery_address) VALUES
(1, 'DELIVERED', 6570.00, 'Павлодар, ул. Ленина 1'),
(2, 'COOKING',   3290.00, 'Павлодар, ул. Торайгырова 10'),
(1, 'NEW',       2490.00, 'Павлодар, ул. Ленина 1');

INSERT INTO order_items (order_id, product_id, quantity, price) VALUES
(1, 1, 2, 2990.00),
(1, 6, 1, 590.00),
(2, 3, 1, 3290.00),
(3, 2, 1, 2490.00);
