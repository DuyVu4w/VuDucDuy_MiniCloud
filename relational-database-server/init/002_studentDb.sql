-- Tạo database mới CHO YÊU CẦU NÂNG CAO
CREATE DATABASE IF NOT EXISTS studentdb;
USE studentdb;

-- Tạo bảng students 
CREATE TABLE IF NOT EXISTS students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(10),
    fullname VARCHAR(100),
    dob DATE,
    major VARCHAR(50)
);

-- Chèn bản ghi mẫu
INSERT INTO students (student_id, fullname, dob, major) VALUES 
('SV001', 'Nguyen Van A', '2002-03-15', 'Computer Science'),
('SV002', 'Tran Thi B', '2001-11-02', 'Data Science'),
('SV003', 'Le Van C', '2002-07-20', 'Cybersecurity'),
('SV004', 'Pham Thi D', '2001-05-10', 'Software Engineering'),
('SV005', 'Hoang Van E', '2002-01-25', 'Information Systems');