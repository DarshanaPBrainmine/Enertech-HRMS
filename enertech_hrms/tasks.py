
import smtplib
from email.header import Header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, formatdate, make_msgid

import frappe
from frappe.utils import getdate, today

# Name of the Email Account document whose SMTP settings are used to send.
# The sender address is always this account's email_id.
EMAIL_ACCOUNT = "hr"
SENDER_NAME = "EnerTech HR"

BIRTHDAY_TEMPLATE = "Birthday Wishes"
ANNIVERSARY_TEMPLATE = "Work Anniversary Wishes"


def _render(template_name, context):
    t = frappe.get_doc("Email Template", template_name)
    body = t.response_html if t.use_html else t.response
    subject = frappe.render_template(t.subject, context)
    message = frappe.render_template(body, context)
    return subject, message


def _send_single_mail(account, to, bcc, subject, html):
    """
    Send ONE real email: only `to` is visible in the "To" header and everyone
    else is in BCC. frappe.sendmail is not used because it creates a separate
    message per recipient.
    """
    sender = account.email_id
    login_id = (
        account.login_id
        if account.get("login_id_is_different") and account.login_id
        else account.email_id
    )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = Header(subject, "utf-8")
    msg["From"] = formataddr((SENDER_NAME, sender))
    msg["To"] = ", ".join(to)  # no Bcc header on purpose
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    msg.attach(MIMEText(html, "html", "utf-8"))

    host = account.smtp_server
    port = int(account.smtp_port or 587)

    if account.use_ssl:
        server = smtplib.SMTP_SSL(host, port, timeout=60)
    else:
        server = smtplib.SMTP(host, port, timeout=60)
        server.ehlo()
        if account.use_tls:
            server.starttls()
            server.ehlo()

    try:
        server.login(login_id, account.get_password("password"))
        refused = server.sendmail(sender, list(to) + list(bcc), msg.as_string())
    finally:
        try:
            server.quit()
        except Exception:
            pass

    if refused:
        frappe.log_error(
            title="Celebration mail: some recipients refused",
            message=str(refused),
        )


def _send(template_name, celebrants, account, to, bcc):
    if not celebrants or not bcc:
        return

    context = {
        "employees": celebrants,
        "names": ", ".join(c["employee_name"] for c in celebrants),
    }
    subject, message = _render(template_name, context)

    try:
        _send_single_mail(account, to, bcc, subject, message)
        print(f"Sent 1 mail: '{subject}' | To: {to} | BCC count: {len(bcc)}")
    except Exception:
        frappe.log_error(
            title=f"Celebration mail failed: {template_name}",
            message=frappe.get_traceback(),
        )
        raise


def send_celebration_mail(test_date=None, test_email=None):
    """
    Runs from the scheduler every day at 6 AM.

    test_date  : "YYYY-MM-DD" -> treat this date as today
    test_email : "a@x.com,b@x.com" -> send only to these addresses (in BCC)
                 instead of all employees
    """
    t = getdate(test_date) if test_date else getdate(today())
    account = frappe.get_doc("Email Account", EMAIL_ACCOUNT)

    employees = frappe.get_all(
        "Employee",
        filters={"status": "Active"},
        fields=[
            "employee_name", "designation", "date_of_birth", "date_of_joining",
            "prefered_email", "company_email", "personal_email",
        ],
    )

    to = [account.email_id]  # visible "To" is the HR account address only

    if test_email:
        bcc = [e.strip() for e in test_email.split(",") if e.strip()]
    else:
        bcc = []
        for e in employees:
            email = e.prefered_email or e.company_email or e.personal_email
            if email and email not in bcc and email not in to:
                bcc.append(email)

    birthdays = [
        {"employee_name": e.employee_name, "designation": e.designation}
        for e in employees
        if e.date_of_birth
        and (e.date_of_birth.month, e.date_of_birth.day) == (t.month, t.day)
    ]

    anniversaries = [
        {
            "employee_name": e.employee_name,
            "designation": e.designation,
            "years": t.year - e.date_of_joining.year,
        }
        for e in employees
        if e.date_of_joining
        and (e.date_of_joining.month, e.date_of_joining.day) == (t.month, t.day)
        and e.date_of_joining.year < t.year
    ]

    print(
        f"Date: {t} | Birthdays: {len(birthdays)} | "
        f"Anniversaries: {len(anniversaries)} | BCC: {len(bcc)}"
    )

    _send(BIRTHDAY_TEMPLATE, birthdays, account, to, bcc)
    _send(ANNIVERSARY_TEMPLATE, anniversaries, account, to, bcc)