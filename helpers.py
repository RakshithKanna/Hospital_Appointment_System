
import hashlib
import secrets
import hmac
from datetime import datetime, date, timedelta

def hash_password(password):
    # Generate a random 16-byte salt
    salt = secrets.token_bytes(16)

    # Generate the password hash
    password_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        600000
    )

    # Store algorithm, iterations, salt and hash together
    return (
        f"pbkdf2_sha256$600000$"
        f"{salt.hex()}${password_hash.hex()}"
    )


def verify_password(password, stored_hash):
    try:
        algorithm, iterations, salt_hex, hash_hex = stored_hash.split('$')

        if algorithm != "pbkdf2_sha256":
            return False

        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)

        actual_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            int(iterations)
        )

        return hmac.compare_digest(actual_hash, expected_hash)

    except (ValueError, TypeError):
        return False


def generate_slots(start_time, end_time, slot_minutes):

    if slot_minutes not in (10, 15, 20, 30):
        raise ValueError("Invalid slot duration.")

    if start_time >= end_time:
        raise ValueError("Invalid working hours.")

    slots = []

    current_time = start_time

    while current_time < end_time:

        slots.append(current_time)

        current_time += timedelta(minutes=slot_minutes)

    return slots


def get_appointment_date():

    while True:

        date_input = input(
            "Appointment date (YYYY-MM-DD): "
        ).strip()

        try:
            appointment_date = datetime.strptime(
                date_input, "%Y-%m-%d"
            ).date()

            today = date.today()
            max_date = today + timedelta(days=30)

            if appointment_date < today:
                print("Cannot book an appointment in the past.")

            elif appointment_date > max_date:
                print("Cannot book more than 30 days ahead.")

            else:
                return appointment_date

        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")


def get_positive_int(prompt):

    while True:

        try:

            value = int(input(prompt))

            if value > 0:
                return value

            print("Enter a positive number.")

        except ValueError:

            print("Invalid input. Enter a whole number.")


def get_non_empty_text(prompt, max_length):

    while True:

        value = input(prompt).strip()

        if 1 <= len(value) <= max_length:
            return value

        print(
            f"Enter between 1 and {max_length} characters."
        )


def get_valid_time(prompt):

    while True:

        try:

            value = input(prompt).strip()

            return datetime.strptime(
                value, "%H:%M"
            ).time()

        except ValueError:

            print("Invalid time. Use HH:MM format.")
