
import mysql.connector

from features import (
    create_first_admin,
    login,
    register_patient,
    search_patient,
    view_patient_history,
    add_doctor,
    view_doctors,
    update_doctor_fee,
    update_doctor_timings,
    create_user,
    view_users,
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
    show_available_slots,
    view_doctor_schedule,
    check_in_patient,
    call_next_patient,
    complete_appointment,
    view_patient_queue
)

from reports import (
    appointments_per_doctor,
    frequent_patients,
    dsa_demonstration
)


# DOCTOR MANAGEMENT

def doctor_menu():

    while True:

        print("\n===== DOCTOR MANAGEMENT =====")
        print("1. Add Doctor")
        print("2. View All Doctors")
        print("3. Update Doctor Fee")
        print("4. Update Doctor Timings")
        print("5. Back to ADMIN Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_doctor()

        elif choice == "2":
            view_doctors()

        elif choice == "3":
            update_doctor_fee()

        elif choice == "4":
            update_doctor_timings()

        elif choice == "5":
            break

        else:
            print("Invalid choice. Select 1-5.")


# PATIENT MANAGEMENT

def patient_menu():

    while True:

        print("\n===== PATIENT MANAGEMENT =====")
        print("1. Register Patient")
        print("2. Search Patient")
        print("3. View Patient History")
        print("4. Back to ADMIN Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_patient()

        elif choice == "2":
            search_patient()

        elif choice == "3":
            view_patient_history()

        elif choice == "4":
            break

        else:
            print("Invalid choice. Select 1-4.")


# APPOINTMENT MANAGEMENT

def appointment_menu():

    while True:

        print("\n===== APPOINTMENT MANAGEMENT =====")
        print("1. Book Appointment")
        print("2. Cancel Appointment")
        print("3. Reschedule Appointment")
        print("4. View Doctor's Schedule")
        print("5. Show Available Slots")
        print("6. Back")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            book_appointment()

        elif choice == "2":
            cancel_appointment()

        elif choice == "3":
            reschedule_appointment()

        elif choice == "4":
            view_doctor_schedule()

        elif choice == "5":
            show_available_slots()

        elif choice == "6":
            break

        else:
            print("Invalid choice. Select 1-6.")


# USER MANAGEMENT

def user_menu():

    while True:

        print("\n===== USER MANAGEMENT =====")
        print("1. Create New User")
        print("2. View All Users")
        print("3. Back to ADMIN Menu")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            create_user()

        elif choice == "2":
            view_users()

        elif choice == "3":
            break

        else:
            print("Invalid choice. Select 1-3.")


# QUEUE MANAGEMENT

def queue_menu():

    while True:

        print("\n===== TODAY'S QUEUE =====")
        print("1. Check In Patient")
        print("2. Call Next Patient")
        print("3. Complete Appointment")
        print("4. View Waiting Queue")
        print("5. Back")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            check_in_patient()

        elif choice == "2":
            call_next_patient()

        elif choice == "3":
            complete_appointment()

        elif choice == "4":
            view_patient_queue()

        elif choice == "5":
            break

        else:
            print("Invalid choice. Select 1-5.")


# REPORTS AND ANALYTICS

def reports_menu():

    while True:

        print("\n===== REPORTS AND ANALYTICS =====")
        print("1. Doctor's Schedule")
        print("2. Appointments Per Doctor")
        print("3. Frequent Patients")
        print("4. DSA Performance Demonstration")
        print("5. Back")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            view_doctor_schedule()

        elif choice == "2":
            appointments_per_doctor()

        elif choice == "3":
            frequent_patients()

        elif choice == "4":
            dsa_demonstration()

        elif choice == "5":
            break

        else:
            print("Invalid choice. Select 1-5.")


# ADMIN MENU

def admin_menu():

    while True:

        print("\n===== ADMIN MENU =====")
        print("1. Manage Doctors")
        print("2. Manage Users")
        print("3. View Reports")
        print("4. Manage Patients")
        print("5. Manage Appointments")
        print("6. Today's Queue")
        print("7. Logout")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            doctor_menu()

        elif choice == "2":
            user_menu()

        elif choice == "3":
            reports_menu()

        elif choice == "4":
            patient_menu()

        elif choice == "5":
            appointment_menu()

        elif choice == "6":
            queue_menu()

        elif choice == "7":
            break

        else:
            print("Invalid choice. Select 1-7.")


# RECEPTIONIST MENU

def receptionist_menu():

    while True:

        print("\n===== RECEPTIONIST MENU =====")
        print("1. Register Patient")
        print("2. Search Patient")
        print("3. View Patient History")
        print("4. Appointment Management")
        print("5. Today's Queue")
        print("6. Logout")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            register_patient()

        elif choice == "2":
            search_patient()

        elif choice == "3":
            view_patient_history()

        elif choice == "4":
            appointment_menu()

        elif choice == "5":
            queue_menu()

        elif choice == "6":
            break

        else:
            print("Invalid choice. Select 1-6.")


# MAIN APPLICATION

def main():

    try:

        create_first_admin()

        while True:

            print("\n===== HOSPITAL APPOINTMENT SYSTEM =====")
            print("1. Login")
            print("2. Exit")

            choice = input("\nEnter your choice: ").strip()

            if choice == "1":

                user = login()

                if user is None:
                    continue

                if user["role"] == "ADMIN":
                    admin_menu()

                elif user["role"] == "RECEPTIONIST":
                    receptionist_menu()

                print("\nLogged out successfully.")

            elif choice == "2":

                print("Thank you for using the system.")
                break

            else:
                print("Invalid choice. Select 1 or 2.")

    except mysql.connector.Error:

        print("Database connection or operation failed.")

    except (KeyboardInterrupt, EOFError):

        print("\nApplication closed.")


# PROGRAM ENTRY POINT

if __name__ == "__main__":
    main()
