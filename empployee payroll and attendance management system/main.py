from tkinter import *
from add_employee import add_employee
from attendance import mark_attendance
from payroll import payroll_window

root = Tk()
root.title("Payroll & Attendance System")
root.geometry("400x300")

Label(root, text="Employee Payroll System", font=("Arial", 16)).pack(pady=20)

Button(root, text="Add Employee", width=20, command=add_employee).pack(pady=10)
Button(root, text="Mark Attendance", width=20, command=mark_attendance).pack(pady=10)
Button(root, text="Generate Payroll", width=20, command=payroll_window).pack(pady=10)

root.mainloop()
