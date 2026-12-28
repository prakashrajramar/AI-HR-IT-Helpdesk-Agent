-- AssistIQ demo schema for a fresh PostgreSQL database.
-- Docker Compose runs role.sql and tickets.sql separately.
BEGIN;
CREATE TABLE employees (
    employee_id VARCHAR(10) PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL,
    designation VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    joining_date DATE NOT NULL
);

CREATE TABLE leave_balances (
    employee_id VARCHAR(10) PRIMARY KEY REFERENCES employees(employee_id),
    total_leaves INT NOT NULL CHECK (total_leaves >= 0),
    used_leaves INT NOT NULL DEFAULT 0,
    remaining_leaves INT GENERATED ALWAYS AS (total_leaves - used_leaves) STORED,
    CHECK (used_leaves BETWEEN 0 AND total_leaves)
);

CREATE TABLE support_tickets (
    ticket_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id VARCHAR(10) NOT NULL REFERENCES employees(employee_id),
    category VARCHAR(20) NOT NULL CHECK (category IN ('HR','IT')),
    issue TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'Open',
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO employees (employee_id, employee_name, department, designation, email, joining_date)
VALUES
('E101','Arjun Kumar','Engineering','Software Engineer','arjun@example.com','2023-01-15'),
('E102','Priya Sharma','HR','HR Executive','priya@example.com','2022-06-10'),
('E103','Karthik Raj','Finance','Financial Analyst','karthik@example.com','2023-03-20'),
('E104','Divya Ravi','Marketing','Marketing Executive','divya@example.com','2024-02-12'),
('E105','Rahul Singh','IT','IT Administrator','rahul@example.com','2022-09-05');

INSERT INTO leave_balances (employee_id, total_leaves, used_leaves)
VALUES ('E101',20,8), ('E102',20,12), ('E103',20,5), ('E104',20,14), ('E105',20,10);
COMMIT;
