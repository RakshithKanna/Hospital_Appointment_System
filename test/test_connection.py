
from db import get_connection, fetch_one, fetch_all

try:
    # Test connection
    connection = get_connection()
    print("MySQL connection successful!")

    connection.close()

    # Test fetching one record
    result = fetch_one("SELECT COUNT(*) AS total FROM doctors")
    print("Number of doctors:", result["total"])

    # Test fetching multiple records
    doctors = fetch_all("SELECT * FROM doctors")

    for doctor in doctors:
        print(doctor)

except Exception as error:
    print("Connection failed:", error)
