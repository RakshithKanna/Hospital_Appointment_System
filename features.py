from helpers import (
    get_positive_int,
    get_non_empty_text,
    get_valid_time
)
from datetime import datetime, date
import mysql.connector
from db import execute

from db import execute, fetch_all
from db import execute, fetch_one, fetch_all

from decimal import Decimal, InvalidOperation
import re

from getpass import getpass
from helpers import hash_password

from helpers import generate_slots, get_appointment_date

from datetime import datetime, date, timedelta
from db import get_connection, execute, fetch_one, fetch_all
from helpers import (
    hash_password,
    generate_slots,
    get_appointment_date
)
from collections import deque

from getpass import getpass
from helpers import hash_password, verify_password
from db import fetch_one, fetch_all, execute, get_connection

patient_queues = {}
checked_in = set()
called_patients = set()
queue_date = date.today()


def register_patient():
    print("\n===== REGISTER NEW PATIENT =====")

    # Get and validate the patient's name
    while True:
        full_name = input("Patient name: ").strip()

        if not full_name or len(full_name) > 60:
            print("Name must contain 1-60 characters.")
        else:
            break

    # Get and validate the phone number
    while True:
        phone = input("Phone number: ").strip()

        if len(phone) != 10 or not phone.isdigit():
            print("Enter a valid 10-digit phone number.")
        else:
            break

    # Get and validate date of birth
    while True:
        dob_input = input("Date of birth (YYYY-MM-DD): ").strip()

        try:
            dob = datetime.strptime(dob_input, "%Y-%m-%d").date()

            if dob >= date.today():
                print("Date of birth must be in the past.")
            else:
                break

        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")

    try:
        existing_patient = fetch_one(
            """
            SELECT patient_id
            FROM patients
            WHERE full_name = %s
            AND phone = %s
            AND dob = %s""",
            (full_name, phone, dob))
        if existing_patient:
            print("Patient is already registered.")
            print("Existing Patient ID:",existing_patient["patient_id"])
            return
        execute(
            """
            INSERT INTO patients (full_name, phone, dob)
            VALUES (%s, %s, %s)
            """,
            (full_name, phone, dob)
        )

        print("\nPatient registered successfully!")

    except mysql.connector.Error as error:
        print("Unable to register patient:", error)


def search_patient():
    print("\n===== SEARCH PATIENT =====")

    search_term = input(
        "Enter patient name or phone number: "
    ).strip()

    if not search_term:
        print("Search value cannot be empty.")
        return

    try:
        patients = fetch_all(
            """
            SELECT patient_id, full_name, phone, dob
            FROM patients
            WHERE full_name LIKE %s
               OR phone LIKE %s
            ORDER BY full_name
            """,
            (f"%{search_term}%", f"%{search_term}%")
        )

        if not patients:
            print("\nNo patients found.")
            return

        print("\n===== SEARCH RESULTS =====")

        for patient in patients:
            print("--------------------------------")
            print("Patient ID:", patient["patient_id"])
            print("Name:", patient["full_name"])
            print("Phone:", patient["phone"])
            print("Date of Birth:", patient["dob"])

        print("--------------------------------")
        print("Total patients found:", len(patients))

    except mysql.connector.Error as error:
        print("Unable to search patients:", error)


def view_patient_history():
    
    print("\n===== PATIENT VISIT HISTORY =====")

    patient_id_input = input("Enter patient ID: ").strip()

    if not patient_id_input.isdigit() or int(patient_id_input) <= 0:
        print("Please enter a valid patient ID.")
        return

    patient_id = int(patient_id_input)

    try:
        # Check whether the patient exists
        patient = fetch_one(
            """
            SELECT patient_id, full_name, phone
            FROM patients
            WHERE patient_id = %s
            """,
            (patient_id,)
        )

        if patient is None:
            print("Patient not found.")
            return

        print("\nPatient Name:", patient["full_name"])
        print("Patient ID:", patient["patient_id"])
        print("Phone:", patient["phone"])

        # Retrieve appointment history using JOIN
        appointments = fetch_all(
            """
            SELECT
                a.appt_id,
                d.name AS doctor_name,
                d.specialization,
                a.appt_date,
                a.slot_time,
                a.token_no,
                a.status,
                a.fee_charged
            FROM appointments AS a
            JOIN doctors AS d
                ON a.doctor_id = d.doctor_id
            WHERE a.patient_id = %s
            ORDER BY a.appt_date DESC, a.slot_time DESC
            """,
            (patient_id,)
        )

        if not appointments:
            print("\nThis patient has no appointment history.")
            return

        print("\n===== APPOINTMENT HISTORY =====")

        for appointment in appointments:
            print("--------------------------------")
            print("Appointment ID:", appointment["appt_id"])
            print("Doctor:", appointment["doctor_name"])
            print("Specialization:", appointment["specialization"])
            print("Date:", appointment["appt_date"])
            print("Time:", appointment["slot_time"])
            print("Token:", appointment["token_no"])
            print("Status:", appointment["status"])
            print("Fee Charged:", appointment["fee_charged"])

        print("--------------------------------")

    except mysql.connector.Error as error:
        print("Unable to retrieve patient history:", error)

