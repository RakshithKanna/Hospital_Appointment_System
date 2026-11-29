CREATE DATABASE hospital_db;
USE hospital_db;

CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    password_hash VARCHAR(200) NOT NULL,
    role ENUM('ADMIN', 'RECEPTIONIST') NOT NULL
);

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(60) NOT NULL,
    specialization VARCHAR(50) NOT NULL,
    fee DECIMAL(8,2) NOT NULL CHECK (fee >= 0),
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    slot_minutes INT NOT NULL DEFAULT 15,
    CHECK (slot_minutes IN (10, 15, 20, 30))
);

CREATE TABLE IF NOT EXISTS patients (
    patient_id INT PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(60) NOT NULL,
    phone CHAR(10) NOT NULL,
    dob DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS appointments (
    appt_id INT PRIMARY KEY AUTO_INCREMENT,

    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,

    appt_date DATE NOT NULL,
    slot_time TIME NOT NULL,

    token_no INT NOT NULL,

    status ENUM(
        'BOOKED',
        'COMPLETED',
        'CANCELLED'
    ) NOT NULL DEFAULT 'BOOKED',

    fee_charged DECIMAL(8,2) NULL,

    FOREIGN KEY (patient_id)
        REFERENCES patients(patient_id),

    FOREIGN KEY (doctor_id)
        REFERENCES doctors(doctor_id)
);

CREATE INDEX idx_appointments_doctor_date
ON appointments(doctor_id, appt_date);

CREATE INDEX idx_patients_full_name
ON patients(full_name);

INSERT INTO doctors
(name, specialization, fee, start_time, end_time, slot_minutes)
VALUES
('Arun Kumar', 'Cardiology', 800.00, '09:00', '13:00', 15),
('Priya Sharma', 'Neurology', 1000.00, '10:00', '14:00', 20),
('Rahul Verma', 'Dermatology', 600.00, '09:00', '12:00', 30);

INSERT INTO patients
(full_name, phone, dob)
VALUES
('Karthik', '9876543210', '1995-05-12'),
('Arun', '9876543211', '1990-03-20'),
('Priya', '9876543212', '1988-07-15'),
('Rahul', '9876543213', '2000-01-10'),
('Sneha', '9876543214', '1998-11-25'),
('Vijay', '9876543215', '1985-09-05'),
('Divya', '9876543216', '1992-04-18'),
('Manoj', '9876543217', '1997-12-30');

ALTER TABLE patients
ADD CONSTRAINT uq_patient_identity
UNIQUE (full_name, phone, dob);