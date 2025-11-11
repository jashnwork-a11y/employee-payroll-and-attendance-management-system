import mysql.connector

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Lotey123#",
        database="EMPLOYEE_PAYROLL_AND_ATTENDANCE_SYSTEM"
    )
    return conn
