# Hospital Appointment System

## 1. Problem Statement

Small hospitals and clinics often manage appointments manually using paper records. This can lead to duplicate bookings, incorrect appointment timings, difficulty managing patient queues and unreliable records of previous visits.

The Hospital Appointment System is a command-line application developed using Python and MySQL to automate patient registration, doctor management, appointment scheduling, patient queues and consultation fee recording.

The system uses database transactions and row locking to prevent double booking and implements a queue data structure to manage waiting patients efficiently.

## 2. Project Objectives

- Automate hospital appointment management.
- Prevent duplicate and invalid appointment bookings.
- Maintain patient records and appointment history.
- Implement secure authentication and role-based authorization.
- Maintain data consistency using database transactions.
- Manage patient waiting queues using data structures.
- Generate useful reports using SQL.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application and business logic |
| MySQL | Database management |
| MySQL Connector | Python–MySQL communication |
| Python-dotenv | Environment variable management |
| Collections.deque | Patient waiting queue |
| Hashlib | Password hashing |
| VS Code | Code development |
| MySQL Workbench | Database development |
| Git and GitHub | Version control |

## 4. Application Features

### Authentication and User Management

- First-run ADMIN account creation.
- Username and password authentication.
- Salted password hashing using PBKDF2 and SHA-256.
- Role-based access control.
- User creation and management.

### Patient Management

- Register patients.
- Search patients by name or phone number.
- View patient appointment history.
- Prevent duplicate patient registration.

### Doctor Management

- Add and view doctors.
- Update consultation fees.
- Update working hours.
- Configure appointment slot duration.

### Appointment Management

- Generate appointment slots automatically.
- Display available slots.
- Book appointments.
- Cancel appointments.
- Reschedule appointments.
- View doctor schedules.
- Generate appointment token numbers.

### Patient Queue Management

- Patient check-in.
- First In, First Out waiting queue.
- Call the next patient.
- Complete appointments.
- Record consultation fees.

### Reports and Analytics

- Doctor's appointment schedule.
- Appointment counts per doctor by status.
- Frequent patients with two or more completed visits.
- DSA performance demonstration.

## 5. User Roles

| Feature | ADMIN | RECEPTIONIST |
|---|---|---|
| User management | Yes | No |
| Doctor management | Yes | No |
| Patient management | Yes | Yes |
| Appointment management | Yes | Yes |
| Queue management | Yes | Yes |
| Analytics reports | Yes | No |
| DSA demonstration | Yes | No |

## 6. Database Design

Database name: `hospital_db`

The database contains four tables.

| Table | Purpose | Primary Key |
|---|---|---|
| users | Authentication and user roles | user_id |
| doctors | Doctor details and working hours | doctor_id |
| patients | Patient information | patient_id |
| appointments | Appointment and consultation records | appt_id |

### Relationships

- One doctor can have many appointments.
- One patient can have many appointments.
- Each appointment belongs to one doctor and one patient.
- The users table is independent and is used for authentication.

### ER Diagram

![ER Diagram](screenshots/er_diagram.png)

## 7. Project Structure

| File | Description |
|---|---|
| main.py | Application entry point and menus |
| features.py | Business logic and application functions |
| reports.py | SQL reports and DSA demonstration |
| helpers.py | Input validation, password hashing and slot generation |
| db.py | Database connection and query helpers |
| schema.sql | Database structure, constraints and sample data |
| requirements.txt | Required Python packages |
| .env.example | Database configuration template |
| .gitignore | Files excluded from Git |
| README.md | Project documentation |

## 8. Business Rules

1. Appointment slots are generated according to the doctor's working hours and slot duration.
2. Appointments can be booked from today up to 30 days in advance.
3. A booked slot cannot be booked again for the same doctor and date.
4. A patient cannot have another booked or completed appointment with the same doctor on the same date.
5. Token numbers are generated using the highest existing token number plus one.
6. Only BOOKED appointments can be cancelled, rescheduled or completed.
7. When an appointment is completed, the doctor's current consultation fee is stored in fee_charged.

Cancelled appointments are retained for historical records, and their slots can be booked again.

## 9. Database Transactions

Appointment booking uses a MySQL transaction with row locking to prevent simultaneous bookings from creating conflicting appointments.

The booking process:

1. Start a transaction.
2. Lock the selected doctor's row using SELECT FOR UPDATE.
3. Validate appointment availability.
4. Check for duplicate patient appointments.
5. Generate the next token number.
6. Insert the appointment.
7. Commit the transaction.

If any operation fails, the transaction is rolled back.

Rescheduling cancels the original appointment and creates a new appointment within the same transaction. If the new booking fails, rollback preserves the original appointment.

## 10. Data Structures and Algorithms

### Queue Data Structure