def add_doctor():
    print("\n===== ADD NEW DOCTOR =====")

    # Validate doctor name
    while True:
        name = input("Doctor name: ").strip()

        if not name or len(name) > 60:
            print("Enter a valid name (1-60 characters).")
        else:
            break

    # Validate specialization
    while True:
        specialization = input("Specialization: ").strip()

        if not specialization or len(specialization) > 50:
            print("Enter a valid specialization.")
        else:
            break

    # Validate consultation fee
    while True:
        try:
            fee = Decimal(input("Consultation fee: "))

            if not fee.is_finite() or not 0 <= fee <= 999999.99:
                print("Enter a valid non-negative fee.")
            elif fee != fee.quantize(Decimal("0.01")):
                print("Use a maximum of two decimal places.")
            else:
                break

        except InvalidOperation:
            print("Enter a valid numerical amount.")

    # Validate working hours
    while True:
        try:
            start_input = input("Start time (HH:MM): ").strip()
            end_input = input("End time (HH:MM): ").strip()

            if not all(re.fullmatch(r"[0-9]{2}:[0-9]{2}", t)
                       for t in (start_input, end_input)):
                raise ValueError

            start_time = datetime.strptime(
                start_input, "%H:%M"
            ).time()

            end_time = datetime.strptime(
                end_input, "%H:%M"
            ).time()

            if end_time <= start_time:
                print("End time must be after start time.")
            else:
                break

        except ValueError:
            print("Invalid time. Use HH:MM format.")

    # Validate slot duration
    while True:
        try:
            slot_minutes = int(input("Slot duration: "))

            if slot_minutes not in (10, 15, 20, 30):
                print("Choose 10, 15, 20 or 30 minutes.")
            else:
                break

        except ValueError:
            print("Enter a valid integer.")

    # Insert doctor into database
    try:
        doctor_id = execute(
            """
            INSERT INTO doctors
            (name, specialization, fee,
             start_time, end_time, slot_minutes)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                name,
                specialization,
                fee,
                start_time,
                end_time,
                slot_minutes
            )
        )

        print("\nDoctor added successfully!")
        print("Doctor ID:", doctor_id)

    except mysql.connector.Error as error:
        print("Unable to add doctor:", error)


def view_doctors():
    print("\n===== LIST OF DOCTORS =====")

    try:
        doctors = fetch_all(
            """
            SELECT doctor_id, name, specialization,
                   fee, start_time, end_time, slot_minutes
            FROM doctors
            ORDER BY doctor_id
            """
        )

        if not doctors:
            print("No doctors found.")
            return

        print("-" * 110)

        print(
            f"{'ID':<5}"
            f"{'Name':<25}"
            f"{'Specialization':<20}"
            f"{'Fee':<12}"
            f"{'Start Time':<15}"
            f"{'End Time':<15}"
            f"{'Slot (min)':<12}"
        )

        print("-" * 110)

        for doctor in doctors:
            print(
                f"{doctor['doctor_id']:<5}"
                f"{doctor['name']:<25}"
                f"{doctor['specialization']:<20}"
                f"{doctor['fee']:<12.2f}"
                f"{str(doctor['start_time']):<15}"
                f"{str(doctor['end_time']):<15}"
                f"{doctor['slot_minutes']:<12}"
            )

        print("-" * 110)
        print("Total doctors:", len(doctors))

    except mysql.connector.Error as error:
        print("Unable to retrieve doctors:", error)


def update_doctor_fee():
    print("\n===== UPDATE DOCTOR FEE =====")

    view_doctors()

    # Validate doctor ID
    while True:
        try:
            doctor_id = int(input("\nEnter doctor ID: "))

            if doctor_id <= 0:
                print("Doctor ID must be positive.")
            else:
                break

        except ValueError:
            print("Enter a valid doctor ID.")

    try:
        # Check whether doctor exists
        doctor = fetch_one(
            """
            SELECT doctor_id, name, fee
            FROM doctors
            WHERE doctor_id = %s
            """,
            (doctor_id,)
        )

        if doctor is None:
            print("Doctor not found.")
            return

        print("\nDoctor:", doctor["name"])
        print("Current fee:", doctor["fee"])

        # Validate new consultation fee
        while True:
            try:
                new_fee = Decimal(input("Enter new fee: "))

                if not new_fee.is_finite():
                    print("Enter a valid amount.")

                elif not 0 <= new_fee <= Decimal("999999.99"):
                    print("Fee must be between 0 and 999999.99.")

                elif new_fee != new_fee.quantize(Decimal("0.01")):
                    print("Use a maximum of two decimal places.")

                else:
                    break

            except InvalidOperation:
                print("Enter a valid numerical amount.")

        # Update the doctor's fee
        execute(
            """
            UPDATE doctors
            SET fee = %s
            WHERE doctor_id = %s
            """,
            (new_fee, doctor_id)
        )

        print("\nDoctor fee updated successfully!")
        print("Previous fee:", doctor["fee"])
        print("New fee:", new_fee)

    except mysql.connector.Error as error:
        print("Unable to update doctor fee:", error)


def update_doctor_timings():
    print("\n===== UPDATE DOCTOR TIMINGS =====")

    view_doctors()

    # Validate doctor ID
    while True:
        try:
            doctor_id = int(input("\nEnter doctor ID: "))

            if doctor_id <= 0:
                print("Doctor ID must be positive.")
            else:
                break

        except ValueError:
            print("Enter a valid doctor ID.")

    try:
        # Check whether the doctor exists
        doctor = fetch_one(
            """
            SELECT doctor_id, name, start_time,
                   end_time, slot_minutes
            FROM doctors
            WHERE doctor_id = %s
            """,
            (doctor_id,)
        )

        if doctor is None:
            print("Doctor not found.")
            return

        print("\nDoctor:", doctor["name"])
        print("Current start time:", doctor["start_time"])
        print("Current end time:", doctor["end_time"])
        print("Current slot duration:", doctor["slot_minutes"])

        # Validate new working hours
        while True:
            try:
                start_input = input(
                    "New start time (HH:MM): "
                ).strip()

                end_input = input(
                    "New end time (HH:MM): "
                ).strip()

                if not all(
                    re.fullmatch(r"[0-9]{2}:[0-9]{2}", t)
                    for t in (start_input, end_input)
                ):
                    raise ValueError

                start_time = datetime.strptime(
                    start_input, "%H:%M"
                ).time()

                end_time = datetime.strptime(
                    end_input, "%H:%M"
                ).time()

                if end_time <= start_time:
                    print("End time must be after start time.")
                else:
                    break

            except ValueError:
                print("Invalid time. Use HH:MM format.")

        # Validate new slot duration
        while True:
            try:
                slot_minutes = int(
                    input("New slot duration: ")
                )

                if slot_minutes not in (10, 15, 20, 30):
                    print("Choose 10, 15, 20 or 30 minutes.")
                else:
                    break

            except ValueError:
                print("Enter a valid integer.")

        # Update doctor timings
        execute(
            """
            UPDATE doctors
            SET start_time = %s,
                end_time = %s,
                slot_minutes = %s
            WHERE doctor_id = %s
            """,
            (
                start_time,
                end_time,
                slot_minutes,
                doctor_id
            )
        )

        print("\nDoctor timings updated successfully!")
        print("New start time:", start_time)
        print("New end time:", end_time)
        print("New slot duration:", slot_minutes)

    except mysql.connector.Error as error:
        print("Unable to update doctor timings:", error)


def create_user():
    print("\n===== CREATE NEW USER =====")

    try:
        # Validate username
        while True:
            username = input("Enter username: ").strip()

            if not username or len(username) > 30:
                print("Username must contain 1-30 characters.")
                continue

            existing_user = fetch_one(
                """
                SELECT user_id
                FROM users
                WHERE username = %s
                """,
                (username,)
            )

            if existing_user:
                print("Username already exists.")
            else:
                break

        # Validate password
        while True:
            password = getpass("Enter password: ")

            if len(password) < 8:
                print("Password must be at least 8 characters.")
                continue

            confirm_password = getpass("Confirm password: ")

            if password != confirm_password:
                print("Passwords do not match.")
            else:
                break

        # Select user role
        while True:
            print("\nSelect user role:")
            print("1. ADMIN")
            print("2. RECEPTIONIST")

            choice = input("Enter choice: ").strip()

            if choice == "1":
                role = "ADMIN"
                break

            elif choice == "2":
                role = "RECEPTIONIST"
                break

            else:
                print("Invalid choice. Select 1 or 2.")

        # Generate salted password hash
        password_hash = hash_password(password)

        # Insert the new user
        user_id = execute(
            """
            INSERT INTO users
            (username, password_hash, role)
            VALUES (%s, %s, %s)
            """,
            (username, password_hash, role)
        )

        print("\nUser created successfully!")
        print("User ID:", user_id)
        print("Username:", username)
        print("Role:", role)

    except mysql.connector.Error as error:
        if error.errno == 1062:
            print("Username already exists.")
        else:
            print("Unable to create user. Database error.")


def view_users():
    print("\n===== LIST OF USERS =====")

    try:
        users = fetch_all(
            """
            SELECT user_id, username, role
            FROM users
            ORDER BY user_id
            """
        )

        if not users:
            print("No users found.")
            return

        print("-" * 55)

        print(
            f"{'User ID':<10}"
            f"{'Username':<30}"
            f"{'Role':<15}"
        )

        print("-" * 55)

        for user in users:
            print(
                f"{user['user_id']:<10}"
                f"{user['username']:<30}"
                f"{user['role']:<15}"
            )

        print("-" * 55)
        print("Total users:", len(users))

    except mysql.connector.Error:
        print("Unable to retrieve users. Database error.")


def show_available_slots():

    print("\n===== AVAILABLE APPOINTMENT SLOTS =====")

    view_doctors()

    try:
        doctor_id = int(input("Enter doctor ID: "))

        if doctor_id <= 0:
            print("Invalid doctor ID.")
            return

        # Retrieve doctor details
        doctor = fetch_one(
            """
            SELECT doctor_id, name, start_time,
                   end_time, slot_minutes
            FROM doctors
            WHERE doctor_id = %s
            """,
            (doctor_id,)
        )

        if doctor is None:
            print("Doctor not found.")
            return

        appointment_date = get_appointment_date()

        # Generate all possible slots
        all_slots = generate_slots(
            doctor["start_time"],
            doctor["end_time"],
            doctor["slot_minutes"]
        )

        # Retrieve already booked slots
        booked_appointments = fetch_all(
            """
            SELECT slot_time
            FROM appointments
            WHERE doctor_id = %s
              AND appt_date = %s
              AND status = 'BOOKED'
            """,
            (doctor_id, appointment_date)
        )

        # Store booked slots in a set
        booked_slots = {
            appointment["slot_time"]
            for appointment in booked_appointments
        }

        # Remove booked slots
        available_slots = [
            slot for slot in all_slots
            if slot not in booked_slots
        ]

        print("\nDoctor:", doctor["name"])
        print("Date:", appointment_date)

        if not available_slots:
            print("No available slots.")
            return

        print("\nAvailable slots:")

        for number, slot in enumerate(
            available_slots, start=1
        ):
            print(f"{number}. {slot}")

        print("\nTotal available slots:",
              len(available_slots))

    except ValueError:
        print("Invalid doctor ID or working hours.")

    except mysql.connector.Error:
        print("Unable to retrieve available slots.")


def book_appointment():

    print("\n===== BOOK APPOINTMENT =====")

    connection = None
    cursor = None

    try:
        # Get patient ID
        patient_id = int(input("Enter patient ID: "))

        patient = fetch_one(
            """
            SELECT patient_id, full_name
            FROM patients
            WHERE patient_id = %s
            """,
            (patient_id,)
        )

        if patient is None:
            print("Patient not found.")
            return

        print("Patient:", patient["full_name"])

        # Display doctors
        view_doctors()

        doctor_id = int(input("Enter doctor ID: "))

        doctor = fetch_one(
            """
            SELECT doctor_id, name
            FROM doctors
            WHERE doctor_id = %s
            """,
            (doctor_id,)
        )

        if doctor is None:
            print("Doctor not found.")
            return

        appointment_date = get_appointment_date()

        # Get appointment time
        time_input = input(
            "Enter slot time (HH:MM): "
        ).strip()

        selected_time = datetime.strptime(
            time_input, "%H:%M"
        ).time()

        slot_time = timedelta(
            hours=selected_time.hour,
            minutes=selected_time.minute
        )

        # Start transaction
        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # Lock the doctor's row
        cursor.execute(
            """
            SELECT doctor_id, name, start_time,
                   end_time, slot_minutes
            FROM doctors
            WHERE doctor_id = %s
            FOR UPDATE
            """,
            (doctor_id,)
        )

        doctor = cursor.fetchone()

        if doctor is None:
            raise ValueError("Doctor not found.")

        # Validate selected slot
        valid_slots = generate_slots(
            doctor["start_time"],
            doctor["end_time"],
            doctor["slot_minutes"]
        )

        if slot_time not in valid_slots:
            raise ValueError("Not a valid appointment slot.")

        # Check for double booking
        cursor.execute(
            """
            SELECT appt_id
            FROM appointments
            WHERE doctor_id = %s
              AND appt_date = %s
              AND slot_time = %s
              AND status = 'BOOKED'
            """,
            (doctor_id, appointment_date, slot_time)
        )

        if cursor.fetchone():
            raise ValueError("This slot is already booked.")

        # Check for duplicate patient booking
        cursor.execute(
            """
            SELECT appt_id
            FROM appointments
            WHERE patient_id = %s
              AND doctor_id = %s
              AND appt_date = %s
              AND status = 'BOOKED'
            """,
            (patient_id, doctor_id, appointment_date)
        )

        if cursor.fetchone():
            raise ValueError(
                "Patient already has an appointment "
                "with this doctor on this date."
            )

        # Generate the next token number
        cursor.execute(
            """
            SELECT COALESCE(MAX(token_no), 0) + 1
                   AS next_token
            FROM appointments
            WHERE doctor_id = %s
              AND appt_date = %s
            """,
            (doctor_id, appointment_date)
        )

        token_no = cursor.fetchone()["next_token"]

        # Insert the appointment
        cursor.execute(
            """
            INSERT INTO appointments
            (
                patient_id,
                doctor_id,
                appt_date,
                slot_time,
                token_no,
                status
            )
            VALUES (%s, %s, %s, %s, %s, 'BOOKED')
            """,
            (
                patient_id,
                doctor_id,
                appointment_date,
                slot_time,
                token_no
            )
        )

        appointment_id = cursor.lastrowid

        # Save the transaction
        connection.commit()

        print("\nAppointment booked successfully!")
        print("Appointment ID:", appointment_id)
        print("Patient:", patient["full_name"])
        print("Doctor:", doctor["name"])
        print("Date:", appointment_date)
        print("Time:", slot_time)
        print("Token number:", token_no)
        print("Status: BOOKED")

    except ValueError as error:

        if connection is not None:
            connection.rollback()

        print("Booking failed:", error)

    except mysql.connector.Error:

        if connection is not None:
            connection.rollback()

        print("Booking failed. Database error.")

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def cancel_appointment():

    print("\n===== CANCEL APPOINTMENT =====")

    connection = None
    cursor = None

    try:
        appt_id = int(input("Enter appointment ID: "))

        appointment = fetch_one(
            """
            SELECT doctor_id
            FROM appointments
            WHERE appt_id = %s
            """,
            (appt_id,)
        )

        if appointment is None:
            print("Appointment not found.")
            return

        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # Lock the doctor
        cursor.execute(
            """
            SELECT doctor_id FROM doctors
            WHERE doctor_id = %s
            FOR UPDATE
            """,
            (appointment["doctor_id"],)
        )

        cursor.fetchone()

        # Cancel only a BOOKED appointment
        cursor.execute(
            """
            UPDATE appointments
            SET status = 'CANCELLED'
            WHERE appt_id = %s
              AND status = 'BOOKED'
            """,
            (appt_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Only BOOKED appointments can be cancelled."
            )

        connection.commit()

        print("Appointment cancelled successfully!")

    except ValueError as error:

        if connection is not None:
            connection.rollback()

        print("Cancellation failed:", error)

    except mysql.connector.Error:

        if connection is not None:
            connection.rollback()

        print("Cancellation failed. Database error.")

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def reschedule_appointment():

    print("\n===== RESCHEDULE APPOINTMENT =====")

    connection = None
    cursor = None

    try:
        appt_id = int(input("Enter appointment ID: "))

        old_appointment = fetch_one(
            """
            SELECT *
            FROM appointments
            WHERE appt_id = %s
            """,
            (appt_id,)
        )

        if old_appointment is None:
            print("Appointment not found.")
            return

        if old_appointment["status"] != "BOOKED":
            print("Only BOOKED appointments can be rescheduled.")
            return

        patient_id = old_appointment["patient_id"]
        doctor_id = old_appointment["doctor_id"]

        print("Current date:", old_appointment["appt_date"])
        print("Current time:", old_appointment["slot_time"])

        print("\nEnter new appointment details")

        new_date = get_appointment_date()

        time_input = input(
            "Enter new slot time (HH:MM): "
        ).strip()

        selected_time = datetime.strptime(
            time_input, "%H:%M"
        ).time()

        new_slot = timedelta(
            hours=selected_time.hour,
            minutes=selected_time.minute
        )

        if (
            new_date == old_appointment["appt_date"]
            and new_slot == old_appointment["slot_time"]
        ):
            print("New appointment is identical to the old one.")
            return

        # Start transaction
        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # Lock doctor row
        cursor.execute(
            """
            SELECT doctor_id, start_time,
                   end_time, slot_minutes
            FROM doctors
            WHERE doctor_id = %s
            FOR UPDATE
            """,
            (doctor_id,)
        )

        doctor = cursor.fetchone()

        if doctor is None:
            raise ValueError("Doctor not found.")

        # Cancel original appointment
        cursor.execute(
            """
            UPDATE appointments
            SET status = 'CANCELLED'
            WHERE appt_id = %s
              AND status = 'BOOKED'
            """,
            (appt_id,)
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Original appointment is no longer BOOKED."
            )

        # Validate new slot
        valid_slots = generate_slots(
            doctor["start_time"],
            doctor["end_time"],
            doctor["slot_minutes"]
        )

        if new_slot not in valid_slots:
            raise ValueError("Invalid appointment slot.")

        # Check whether new slot is occupied
        cursor.execute(
            """
            SELECT appt_id
            FROM appointments
            WHERE doctor_id = %s
              AND appt_date = %s
              AND slot_time = %s
              AND status = 'BOOKED'
            LIMIT 1
            """,
            (doctor_id, new_date, new_slot)
        )

        if cursor.fetchone():
            raise ValueError("New slot is already booked.")

        # Check duplicate patient appointment
        cursor.execute(
            """
            SELECT appt_id
            FROM appointments
            WHERE patient_id = %s
              AND doctor_id = %s
              AND appt_date = %s
              AND status = 'BOOKED'
            LIMIT 1
            """,
            (patient_id, doctor_id, new_date)
        )

        if cursor.fetchone():
            raise ValueError(
                "Patient already has an appointment "
                "with this doctor on the new date."
            )

        # Generate new token
        cursor.execute(
            """
            SELECT COALESCE(MAX(token_no), 0) + 1
                   AS next_token
            FROM appointments
            WHERE doctor_id = %s
              AND appt_date = %s
            """,
            (doctor_id, new_date)
        )

        token_no = cursor.fetchone()["next_token"]

        # Insert new appointment
        cursor.execute(
            """
            INSERT INTO appointments
            (
                patient_id,
                doctor_id,
                appt_date,
                slot_time,
                token_no,
                status
            )
            VALUES (%s, %s, %s, %s, %s, 'BOOKED')
            """,
            (
                patient_id,
                doctor_id,
                new_date,
                new_slot,
                token_no
            )
        )

        new_appt_id = cursor.lastrowid

        connection.commit()

        print("\nAppointment rescheduled successfully!")
        print("Old appointment ID:", appt_id)
        print("New appointment ID:", new_appt_id)
        print("New date:", new_date)
        print("New time:", new_slot)
        print("New token:", token_no)

    except ValueError as error:

        if connection is not None:
            connection.rollback()

        print("Rescheduling failed:", error)
        print("No changes were saved.")

    except mysql.connector.Error:

        if connection is not None:
            connection.rollback()

        print("Rescheduling failed. Database error.")

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def view_doctor_schedule():

    print("\n===== DOCTOR'S SCHEDULE =====")

    view_doctors()

    try:
        doctor_id = int(input("Enter doctor ID: "))

        doctor = fetch_one(
            """
            SELECT doctor_id, name
            FROM doctors
            WHERE doctor_id = %s
            """,
            (doctor_id,)
        )

        if doctor is None:
            print("Doctor not found.")
            return

        date_input = input(
            "Enter date (YYYY-MM-DD): "
        ).strip()

        schedule_date = datetime.strptime(
            date_input, "%Y-%m-%d"
        ).date()

        appointments = fetch_all(
            """
            SELECT a.appt_id,
                   p.full_name,
                   a.slot_time,
                   a.token_no,
                   a.status
            FROM appointments AS a
            JOIN patients AS p
                ON a.patient_id = p.patient_id
            WHERE a.doctor_id = %s
              AND a.appt_date = %s
            ORDER BY a.slot_time, a.token_no
            """,
            (doctor_id, schedule_date)
        )

        print("\nDoctor:", doctor["name"])
        print("Date:", schedule_date)

        if not appointments:
            print("No appointments found.")
            return

        print("-" * 85)

        print(
            f"{'Appt ID':<10}"
            f"{'Patient':<35}"
            f"{'Time':<12}"
            f"{'Token':<8}"
            f"{'Status':<15}"
        )

        print("-" * 85)

        for appt in appointments:
            print(
                f"{appt['appt_id']:<10}"
                f"{appt['full_name']:<35}"
                f"{str(appt['slot_time']):<12}"
                f"{appt['token_no']:<8}"
                f"{appt['status']:<15}"
            )

        print("-" * 85)
        print("Total appointments:", len(appointments))

    except ValueError:
        print("Invalid doctor ID or date.")

    except mysql.connector.Error:
        print("Unable to retrieve doctor's schedule.")

#QUEUE MANAGEMENT
def reset_daily_queue():

    global queue_date

    if queue_date != date.today():

        patient_queues.clear()
        checked_in.clear()
        called_patients.clear()

        queue_date = date.today()


def check_in_patient():

    reset_daily_queue()

    print("\n===== PATIENT CHECK-IN =====")

    try:
        appt_id = int(input("Enter appointment ID: "))

        appointment = fetch_one(
            """
            SELECT a.appt_id, a.doctor_id,
                   a.appt_date, a.token_no,
                   a.status, p.full_name,
                   d.name AS doctor_name
            FROM appointments AS a
            JOIN patients AS p
                ON a.patient_id = p.patient_id
            JOIN doctors AS d
                ON a.doctor_id = d.doctor_id
            WHERE a.appt_id = %s
            """,
            (appt_id,)
        )

        if appointment is None:
            print("Appointment not found.")
            return

        if appointment["appt_date"] != date.today():
            print("Only today's patients can check in.")
            return

        if appointment["status"] != "BOOKED":
            print("Only BOOKED appointments can check in.")
            return

        if appt_id in checked_in:
            print("Patient has already checked in.")
            return

        doctor_id = appointment["doctor_id"]

        # Create a queue if the doctor has none
        if doctor_id not in patient_queues:
            patient_queues[doctor_id] = deque()

        # Enqueue the appointment
        patient_queues[doctor_id].append(appt_id)

        checked_in.add(appt_id)

        print("\nPatient checked in successfully!")
        print("Patient:", appointment["full_name"])
        print("Doctor:", appointment["doctor_name"])
        print("Token:", appointment["token_no"])
        print("Waiting position:",
              len(patient_queues[doctor_id]))

    except ValueError:
        print("Invalid appointment ID.")

    except mysql.connector.Error:
        print("Unable to check in patient.")


def call_next_patient():

    reset_daily_queue()

    print("\n===== CALL NEXT PATIENT =====")

    view_doctors()

    try:
        doctor_id = int(input("Enter doctor ID: "))

        queue = patient_queues.get(doctor_id)

        if not queue:
            print("No patients waiting.")
            return

        while queue:

            # Inspect the first appointment
            appt_id = queue[0]

            appointment = fetch_one(
                """
                SELECT a.appt_id, a.token_no,
                       a.status, a.appt_date,
                       p.full_name
                FROM appointments AS a
                JOIN patients AS p
                    ON a.patient_id = p.patient_id
                WHERE a.appt_id = %s
                """,
                (appt_id,)
            )

            # Remove appointment from the front
            queue.popleft()

            # Skip invalid or cancelled appointments
            if (
                appointment is None
                or appointment["status"] != "BOOKED"
                or appointment["appt_date"] != date.today()
            ):
                checked_in.discard(appt_id)
                continue

            called_patients.add(appt_id)

            print("\n===== NEXT PATIENT =====")
            print("Appointment ID:", appt_id)
            print("Patient:", appointment["full_name"])
            print("Token:", appointment["token_no"])
            print("Remaining queue:", len(queue))

            return

        print("No valid patients waiting.")

    except ValueError:
        print("Invalid doctor ID.")

    except mysql.connector.Error:
        print("Unable to call next patient.")


def complete_appointment():

    reset_daily_queue()

    print("\n===== COMPLETE APPOINTMENT =====")

    connection = None
    cursor = None

    try:
        appt_id = int(input("Enter appointment ID: "))

        if appt_id not in called_patients:
            print("Patient must be called before completion.")
            return

        appointment = fetch_one(
            """
            SELECT doctor_id
            FROM appointments
            WHERE appt_id = %s
            """,
            (appt_id,)
        )

        if appointment is None:
            print("Appointment not found.")
            return

        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        # Lock doctor and retrieve current fee
        cursor.execute(
            """
            SELECT fee
            FROM doctors
            WHERE doctor_id = %s
            FOR UPDATE
            """,
            (appointment["doctor_id"],)
        )

        doctor = cursor.fetchone()

        if doctor is None:
            raise ValueError("Doctor not found.")

        fee = doctor["fee"]

        # Update appointment
        cursor.execute(
            """
            UPDATE appointments
            SET status = 'COMPLETED',
                fee_charged = %s
            WHERE appt_id = %s
              AND status = 'BOOKED'
              AND appt_date = %s
            """,
            (fee, appt_id, date.today())
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Only today's BOOKED appointments "
                "can be completed."
            )

        connection.commit()

        called_patients.discard(appt_id)
        checked_in.discard(appt_id)

        print("\nAppointment completed successfully!")
        print("Appointment ID:", appt_id)
        print("Status: COMPLETED")
        print("Consultation fee: Rs.", fee)

    except ValueError as error:

        if connection is not None:
            connection.rollback()

        print("Completion failed:", error)

    except mysql.connector.Error:

        if connection is not None:
            connection.rollback()

        print("Unable to complete appointment.")

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def view_patient_queue():

    reset_daily_queue()

    print("\n===== TODAY'S WAITING QUEUE =====")

    view_doctors()

    try:
        doctor_id = int(input("Enter doctor ID: "))

        queue = patient_queues.get(doctor_id)

        if not queue:
            print("No patients waiting.")
            return

        position = 1

        for appt_id in queue:

            appointment = fetch_one(
                """
                SELECT a.token_no, a.status,
                       a.appt_date, p.full_name
                FROM appointments AS a
                JOIN patients AS p
                    ON a.patient_id = p.patient_id
                WHERE a.appt_id = %s
                """,
                (appt_id,)
            )

            if (
                appointment
                and appointment["status"] == "BOOKED"
                and appointment["appt_date"] == date.today()
            ):
                print(
                    f"{position}. "
                    f"{appointment['full_name']} | "
                    f"Token: {appointment['token_no']} | "
                    f"Appointment ID: {appt_id}"
                )

                position += 1

        print("\nTotal waiting:", position - 1)

    except ValueError:
        print("Invalid doctor ID.")

    except mysql.connector.Error:
        print("Unable to retrieve queue.")

def login():

    print("\n===== HOSPITAL APPOINTMENT SYSTEM =====")

    username = input("Username: ").strip()
    password = getpass("Password: ")

    user = fetch_one(
        """
        SELECT user_id, username, password_hash, role
        FROM users
        WHERE username = %s
        """,
        (username,)
    )

    if user is None:
        print("Invalid username or password.")
        return None

    if not verify_password(password, user["password_hash"]):
        print("Invalid username or password.")
        return None

    print(f"\nWelcome, {user['username']}!")
    print(f"Logged in as: {user['role']}")

    return user

def create_first_admin():

    result = fetch_one(
        "SELECT COUNT(*) AS total FROM users"
    )

    if result["total"] == 0:

        print("\nNo user account found.")
        print("Create the first ADMIN account.\n")

        while True:
            username = input("Create username: ").strip()

            if not username or len(username) > 30:
                print("Username must contain 1-30 characters.")
                continue

            password = getpass("Create password: ")

            if len(password) < 8:
                print("Password must be at least 8 characters.")
                continue

            confirm_password = getpass("Confirm password: ")

            if password != confirm_password:
                print("Passwords do not match. Try again.")
                continue

            password_hash = hash_password(password)

            execute(
                """
                INSERT INTO users
                (username, password_hash, role)
                VALUES (%s, %s, %s)
                """,
                (username, password_hash, "ADMIN")
            )

            print("\nFirst ADMIN account created successfully!")
            break
