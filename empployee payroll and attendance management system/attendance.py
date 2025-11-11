from tkinter import *
from tkinter import messagebox
from database import get_connection

def mark_attendance():
    def save():
        emp_id = emp_entry.get()
        date = date_entry.get()
        status = status_entry.get()

        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO attendance (emp_id, date, status) VALUES (%s, %s, %s)"
        cursor.execute(query, (emp_id, date, status))
        conn.commit()

        messagebox.showinfo("Success", "Attendance Marked")
        win.destroy()

    win = Toplevel()
    win.title("Attendance")
    win.geometry("300x250")

    Label(win, text="Employee ID").pack()
    emp_entry = Entry(win)
    emp_entry.pack()

    Label(win, text="Date (YYYY-MM-DD)").pack()
    date_entry = Entry(win)
    date_entry.pack()

    Label(win, text="Status (Present/Absent/Leave)").pack()
    status_entry = Entry(win)
    status_entry.pack()

    Button(win, text="Save", command=save).pack(pady=10)
