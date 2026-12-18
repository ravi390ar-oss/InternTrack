import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "interntrack.db"

def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS companies(company_id INTEGER PRIMARY KEY AUTOINCREMENT, company_name TEXT NOT NULL, website TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS applications(application_id INTEGER PRIMARY KEY AUTOINCREMENT, company_id INTEGER NOT NULL, job_role TEXT NOT NULL, location TEXT, application_date TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN('Applied', 'Assessment', 'Interview', 'Selected', 'Rejected', 'Withdrawn')), stipend INTEGER, FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE RESTRICT)")

    conn.commit()
    conn.close()

init_db()

def add_application(company_name, job_role, application_date, status, website, location, stipend, allow_duplicate=False):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT company_id FROM companies WHERE company_name = ?",
        (company_name,)
    )
    result = cur.fetchone()

    if result is not None:
        company_id = result[0]
    else:
        cur.execute(
            "INSERT INTO companies(company_name, website) VALUES (?, ?)",
            (company_name, website)
        )
        company_id = cur.lastrowid

    cur.execute(
        """SELECT application_id FROM applications
        WHERE company_id = ? AND job_role = ?""",
        (company_id, job_role)
    )
    duplicate = cur.fetchone()

    if duplicate is not None and not allow_duplicate:
        conn.close()
        return "duplicate"

    # Insert application
    cur.execute(
        """INSERT INTO applications
        (company_id, job_role, application_date, status, location, stipend)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (company_id, job_role, application_date, status, location, stipend)
    )

    conn.commit()
    conn.close()

    return "success"



def view_all_applications():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT c.company_name,a.application_id, a.job_role,a.application_date,a.status,a.location,a.stipend FROM companies c INNER JOIN applications a ON c.company_id = a.company_id")
    records = cur.fetchall()
    conn.close()
    return records



def search_application(search_term):
    conn = connect_db()
    cur = conn.cursor()
    search_term = f"%{search_term}%"
    cur.execute("SELECT c.company_name ,a.job_role FROM companies c INNER JOIN applications a ON c.company_id = a.company_id WHERE job_role LIKE ?",(search_term,))
    result = cur.fetchall()
    conn.close()
    return result

def update_application_status(application_id, new_status):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("UPDATE applications SET status = ? WHERE application_id = ?",(new_status,application_id))
    rows_affected = cur.rowcount
    conn.commit()
    conn.close()
    return rows_affected
  


def status_check(application_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT status FROM applications WHERE application_id = ?",(application_id,))
    result = cur.fetchone()
    conn.close()
    return result



def filter_status(status):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT c.company_name,a.application_id, a.job_role,a.application_date,a.status,a.location,a.stipend FROM companies c INNER JOIN applications a ON c.company_id = a.company_id WHERE a.status = ?",(status,))
    result = cur.fetchall()
    conn.close()
    return result

def filter_by_company(company_name):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT c.company_name,a.application_id, a.job_role,a.application_date,a.status,a.location,a.stipend FROM companies c INNER JOIN applications a ON c.company_id = a.company_id WHERE c.company_name = ?",(company_name,))
    result = cur.fetchall()
    conn.close()
    return result

def filter_by_role(job_role):
    conn = connect_db()
    cur = conn.cursor()
    job_role = f"%{job_role}%"
    cur.execute("SELECT c.company_name,a.application_id, a.job_role,a.application_date,a.status,a.location,a.stipend FROM companies c INNER JOIN applications a ON c.company_id = a.company_id WHERE a.job_role LIKE ?",(job_role,))
    res = cur.fetchall()
    conn.close()
    return res


def view_dashboard():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")
    res = cur.fetchall()
    conn.close()
    return res


def view_dashboard_by_company():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT c.company_name, COUNT(*) FROM companies c INNER JOIN applications a ON c.company_id = a.company_id GROUP BY c.company_name")
    res = cur.fetchall()
    conn.close()
    return res

def total_applications():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM applications")
    res = cur.fetchone()
    conn.close()
    return res



