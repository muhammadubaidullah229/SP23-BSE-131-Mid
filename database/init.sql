-- ===================================================================
-- EduCore Student Management System — PostgreSQL Initialization Script
-- Project: SP23-BSE-131 | CSC418 DevOps for Cloud Computing
-- ===================================================================

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'Student',
    reg_number VARCHAR(50) DEFAULT 'SP23-BSE-131',
    password_hash VARCHAR(256) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    reg_number VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    department VARCHAR(80) NOT NULL,
    semester VARCHAR(20) NOT NULL DEFAULT '6th',
    cgpa DOUBLE PRECISION NOT NULL DEFAULT 3.5,
    status VARCHAR(20) NOT NULL DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS courses (
    id SERIAL PRIMARY KEY,
    code VARCHAR(20) UNIQUE NOT NULL,
    title VARCHAR(150) NOT NULL,
    credit_hours INTEGER NOT NULL DEFAULT 3,
    instructor VARCHAR(100) NOT NULL,
    department VARCHAR(80) NOT NULL
);

CREATE TABLE IF NOT EXISTS enrollments (
    id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    semester VARCHAR(20) DEFAULT 'Fall 2026',
    grade VARCHAR(15) DEFAULT 'In Progress',
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_students_reg_number ON students(reg_number);
CREATE INDEX IF NOT EXISTS idx_students_department ON students(department);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- Seed initial student directory records
INSERT INTO students (reg_number, full_name, email, department, semester, cgpa, status)
VALUES
    ('SP23-BSE-131', 'Muhammad Ubaidullah', 'sp23-bse-131@university.edu.pk', 'Software Engineering', '6th', 3.82, 'Active'),
    ('FA23-BCS-045', 'Ayesha Tariq', 'fa23-bcs-045@university.edu.pk', 'Computer Science', '6th', 3.65, 'Active'),
    ('SP23-BSE-019', 'Bilal Ahmed', 'sp23-bse-019@university.edu.pk', 'Software Engineering', '6th', 3.41, 'Active'),
    ('FA23-BAI-088', 'Zainab Fatima', 'fa23-bai-088@university.edu.pk', 'Artificial Intelligence', '5th', 3.91, 'Active'),
    ('SP22-BCS-112', 'Usman Khan', 'sp22-bcs-112@university.edu.pk', 'Computer Science', '8th', 3.28, 'Graduated'),
    ('FA23-BCY-034', 'Danish Ali', 'fa23-bcy-034@university.edu.pk', 'Cyber Security', '5th', 3.55, 'Active')
ON CONFLICT (reg_number) DO NOTHING;

-- Seed initial university course offerings
INSERT INTO courses (code, title, credit_hours, instructor, department)
VALUES
    ('CSC418', 'DevOps for Cloud Computing', 3, 'Dr. M. Hasanain Ch', 'Software Engineering'),
    ('CSC339', 'Software Design & Architecture', 3, 'Dr. Farhan Riaz', 'Software Engineering'),
    ('CSC471', 'Distributed Systems & Microservices', 3, 'Prof. Sajjad Mohsin', 'Computer Science'),
    ('AI302', 'Deep Learning & Neural Networks', 4, 'Dr. Samina Khalid', 'Artificial Intelligence'),
    ('SEC410', 'Network Security & Cryptography', 3, 'Engr. Tariq Mehmood', 'Cyber Security')
ON CONFLICT (code) DO NOTHING;
