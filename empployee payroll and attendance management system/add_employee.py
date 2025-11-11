from tkinter import *
from tkinter import messagebox
from database import get_connection

def add_employee():
    def save():
        name = name_entry.get()
        dept = dept_entry.get()
        des = des_entry.get()
        sal = salary_entry.get()

        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO employees (name, department, designation, salary) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (name, dept, des, sal))
        conn.commit()

        messagebox.showinfo("Success", "Employee Added")
        win.destroy()

    win = Toplevel()
    win.title("Add Employee")
    win.geometry("300x300")

    Label(win, text="Name").pack()
    name_entry = Entry(win)
    name_entry.pack()

    Label(win, text="Department").pack()
    dept_entry = Entry(win)
    dept_entry.pack()

    Label(win, text="Designation").pack()
    des_entry = Entry(win)
    des_entry.pack()

    Label(win, text="Salary").pack()
    salary_entry = Entry(win)
    salary_entry.pack()

    Button(win, text="Save", command=save).pack(pady=10)

