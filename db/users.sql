-- Тестовые пользователи (пароль у всех: 12345, хранится в виде SHA-256).
-- Приложение при старте раскладывает их по шардам: шард = id % 2.
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(1,  'ivanov',    '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Иван',    'Иванов',    'ivanov@mail.kz',    '+77011112233', 'Павлодар, ул. Ленина 1');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(2,  'petrova',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Анна',    'Петрова',   'petrova@mail.kz',   '+77012223344', 'Павлодар, ул. Торайгырова 10');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(3,  'sidorov',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Сергей',  'Сидоров',   'sidorov@mail.kz',   '+77013334455', 'Павлодар, ул. Естая 25');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(4,  'akhmetov',  '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Арман',   'Ахметов',   'akhmetov@mail.kz',  '+77014445566', 'Павлодар, ул. Кутузова 5');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(5,  'nurlanova', '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Айгерим', 'Нурланова', 'nurlanova@mail.kz', '+77015556677', 'Павлодар, ул. Сатпаева 40');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(6,  'ivanova',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Ирина',   'Иванова',   'ivanova@mail.kz',   '+77016667788', 'Павлодар, ул. Ленина 15');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(7,  'kim',       '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Дмитрий', 'Ким',       'kim@mail.kz',       '+77017778899', 'Павлодар, ул. Камзина 72');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(8,  'bekova',    '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Динара',  'Бекова',    'bekova@mail.kz',    '+77018889900', 'Павлодар, ул. Луначарского 3');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(9,  'smirnov',   '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Алексей', 'Смирнов',   'smirnov@mail.kz',   '+77019990011', 'Павлодар, ул. Толстого 8');
INSERT IGNORE INTO users (id, login, password, first_name, last_name, email, phone, address) VALUES
(10, 'omarov',    '5994471abb01112afcc18159f6cc74b4f511b99806da59b3caf5a9c173cacfc5', 'Ерлан',   'Омаров',    'omarov@mail.kz',    '+77010001122', 'Павлодар, ул. Академика Бектурова 4');