The patient waiting queue is implemented using Python's collections.deque.

The queue follows the FIFO principle, where the patient who checks in first is called first within the doctor's queue.

### Time Complexity

| Operation | Time Complexity |
|---|---|
| Deque append() | O(1) |
| Deque popleft() | O(1) |
| List pop(0) | O(n) |
| Set membership | O(1) average |
| Appointment slot generation | O(n) |

The slot-generation algorithm creates each valid appointment slot by repeatedly adding the doctor's slot duration to the starting time.

If n represents the number of generated slots:

- Time complexity: O(n)
- Space complexity: O(n)

### DSA Performance Comparison

Number of elements tested: 100,000

| Operation | Actual execution time (seconds) | Single removal | Removing all elements |
|---|---|---|---|
| list.pop(0) | To be recorded | O(n) | O(n²) |
| deque.popleft() | To be recorded | O(1) | O(n) |

The deque is more efficient for removing elements from the front because it does not require shifting all remaining elements.

## 11. Security Features

- Salted password hashing.
- Parameterized SQL queries to reduce SQL injection risks.
- Role-based authorization.
- Database credentials stored in environment variables.
- Input validation.
- Database constraints and foreign keys.
- Transaction-based appointment management.

## 12. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- MySQL Server 8.0.16 or later.
- MySQL Workbench.
- Git.

### Setup Instructions

1. Clone the GitHub repository.
2. Open the project folder in VS Code.
3. Install the required Python packages:

       python -m pip install -r requirements.txt

4. Open schema.sql in MySQL Workbench and execute it once to create the database, tables and sample records.
5. Create a .env file using .env.example as a template.
6. Configure the MySQL connection details:

       DB_HOST=localhost
       DB_USER=root
       DB_PASSWORD=your_password
       DB_NAME=hospital_db

7. Run the application:

       python main.py

8. Create the first ADMIN account when prompted.
9. Log in and use the application.

The actual .env file must never be uploaded to GitHub.

## 13. Test Cases

| Test | Input | Expected Result | Actual Result | Pass/Fail |
|---|---|---|---|---|
| Valid login | Correct credentials | Login successful | Pending | Pending |
| Invalid login | Incorrect password | Login rejected | Pending | Pending |
| Double booking | Same doctor, date and slot | Second booking rejected | Pending | Pending |
| Past date | Yesterday's date | Booking rejected | Pending | Pending |
| Invalid slot | 09:07 for 15-minute slots | Booking rejected | Pending | Pending |
| Duplicate appointment | Same patient, doctor and date | Second booking rejected | Pending | Pending |
| Token generation | Three bookings on an unused doctor/date | Tokens 1, 2 and 3 | Pending | Pending |
| Cancel completed appointment | Completed appointment ID | Cancellation rejected | Pending | Pending |
| Rescheduling rollback | Occupied new slot | Original remains BOOKED | Pending | Pending |
| Appointment completion | Valid called appointment | Doctor's fee recorded | Pending | Pending |
| Duplicate check-in | Same appointment twice | Check-in rejected | Pending | Pending |
| FIFO queue | Three checked-in patients | Called in check-in order | Pending | Pending |

## 14. Application Screenshots

### Login Screen

![Login Screen](screenshots/login screen.png)

### ADMIN Menu

![ADMIN Menu](screenshots/admin_menu.png)

### Patient Management

![Patient Management](screenshots/patient_management.png)

### Doctor Management

![Doctor Management](screenshots/doctor_management.png)

### Appointment Booking

![Appointment Booking](screenshots/appointment_booking.png)

### Patient Queue

![Patient Queue](screenshots/patient_queue.png)

### SQL Reports

![SQL Reports](screenshots/reports.png)

### DSA Performance Demonstration

![DSA Performance Demonstration](screenshots/dsa_performance.png)


## 15. Limitations

- The application uses a command-line interface.
- Patient queues are stored in memory and are lost when the application closes.
- Separate application instances do not share their waiting queues.
- Rescheduling currently supports changing the date and time while retaining the same doctor.
- Doctor timing changes are restricted when active appointments exist.
- The application does not provide online payments or appointment notifications.

## 16. Future Improvements

- Develop a graphical user interface.
- Develop a web-based appointment system.
- Store waiting queue information permanently in the database.
- Implement appointment reminders through email or SMS.
- Add online consultation fee payments.
- Introduce advanced hospital analytics.

## 17. Conclusion

The Hospital Appointment System demonstrates the practical integration of Python, MySQL, database management, cybersecurity principles and data structures.

The project addresses appointment scheduling problems through input validation, relational database design, transaction management, row locking and efficient queue operations.

## 18. Author

Name: [Your name]

Project: Python and MySQL Mini Project

Version: 1.0 (planned release)
