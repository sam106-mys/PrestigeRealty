CREATE DATABASE IF NOT EXISTS realestate_db;

CREATE USER IF NOT EXISTS 'realestate'@'localhost' IDENTIFIED BY 'realestate123';
CREATE USER IF NOT EXISTS 'realestate'@'127.0.0.1' IDENTIFIED BY 'realestate123';

GRANT ALL PRIVILEGES ON realestate_db.* TO 'realestate'@'localhost';
GRANT ALL PRIVILEGES ON realestate_db.* TO 'realestate'@'127.0.0.1';

FLUSH PRIVILEGES;
