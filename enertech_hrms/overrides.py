import frappe
from frappe import _
from frappe.utils import getdate

from hrms.hr.doctype.leave_application.leave_application import LeaveApplication

# Ya status chi attendance leave approve hotana cancel hoil
CANCELLABLE_STATUSES = ["Present", "Half Day", "Work From Home"]


class CustomLeaveApplication(LeaveApplication):
    def validate_attendance(self):
        """
        Standard HRMS check "Attendance is already marked" thrown karto.
        Ithe to replace kela ahe:
        - Leave fakt Approved + Submitted hotana: junya attendance cancel kara
        - Tya aadhi (Open / Pending / Rejected): kahich cancel karu naka, warning pan nako
        """
        if self.status != "Approved" or self.docstatus != 1:
            return

        # Single day half-day leave: attendance cancel karu naka,
        # HRMS on_submit madhe status "Half Day" mhanun update karto
        if self.half_day and getdate(self.from_date) == getdate(self.to_date):
            return

        cancel_existing_attendance(self)


def cancel_existing_attendance(doc, method=None):
    # Salary slip adhich submit asel tar block kara (payroll mismatch tala)
    validate_no_submitted_salary_slip(doc)

    # Multi-day leave madhe half day date chi attendance sodun dya
    skip_date = getdate(doc.half_day_date) if doc.half_day and doc.half_day_date else None

    attendances = frappe.get_all(
        "Attendance",
        filters={
            "employee": doc.employee,
            "attendance_date": ["between", [doc.from_date, doc.to_date]],
            "docstatus": 1,
            "status": ["in", CANCELLABLE_STATUSES],
        },
        fields=["name", "attendance_date", "status"],
    )

    for att in attendances:
        if skip_date and getdate(att.attendance_date) == skip_date:
            continue

        att_doc = frappe.get_doc("Attendance", att.name)
        att_doc.flags.ignore_permissions = True

        # Audit trail: kon-ti attendance, kashamule cancel zali
        att_doc.add_comment(
            "Comment",
            _("Auto-cancelled because Leave Application {0} was approved (original status: {1})").format(
                doc.name, att.status
            ),
        )
        att_doc.cancel()


def validate_no_submitted_salary_slip(doc):
    slip = frappe.db.exists(
        "Salary Slip",
        {
            "employee": doc.employee,
            "docstatus": 1,
            "start_date": ["<=", doc.to_date],
            "end_date": [">=", doc.from_date],
        },
    )
    if slip:
        frappe.throw(
            _("Salary Slip {0} is already submitted for this period. "
              "Attendance cannot be auto-cancelled; please contact HR.").format(slip)
        )