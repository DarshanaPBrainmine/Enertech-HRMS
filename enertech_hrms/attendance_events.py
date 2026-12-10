# enertech_hrms/attendance_events.py
import frappe
from frappe.utils import getdate, today
from erpnext.setup.doctype.employee.employee import is_holiday

COMP_OFF_LEAVE_TYPE = "Compensatory Off"
FULL_DAY_HOURS = 6   # >= this many hours = full day comp off (adjust as per policy)
HALF_DAY_HOURS = 3   # >= this many hours = half day comp off


def create_comp_off_for_holiday_work(doc, method=None):
    # Only for attendance where the employee actually worked
    if doc.status not in ("Present", "Work From Home", "Half Day"):
        return

    # Check-in and check-out are both required
    if not (doc.in_time and doc.out_time):
        return

    if not is_holiday(doc.employee, doc.attendance_date, raise_exception=False):
        return

    hours = doc.working_hours or 0
    if hours >= FULL_DAY_HOURS:
        half_day = 0
    elif hours >= HALF_DAY_HOURS:
        half_day = 1
    else:
        return  # not enough hours for comp off

    # Avoid duplicates
    if frappe.db.exists(
        "Compensatory Leave Request",
        {
            "employee": doc.employee,
            "work_from_date": doc.attendance_date,
            "docstatus": ["!=", 2],
        },
    ):
        return

    clr = frappe.get_doc({
        "doctype": "Compensatory Leave Request",
        "employee": doc.employee,
        "leave_type": COMP_OFF_LEAVE_TYPE,
        "work_from_date": doc.attendance_date,
        "work_end_date": doc.attendance_date,
        "half_day": half_day,
        "half_day_date": doc.attendance_date if half_day else None,
        "reason": f"Auto: worked on holiday (Attendance {doc.name})",
    })
    clr.insert(ignore_permissions=True)
    clr.submit()


def cancel_comp_off_on_attendance_cancel(doc, method=None):
    for name in frappe.get_all(
        "Compensatory Leave Request",
        filters={
            "employee": doc.employee,
            "work_from_date": doc.attendance_date,
            "docstatus": 1,
            "reason": ["like", f"%{doc.name}%"],
        },
        pluck="name",
    ):
        frappe.get_doc("Compensatory Leave Request", name).cancel()


#fixing checkin and checkout 

def _set_log_type(name, log_type):
    frappe.db.set_value(
        "Employee Checkin", name, "log_type", log_type, update_modified=False
    )

def fix_daily_checkin_log_types(date=None, employee=None):
    """
    Daily 11 PM job (optionally for a single employee).
    - First log of the day  -> IN
    - Last log of the day   -> OUT (even if its type is IN)
    - Only one log          -> stays IN, no OUT
    - Middle logs are left untouched
    """
    day = getdate(date) if date else getdate(today())

    filters = {"time": ["between", [f"{day} 00:00:00", f"{day} 23:59:59"]]}
    if employee:
        filters["employee"] = employee

    logs = frappe.get_all(
        "Employee Checkin",
        filters=filters,
        fields=["name", "employee", "log_type", "time"],
        order_by="employee asc, time asc, creation asc",
    )

    # Group logs by employee
    by_employee = {}
    for log in logs:
        by_employee.setdefault(log.employee, []).append(log)

    changed = 0
    for emp, emp_logs in by_employee.items():
        first, last = emp_logs[0], emp_logs[-1]

        # Only one log: keep it as IN, no OUT
        if len(emp_logs) == 1:
            if first.log_type != "IN":
                _set_log_type(first.name, "IN")
                changed += 1
            continue

        # First log must be IN
        if first.log_type != "IN":
            _set_log_type(first.name, "IN")
            changed += 1

        # Last log must be OUT (even if it was IN)
        if last.log_type != "OUT":
            _set_log_type(last.name, "OUT")
            changed += 1

    frappe.db.commit()
    frappe.logger().info(f"Checkin log_type fix {day}: {changed} logs updated")