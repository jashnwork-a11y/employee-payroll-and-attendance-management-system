import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import mysql.connector
from mysql.connector import errorcode
from datetime import date, datetime
import calendar


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Lotey123#", 
    "database": "EMPLOYEE_PAYROLL_AND_ATTENDANCE_SYSTEM"
}

def get_server_connection():
    """Connect to MySQL server (without specifying database)."""
    cfg = DB_CONFIG.copy()
    cfg_no_db = {k: v for k, v in cfg.items() if k != "database"}
    return mysql.connector.connect(**cfg_no_db)

def get_db_connection():
    """Connect to the MySQL database (creates DB if needed)."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            # Create database then connect
            try:
                srv = get_server_connection()
                cur = srv.cursor()
                cur.execute(f"CREATE DATABASE {DB_CONFIG['database']}")
                cur.close()
                srv.close()
                conn = mysql.connector.connect(**DB_CONFIG)
                return conn
            except Exception as e:
                raise
        else:
            raise

def init_db():
    """Create tables if they don't exist."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        emp_id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        department VARCHAR(50),
        designation VARCHAR(50),
        basic_salary DECIMAL(10,2) NOT NULL
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INT AUTO_INCREMENT PRIMARY KEY,
        emp_id INT NOT NULL,
        date DATE NOT NULL,
        status ENUM('Present','Absent','Leave') DEFAULT 'Absent',
        FOREIGN KEY (emp_id) REFERENCES employees(emp_id) ON DELETE CASCADE
    );
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS payroll (
        id INT AUTO_INCREMENT PRIMARY KEY,
        emp_id INT NOT NULL,
        month VARCHAR(20),
        year INT,
        total_days INT,
        days_present INT,
        salary DECIMAL(10,2),
        generated_on DATETIME,
        FOREIGN KEY (emp_id) REFERENCES employees(emp_id) ON DELETE CASCADE
    );
    """)
    conn.commit()
    cur.close()
    conn.close()
def add_employee_to_db(name, department, designation, basic_salary):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO employees (name, department, designation, basic_salary) VALUES (%s,%s,%s,%s)",
                (name, department, designation, basic_salary))
    conn.commit()
    cur.close()
    conn.close()

def update_employee_in_db(emp_id, name, department, designation, basic_salary):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE employees SET name=%s, department=%s, designation=%s, basic_salary=%s WHERE emp_id=%s",
                (name, department, designation, basic_salary, emp_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_employee_from_db(emp_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE emp_id=%s", (emp_id,))
    conn.commit()
    cur.close()
    conn.close()

def fetch_all_employees():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT emp_id, name, department, designation, basic_salary FROM employees")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def mark_attendance_in_db(emp_id, at_date, status):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM attendance WHERE emp_id=%s AND date=%s", (emp_id, at_date))
    existing = cur.fetchone()
    if existing:
        cur.execute("UPDATE attendance SET status=%s WHERE id=%s", (status, existing[0]))
    else:
        cur.execute("INSERT INTO attendance (emp_id, date, status) VALUES (%s,%s,%s)", (emp_id, at_date, status))
    conn.commit()
    cur.close()
    conn.close()

def fetch_attendance(emp_id=None, start=None, end=None):
    conn = get_db_connection()
    cur = conn.cursor()
    q = "SELECT a.id, a.emp_id, e.name, a.date, a.status FROM attendance a JOIN employees e ON a.emp_id=e.emp_id"
    params = []
    where = []
    if emp_id:
        where.append("a.emp_id=%s")
        params.append(emp_id)
    if start:
        where.append("a.date>=%s"); params.append(start)
    if end:
        where.append("a.date<=%s"); params.append(end)
    if where:
        q += " WHERE " + " AND ".join(where)
    q += " ORDER BY a.date DESC"
    cur.execute(q, tuple(params))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def generate_payroll_for_month(month_name, year, total_days=None):
   
    try:
        month_num = list(calendar.month_name).index(month_name)
        if month_num == 0:
            raise ValueError
    except Exception:
        raise ValueError("Invalid month name")
    if total_days is None:
        total_days = calendar.monthrange(year, month_num)[1]

    conn = get_db_connection()
    cur = conn.cursor()
    # For each employee compute days present in that month
    cur.execute("SELECT emp_id, basic_salary FROM employees")
    employees = cur.fetchall()
    for emp_id, basic_salary in employees:
        start_date = date(year, month_num, 1)
        end_date = date(year, month_num, calendar.monthrange(year, month_num)[1])
        cur.execute("""SELECT COUNT(*) FROM attendance 
                       WHERE emp_id=%s AND date BETWEEN %s AND %s AND status='Present'""",
                    (emp_id, start_date, end_date))
        days_present = cur.fetchone()[0]
        salary = round((basic_salary / total_days) * days_present, 2)
        # check if payroll already generated for this emp/month/year -> update else insert
        cur.execute("SELECT id FROM payroll WHERE emp_id=%s AND month=%s AND year=%s", (emp_id, month_name, year))
        existing = cur.fetchone()
        nowdt = datetime.now()
        if existing:
            cur.execute("UPDATE payroll SET total_days=%s, days_present=%s, salary=%s, generated_on=%s WHERE id=%s",
                        (total_days, days_present, salary, nowdt, existing[0]))
        else:
            cur.execute("INSERT INTO payroll (emp_id, month, year, total_days, days_present, salary, generated_on) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                        (emp_id, month_name, year, total_days, days_present, salary, nowdt))
    conn.commit()
    cur.close()
    conn.close()

def fetch_payroll(month=None, year=None):
    conn = get_db_connection()
    cur = conn.cursor()
    q = "SELECT p.id, p.emp_id, e.name, p.month, p.year, p.total_days, p.days_present, p.salary, p.generated_on FROM payroll p JOIN employees e ON p.emp_id=e.emp_id"
    params = []
    if month and year:
        q += " WHERE p.month=%s AND p.year=%s"
        params = [month, year]
    q += " ORDER BY p.generated_on DESC"
    cur.execute(q, tuple(params))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

class PayrollApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Employee Payroll & Attendance System")
        self.geometry("1000x650")
        self.resizable(True, True)

        # Notebook (tabs)
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill=tk.BOTH, expand=True)

        self.employee_frame = ttk.Frame(self.nb)
        self.attendance_frame = ttk.Frame(self.nb)
        self.payroll_frame = ttk.Frame(self.nb)
        self.reports_frame = ttk.Frame(self.nb)

        self.nb.add(self.employee_frame, text="Employees")
        self.nb.add(self.attendance_frame, text="Attendance")
        self.nb.add(self.payroll_frame, text="Payroll")
        self.nb.add(self.reports_frame, text="Reports")

        self.setup_employee_tab()
        self.setup_attendance_tab()
        self.setup_payroll_tab()
        self.setup_reports_tab()

    def setup_employee_tab(self):
        frm = self.employee_frame

        left = ttk.Frame(frm, padding=10)
        left.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(left, text="Name").grid(row=0, column=0, sticky=tk.W, pady=3)
        self.e_name = ttk.Entry(left, width=30); self.e_name.grid(row=0, column=1)

        ttk.Label(left, text="Department").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.e_dept = ttk.Entry(left, width=30); self.e_dept.grid(row=1, column=1)

        ttk.Label(left, text="Designation").grid(row=2, column=0, sticky=tk.W, pady=3)
        self.e_desig = ttk.Entry(left, width=30); self.e_desig.grid(row=2, column=1)

        ttk.Label(left, text="Basic Salary").grid(row=3, column=0, sticky=tk.W, pady=3)
        self.e_salary = ttk.Entry(left, width=30); self.e_salary.grid(row=3, column=1)

        btn_add = ttk.Button(left, text="Add Employee", command=self.add_employee)
        btn_add.grid(row=4, column=0, columnspan=2, pady=8, sticky=tk.EW)

        btn_update = ttk.Button(left, text="Update Selected", command=self.update_employee)
        btn_update.grid(row=5, column=0, columnspan=2, pady=2, sticky=tk.EW)

        btn_delete = ttk.Button(left, text="Delete Selected", command=self.delete_employee)
        btn_delete.grid(row=6, column=0, columnspan=2, pady=2, sticky=tk.EW)

        # Right: list of employees
        right = ttk.Frame(frm, padding=10)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        columns = ("emp_id", "name", "department", "designation", "basic_salary")
        self.emp_tree = ttk.Treeview(right, columns=columns, show="headings")
        for col in columns:
            self.emp_tree.heading(col, text=col.title())
            self.emp_tree.column(col, anchor=tk.CENTER)
        self.emp_tree.pack(fill=tk.BOTH, expand=True)
        self.emp_tree.bind("<<TreeviewSelect>>", self.on_employee_select)

        self.refresh_employees()

    def add_employee(self):
        name = self.e_name.get().strip()
        dept = self.e_dept.get().strip()
        desig = self.e_desig.get().strip()
        try:
            salary = float(self.e_salary.get().strip())
        except Exception:
            messagebox.showerror("Error", "Enter valid salary")
            return
        if not name:
            messagebox.showerror("Error", "Enter name")
            return
        add_employee_to_db(name, dept, desig, salary)
        messagebox.showinfo("Success", "Employee added")
        self.clear_employee_form()
        self.refresh_employees()

    def update_employee(self):
        selected = self.emp_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select an employee to update")
            return
        item = self.emp_tree.item(selected[0])
        emp_id = item['values'][0]
        name = self.e_name.get().strip()
        dept = self.e_dept.get().strip()
        desig = self.e_desig.get().strip()
        try:
            salary = float(self.e_salary.get().strip())
        except Exception:
            messagebox.showerror("Error", "Enter valid salary")
            return
        update_employee_in_db(emp_id, name, dept, desig, salary)
        messagebox.showinfo("Success", "Employee updated")
        self.clear_employee_form()
        self.refresh_employees()

    def delete_employee(self):
        selected = self.emp_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select an employee to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete selected employee?"):
            return
        item = self.emp_tree.item(selected[0])
        emp_id = item['values'][0]
        delete_employee_from_db(emp_id)
        messagebox.showinfo("Success", "Employee deleted")
        self.refresh_employees()

    def on_employee_select(self, event):
        sel = self.emp_tree.selection()
        if not sel: return
        item = self.emp_tree.item(sel[0])
        emp_id, name, dept, desig, salary = item['values']
        self.e_name.delete(0, tk.END); self.e_name.insert(0, name)
        self.e_dept.delete(0, tk.END); self.e_dept.insert(0, dept)
        self.e_desig.delete(0, tk.END); self.e_desig.insert(0, desig)
        self.e_salary.delete(0, tk.END); self.e_salary.insert(0, str(salary))

    def clear_employee_form(self):
        self.e_name.delete(0, tk.END)
        self.e_dept.delete(0, tk.END)
        self.e_desig.delete(0, tk.END)
        self.e_salary.delete(0, tk.END)

    def refresh_employees(self):
        for r in self.emp_tree.get_children(): self.emp_tree.delete(r)
        for row in fetch_all_employees():
            self.emp_tree.insert("", tk.END, values=row)

    def setup_attendance_tab(self):
        frm = self.attendance_frame
        left = ttk.Frame(frm, padding=10)
        left.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(left, text="Select Employee ID").grid(row=0, column=0, pady=3, sticky=tk.W)
        self.att_emp_id = ttk.Entry(left, width=20); self.att_emp_id.grid(row=0, column=1)

        ttk.Label(left, text="Date (YYYY-MM-DD)").grid(row=1, column=0, pady=3, sticky=tk.W)
        self.att_date = ttk.Entry(left, width=20); self.att_date.grid(row=1, column=1)
        self.att_date.insert(0, date.today().isoformat())

        ttk.Label(left, text="Status").grid(row=2, column=0, pady=3, sticky=tk.W)
        self.att_status = ttk.Combobox(left, values=["Present", "Absent", "Leave"], state="readonly")
        self.att_status.grid(row=2, column=1); self.att_status.set("Present")

        btn_mark = ttk.Button(left, text="Mark/Update Attendance", command=self.mark_attendance)
        btn_mark.grid(row=3, column=0, columnspan=2, pady=6, sticky=tk.EW)

        btn_refresh = ttk.Button(left, text="Refresh Attendance List", command=self.refresh_attendance)
        btn_refresh.grid(row=4, column=0, columnspan=2, pady=6, sticky=tk.EW)

        right = ttk.Frame(frm, padding=10)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        cols = ("id", "emp_id", "name", "date", "status")
        self.att_tree = ttk.Treeview(right, columns=cols, show="headings")
        for col in cols:
            self.att_tree.heading(col, text=col.title()); self.att_tree.column(col, anchor=tk.CENTER)
        self.att_tree.pack(fill=tk.BOTH, expand=True)

        self.refresh_attendance()

    def mark_attendance(self):
        try:
            emp_id = int(self.att_emp_id.get().strip())
        except Exception:
            messagebox.showerror("Error", "Enter valid Employee ID")
            return
        dtext = self.att_date.get().strip()
        try:
            at_date = datetime.strptime(dtext, "%Y-%m-%d").date()
        except Exception:
            messagebox.showerror("Error", "Enter date as YYYY-MM-DD")
            return
        status = self.att_status.get()
        # check employee exists
        employees = fetch_all_employees()
        if not any(emp[0] == emp_id for emp in employees):
            messagebox.showerror("Error", "Employee ID not found")
            return
        mark_attendance_in_db(emp_id, at_date, status)
        messagebox.showinfo("OK", f"Attendance for emp {emp_id} on {at_date} set to {status}")
        self.refresh_attendance()

    def refresh_attendance(self):
        for r in self.att_tree.get_children(): self.att_tree.delete(r)
        rows = fetch_attendance()
        for row in rows:
            self.att_tree.insert("", tk.END, values=row)

    def setup_payroll_tab(self):
        frm = self.payroll_frame
        top = ttk.Frame(frm, padding=10)
        top.pack(fill=tk.X)

        ttk.Label(top, text="Month (name)").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.pay_month = ttk.Combobox(top, values=list(calendar.month_name)[1:], state="readonly"); self.pay_month.grid(row=0, column=1)
        self.pay_month.set(calendar.month_name[date.today().month])

        ttk.Label(top, text="Year").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.pay_year = ttk.Entry(top, width=6); self.pay_year.grid(row=0, column=3)
        self.pay_year.insert(0, str(date.today().year))

        ttk.Label(top, text="Total Days (optional)").grid(row=0, column=4, sticky=tk.W, padx=5)
        self.pay_days = ttk.Entry(top, width=6); self.pay_days.grid(row=0, column=5)

        btn_gen = ttk.Button(top, text="Generate Payroll for All Employees", command=self.generate_payroll)
        btn_gen.grid(row=0, column=6, padx=8)

        # payroll list
        cols = ("id", "emp_id", "name", "month", "year", "total_days", "days_present", "salary", "generated_on")
        self.pay_tree = ttk.Treeview(frm, columns=cols, show="headings")
        for col in cols:
            self.pay_tree.heading(col, text=col.title()); self.pay_tree.column(col, anchor=tk.CENTER)
        self.pay_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        btn_refresh = ttk.Button(frm, text="Refresh Payroll List", command=self.refresh_payroll)
        btn_refresh.pack(pady=4)

        self.refresh_payroll()

    def generate_payroll(self):
        month = self.pay_month.get()
        try:
            year = int(self.pay_year.get().strip())
        except Exception:
            messagebox.showerror("Error", "Enter valid year")
            return
        td = None
        if self.pay_days.get().strip():
            try:
                td = int(self.pay_days.get().strip())
            except Exception:
                messagebox.showerror("Error", "Enter valid total days or leave blank")
                return
        try:
            generate_payroll_for_month(month, year, total_days=td)
            messagebox.showinfo("Success", f"Payroll generated for {month} {year}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        self.refresh_payroll()

    def refresh_payroll(self):
        for r in self.pay_tree.get_children(): self.pay_tree.delete(r)
        rows = fetch_payroll()
        for row in rows:
            self.pay_tree.insert("", tk.END, values=row)

    def setup_reports_tab(self):
        frm = self.reports_frame
        top = ttk.Frame(frm, padding=10)
        top.pack(fill=tk.X)

        ttk.Label(top, text="Report Options:").pack(side=tk.LEFT, padx=5)
        btn_emp = ttk.Button(top, text="Employees List", command=self.report_employees); btn_emp.pack(side=tk.LEFT, padx=4)
        btn_att = ttk.Button(top, text="Attendance (last 100)", command=self.report_attendance); btn_att.pack(side=tk.LEFT, padx=4)
        btn_pay = ttk.Button(top, text="Payroll (last 100)", command=self.report_payroll); btn_pay.pack(side=tk.LEFT, padx=4)

        cols = ("c1","c2","c3","c4","c5","c6")
        self.report_tree = ttk.Treeview(frm, columns=cols, show="headings")
        for c in cols:
            self.report_tree.heading(c, text=c); self.report_tree.column(c, width=150, anchor=tk.CENTER)
        self.report_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def report_employees(self):
        for r in self.report_tree.get_children(): self.report_tree.delete(r)
        data = fetch_all_employees()
        self.report_tree.config(columns=("ID","Name","Dept","Desig","Salary"))
        for c in ("ID","Name","Dept","Desig","Salary"):
            self.report_tree.heading(c, text=c)
        for row in data:
            self.report_tree.insert("", tk.END, values=row)

    def report_attendance(self):
        for r in self.report_tree.get_children(): self.report_tree.delete(r)
        data = fetch_attendance()
        self.report_tree.config(columns=("RecID","EmpID","Name","Date","Status"))
        for c in ("RecID","EmpID","Name","Date","Status"):
            self.report_tree.heading(c, text=c)
        for row in data[:100]:
            self.report_tree.insert("", tk.END, values=row)

    def report_payroll(self):
        for r in self.report_tree.get_children(): self.report_tree.delete(r)
        data = fetch_payroll()
        self.report_tree.config(columns=("ID","EmpID","Name","Month","Year","Total","Present","Salary","GenOn"))
        for c in ("ID","EmpID","Name","Month","Year","Total","Present","Salary","GenOn"):
            self.report_tree.heading(c, text=c)
        for row in data[:100]:
            self.report_tree.insert("", tk.END, values=row)

def main():
    try:
        init_db()
    except Exception as e:
        messagebox.showerror("Database Error", f"Failed to initialize DB:\n{e}")
        return
    app = PayrollApp()
    app.mainloop()

if __name__ == "__main__":
    main()
