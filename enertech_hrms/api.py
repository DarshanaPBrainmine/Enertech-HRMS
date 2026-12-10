import frappe
from datetime import date
from frappe.utils import getdate, today


# -------------------------------------------------------------------
# Upcoming events helpers
# -------------------------------------------------------------------

def _next_occurrence(d, today_date):
    """Next date (strictly after today) on which this day/month occurs."""

    def safe(year):
        try:
            return d.replace(year=year)
        except ValueError:  # 29 Feb in a non-leap year
            return date(year, 3, 1)

    nxt = safe(today_date.year)
    if nxt <= today_date:
        nxt = safe(today_date.year + 1)
    return nxt


def _get_upcoming_events(employees, today_date, limit=5):
    birthdays, anniversaries = [], []

    for emp in employees:
        if emp.date_of_birth:
            nxt = _next_occurrence(getdate(emp.date_of_birth), today_date)
            birthdays.append({
                "employee_name": emp.employee_name,
                "department": emp.department,
                "designation": emp.designation,
                "image": emp.image,
                "date": str(nxt),
                "days_left": (nxt - today_date).days,
            })

        if emp.date_of_joining:
            joining = getdate(emp.date_of_joining)
            nxt = _next_occurrence(joining, today_date)
            years = nxt.year - joining.year

            if years >= 1:
                anniversaries.append({
                    "employee_name": emp.employee_name,
                    "department": emp.department,
                    "designation": emp.designation,
                    "image": emp.image,
                    "date": str(nxt),
                    "days_left": (nxt - today_date).days,
                    "years": years,
                })

    sort_key = lambda x: (x["days_left"], (x["employee_name"] or "").lower())

    return (
        sorted(birthdays, key=sort_key)[:limit],
        sorted(anniversaries, key=sort_key)[:limit],
    )


# -------------------------------------------------------------------
# Work From Home helper
# -------------------------------------------------------------------

def _get_wfh_employee_ids(today_date):
    """
    Employees working from home today. Sources (each one is optional, so
    this works whichever WFH setup the site has):
      1. Attendance with status "Work From Home"   (Enertech plan)
      2. Employee.custom_work_mode = "Work From Home" (permanent WFH, if the field exists)
      3. Submitted "Work From Home Request" covering today (if that doctype exists)
    """
    ids = set()

    # 1. Attendance marked as Work From Home today
    ids.update(
        frappe.get_all(
            "Attendance",
            filters={
                "docstatus": 1,
                "attendance_date": today_date,
                "status": "Work From Home",
            },
            pluck="employee",
        )
    )

    # 2. Permanent WFH flag on Employee
    if frappe.get_meta("Employee").has_field("custom_work_mode"):
        ids.update(
            frappe.get_all(
                "Employee",
                filters={"status": "Active", "custom_work_mode": "Work From Home"},
                pluck="name",
            )
        )

    # 3. Approved WFH requests
    if frappe.db.exists("DocType", "Work From Home Request"):
        ids.update(
            frappe.get_all(
                "Work From Home Request",
                filters={
                    "docstatus": 1,
                    "from_date": ["<=", today_date],
                    "to_date": [">=", today_date],
                },
                pluck="employee",
            )
        )

    return ids


# -------------------------------------------------------------------
# Daily HR Status API (used by the "Daily Update" page)
# -------------------------------------------------------------------

@frappe.whitelist()
def get_daily_hr_status():
    today_date = getdate(today())

    result = {
        "date": str(today_date),
        "birthdays": [],
        "anniversaries": [],
        "on_leave": [],
        "work_from_home": [],
        "upcoming_birthdays": [],
        "upcoming_anniversaries": [],
    }

    # =========================================================
    # Employees
    # =========================================================

    employees = frappe.get_all(
        "Employee",
        filters={"status": "Active"},
        fields=[
            "name",
            "employee_name",
            "department",
            "designation",
            "date_of_birth",
            "date_of_joining",
            "image",
        ],
        order_by="employee_name asc",
    )

    # =========================================================
    # Birthdays today
    # =========================================================

    for emp in employees:
        if emp.date_of_birth:
            dob = getdate(emp.date_of_birth)

            if dob.month == today_date.month and dob.day == today_date.day:
                result["birthdays"].append({
                    "employee_name": emp.employee_name,
                    "department": emp.department,
                    "designation": emp.designation,
                    "image": emp.image,
                })

    # =========================================================
    # Work anniversaries today
    # =========================================================

    for emp in employees:
        if emp.date_of_joining:
            joining = getdate(emp.date_of_joining)

            if joining.month == today_date.month and joining.day == today_date.day:
                years = today_date.year - joining.year
                if years >= 1:  # skip people who joined today
                    result["anniversaries"].append({
                        "employee_name": emp.employee_name,
                        "department": emp.department,
                        "designation": emp.designation,
                        "image": emp.image,
                        "years": years,
                    })

    # =========================================================
    # Employees on leave today
    # =========================================================

    leaves = frappe.get_all(
        "Leave Application",
        filters={
            "docstatus": 1,
            "status": "Approved",
            "from_date": ["<=", today_date],
            "to_date": [">=", today_date],
        },
        fields=["employee_name", "half_day", "status"],
        order_by="employee_name asc",
    )

    for leave in leaves:
        result["on_leave"].append({
            "employee_name": leave.employee_name,
            "half_day": leave.half_day,
            "status": leave.status,
        })

    # =========================================================
    # Employees working from home today
    # =========================================================

    employee_by_id = {emp.name: emp for emp in employees}

    wfh_ids = [i for i in _get_wfh_employee_ids(today_date) if i in employee_by_id]
    wfh_ids.sort(key=lambda i: (employee_by_id[i].employee_name or "").lower())

    for emp_id in wfh_ids:
        emp = employee_by_id[emp_id]
        result["work_from_home"].append({
            "employee_name": emp.employee_name,
            "department": emp.department,
            "designation": emp.designation,
            "image": emp.image,
        })

    # =========================================================
    # Upcoming birthdays & anniversaries (next 5 each)
    # =========================================================

    upcoming_birthdays, upcoming_anniversaries = _get_upcoming_events(
        employees, today_date, limit=5
    )

    result["upcoming_birthdays"] = upcoming_birthdays
    result["upcoming_anniversaries"] = upcoming_anniversaries

    return result