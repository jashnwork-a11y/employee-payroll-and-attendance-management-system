CREATE DATABASE EMPLOYEE_PAYROLL_AND_ATTENDANCE_SYSTEM;
USE EMPLOYEE_PAYROLL_AND_ATTENDANCE_SYSTEM;

-- 2️⃣ Create Employee Table
CREATE TABLE employees (
    emp_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(50),
    designation VARCHAR(50),
    basic_salary DECIMAL(10,2) NOT NULL
);

-- 3️⃣ Create Attendance Table
CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    emp_id INT,
    date DATE,
    status ENUM('Present', 'Absent', 'Leave') DEFAULT 'Absent',
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
);

-- 4️⃣ Create Payroll Table
CREATE TABLE payroll (
    id INT AUTO_INCREMENT PRIMARY KEY,
    emp_id INT,
    month VARCHAR(20),
    total_days INT,
    days_present INT,
    salary DECIMAL(10,2),
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
);

-- 5️⃣ Insert Sample Employees
INSERT INTO employees (name, department, designation, basic_salary)
VALUES
('Aman Sharma', 'IT', 'Developer', 30000.00),
('Simran Kaur', 'HR', 'HR Executive', 28000.00),
('Rohit Verma', 'Finance', 'Accountant', 32000.00);

-- 6️⃣ Mark Attendance Records
INSERT INTO attendance (emp_id, date, status)
VALUES
(1, '2025-10-01', 'Present'),
(1, '2025-10-02', 'Present'),
(1, '2025-10-03', 'Absent'),
(2, '2025-10-01', 'Present'),
(2, '2025-10-02', 'Leave'),
(3, '2025-10-01', 'Present'),
(3, '2025-10-02', 'Present'),
(3, '2025-10-03', 'Present');

-- 7️⃣ View Employee Details
SELECT * FROM employees;

-- 8️⃣ View Attendance
SELECT * FROM attendance;

-- 9️⃣ Calculate Payroll for All Employees (October Example)
INSERT INTO payroll (emp_id, month, total_days, days_present, salary)
SELECT 
    e.emp_id,
    'October' AS month,
    30 AS total_days,
    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS days_present,
    ROUND((e.basic_salary / 30) * SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END), 2) AS salary
FROM employees e
LEFT JOIN attendance a ON e.emp_id = a.emp_id
GROUP BY e.emp_id;

-- 🔟 View Payroll Table
SELECT * FROM payroll;

-- 1️⃣1️⃣ View Monthly Report (Attendance Summary)
SELECT 
    e.name,
    COUNT(a.date) AS total_records,
    SUM(a.status = 'Present') AS days_present,
    SUM(a.status = 'Absent') AS days_absent,
    SUM(a.status = 'Leave') AS days_leave
FROM employees e
LEFT JOIN attendance a ON e.emp_id = a.emp_id
GROUP BY e.emp_id;

-- 1️⃣2️⃣ Generate Salary Slip for Specific Employee (Example: emp_id = 1)
SELECT 
    e.name,
    e.department,
    e.designation,
    p.month,
    p.days_present,
    p.salary AS total_salary
FROM employees e
JOIN payroll p ON e.emp_id = p.emp_id
WHERE e.emp_id = 1;
