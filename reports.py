import mysql.connector
from db import fetch_all
from features import view_doctor_schedule
from collections import deque
from time import perf_counter


def dsa_demonstration():

    print("\n===== DSA PERFORMANCE COMPARISON =====")

    n = 100000

    normal_list = list(range(n))
    normal_deque = deque(range(n))

    # Measure list performance
    start = perf_counter()

    while normal_list:
        normal_list.pop(0)

    list_time = perf_counter() - start

    # Measure deque performance
    start = perf_counter()

    while normal_deque:
        normal_deque.popleft()

    deque_time = perf_counter() - start

    print("Number of elements:", n)

    print("-" * 60)

    print(
        f"{'Operation':<20}"
        f"{'Time (seconds)':<20}"
        f"{'Complexity':<15}"
    )

    print("-" * 60)

    print(
        f"{'list.pop(0)':<20}"
        f"{list_time:<20.8f}"
        f"{'O(n)':<15}"
    )

    print(
        f"{'deque.popleft()':<20}"
        f"{deque_time:<20.8f}"
        f"{'O(1)':<15}"
    )

    print("-" * 60)

    if deque_time > 0:
        print(
            "Deque was",
            round(list_time / deque_time, 2),
            "times faster in this test."
        )


def appointments_per_doctor():

    print("\n===== APPOINTMENTS PER DOCTOR =====")

    try:

        records = fetch_all(
            """
            SELECT
                d.doctor_id,
                d.name,
                COUNT(a.appt_id) AS total,
                COUNT(CASE WHEN a.status = 'BOOKED'
                      THEN 1 END) AS booked,
                COUNT(CASE WHEN a.status = 'COMPLETED'
                      THEN 1 END) AS completed,
                COUNT(CASE WHEN a.status = 'CANCELLED'
                      THEN 1 END) AS cancelled
            FROM doctors AS d
            LEFT JOIN appointments AS a
                ON d.doctor_id = a.doctor_id
            GROUP BY d.doctor_id, d.name
            ORDER BY d.doctor_id
            """
        )

        if not records:
            print("No doctors found.")
            return

        print("-" * 85)

        print(
            f"{'ID':<5}"
            f"{'Doctor':<30}"
            f"{'Total':<10}"
            f"{'Booked':<10}"
            f"{'Completed':<15}"
            f"{'Cancelled':<15}"
        )

        print("-" * 85)

        for row in records:

            print(
                f"{row['doctor_id']:<5}"
                f"{row['name']:<30}"
                f"{row['total']:<10}"
                f"{row['booked']:<10}"
                f"{row['completed']:<15}"
                f"{row['cancelled']:<15}"
            )

        print("-" * 85)

    except mysql.connector.Error:

        print("Unable to generate appointment report.")


def frequent_patients():

    print("\n===== FREQUENT PATIENTS =====")

    try:
        patients = fetch_all(
            """
            SELECT
                p.patient_id,
                p.full_name,
                p.phone,
                COUNT(a.appt_id) AS completed_visits
            FROM patients AS p
            JOIN appointments AS a
                ON p.patient_id = a.patient_id
            WHERE a.status = 'COMPLETED'
            GROUP BY p.patient_id, p.full_name, p.phone
            HAVING COUNT(a.appt_id) >= 2
            ORDER BY completed_visits DESC
            """
        )

        if not patients:
            print("No frequent patients found.")
            return

        print("-" * 75)

        print(
            f"{'Patient ID':<12}"
            f"{'Name':<30}"
            f"{'Phone':<15}"
            f"{'Visits':<10}"
        )

        print("-" * 75)

        for patient in patients:
            print(
                f"{patient['patient_id']:<12}"
                f"{patient['full_name']:<30}"
                f"{patient['phone']:<15}"
                f"{patient['completed_visits']:<10}"
            )

        print("-" * 75)
        print("Total frequent patients:", len(patients))

    except mysql.connector.Error:
        print("Unable to generate frequent patients report.")
