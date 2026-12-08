-- Таблица пользователей. Создаётся на каждом шарде (shard0 и shard1).
-- id выдаёт основная БД (таблица user_ids), поэтому здесь нет AUTO_INCREMENT.

CREATE TABLE IF NOT EXISTS users (
    id         INT          PRIMARY KEY,
    login      VARCHAR(50)  NOT NULL UNIQUE,
    password   VARCHAR(100) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name  VARCHAR(100) NOT NULL,
    email      VARCHAR(100) NOT NULL,
    phone      VARCHAR(20)  NOT NULL,
    address    VARCHAR(255) NOT NULL,
    INDEX idx_name (first_name, last_name)
) CHARACTER SET utf8mb4;
