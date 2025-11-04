CREATE DATABASE IF NOT EXISTS dormitory_db;
USE dormitory_db;

-- Bảng ký túc xá
CREATE TABLE dormitory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_name VARCHAR(100) NOT NULL,
    capacity INT NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Bảng sinh viên (dormitory_id có thể NULL)
CREATE TABLE student (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    dormitory_id INT NULL,
    FOREIGN KEY (dormitory_id) REFERENCES dormitory(id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

