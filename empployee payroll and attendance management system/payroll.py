from tkinter import *
from tkinter import messagebox
from database import get_connection

def payroll_window():
    def generate():
        emp_id = emp_entry.get()
        month = month_entry.get()
        salary = float(salary_entry.get())
        deductions = float(deduct_entry.get())

        net = salary - deductions

        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO payroll(emp_id, month, salary, deductions, net_salary) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (emp_id, month, salary, deductions, net))
        conn.commit()

        messagebox.showinfo("Success", f"Net Salary: {net}")
        win.destroy()

    win = Toplevel()
    win.title("Generate Payroll")
    win.geometry("300x300")

    Label(win, text="Employee ID").pack()
    emp_entry = Entry(win)
    emp_entry.pack()

    Label(win, text="Month").pack()
    month_entry = Entry(win)
    month_entry.pack()

    Label(win, text="Salary").pack()
    salary_entry = Entry(win)
    salary_entry.pack()

    Label(win, text="Deductions").pack()
    deduct_entry = Entry(win)
    deduct_entry.pack()

    Button(win, text="Generate", command=generate).pack(pady=10)
