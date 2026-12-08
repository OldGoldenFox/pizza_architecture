-- Основная БД: товары, заказы и генератор id пользователей.
-- Скрипт выполняется приложением при старте (можно запускать повторно).

CREATE TABLE IF NOT EXISTS user_ids (
    id INT AUTO_INCREMENT PRIMARY KEY
) AUTO_INCREMENT = 11 CHARACTER SET utf8mb4;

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
    INDEX idx_user (user_id)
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

-- Тестовые товары (меню)
INSERT IGNORE INTO products (id, name, description, category, size, price) VALUES
(1, 'Пепперони',         'Пикантная пепперони, моцарелла, томатный соус', 'pizza', '30 см', 2990.00),
(2, 'Маргарита',         'Моцарелла, томаты, итальянские травы',          'pizza', '30 см', 2490.00),
(3, 'Четыре сыра',       'Моцарелла, чеддер, пармезан, блю чиз',          'pizza', '30 см', 3290.00),
(4, 'Ветчина и грибы',   'Ветчина, шампиньоны, моцарелла',                'pizza', '30 см', 2890.00),
(5, 'Барбекю',           'Курица, бекон, лук, соус барбекю',              'pizza', '30 см', 3390.00),
(6, 'Кола',              'Газированный напиток',                          'drink', '0.5 л', 590.00),
(7, 'Морс',              'Клюквенный морс',                               'drink', '0.5 л', 690.00),
(8, 'Картофель из печи', 'Запечённый картофель с травами',                'snack', 'стандарт', 990.00);

-- Тестовые заказы
INSERT IGNORE INTO orders (id, user_id, status, total_price, delivery_address) VALUES
(1, 1, 'DELIVERED', 6570.00, 'Павлодар, ул. Ленина 1'),
(2, 2, 'COOKING',   3290.00, 'Павлодар, ул. Торайгырова 10'),
(3, 1, 'NEW',       2490.00, 'Павлодар, ул. Ленина 1');

INSERT IGNORE INTO order_items (id, order_id, product_id, quantity, price) VALUES
(1, 1, 1, 2, 2990.00),
(2, 1, 6, 1, 590.00),
(3, 2, 3, 1, 3290.00),
(4, 3, 2, 1, 2490.00);
