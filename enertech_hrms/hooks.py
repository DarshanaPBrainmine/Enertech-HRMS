app_name = "enertech_hrms"
app_title = "Enertech HRMS"
app_publisher = "shrey"
app_description = "Enertech HRMS"
app_email = "shreysavagave@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "enertech_hrms",
# 		"logo": "/assets/enertech_hrms/logo.png",
# 		"title": "Enertech HRMS",
# 		"route": "/enertech_hrms",
# 		"has_permission": "enertech_hrms.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/enertech_hrms/css/enertech_hrms.css"
# app_include_js = "/assets/enertech_hrms/js/enertech_hrms.js"
# app_include_js = ["/assets/enertech_hrms/js/location_tracker.js"]

# include js, css files in header of web template
# web_include_css = "/assets/enertech_hrms/css/enertech_hrms.css"
# web_include_js = "/assets/enertech_hrms/js/enertech_hrms.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "enertech_hrms/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

doctype_js = {
    "Attendance": "public/js/attendance_location.js",
    "Service Engineer Attendence": "public/js/attendance_location.js",
}

doctype_list_js = {
    "Attendance": "public/js/attendance_list.js",
    "Expense Claim": "public/js/expense_claim_list.js",
}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "enertech_hrms/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "enertech_hrms.utils.jinja_methods",
# 	"filters": "enertech_hrms.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "enertech_hrms.install.before_install"
# after_install = "enertech_hrms.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "enertech_hrms.uninstall.before_uninstall"
# after_uninstall = "enertech_hrms.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "enertech_hrms.utils.before_app_install"
# after_app_install = "enertech_hrms.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "enertech_hrms.utils.before_app_uninstall"
# after_app_uninstall = "enertech_hrms.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "enertech_hrms.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# Leave approve hotana junya attendance auto-cancel karnyasathi
# (standard "Attendance is already marked" warning replace karto)
override_doctype_class = {
    "Leave Application": "enertech_hrms.overrides.CustomLeaveApplication"
}

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }
doc_events = {
    "Attendance": {
        "on_submit": "enertech_hrms.attendance_events.create_comp_off_for_holiday_work",
        "on_cancel": "enertech_hrms.attendance_events.cancel_comp_off_on_attendance_cancel",
    }
}

# Scheduled Tasks
# ---------------

# Birthday & Work Anniversary mail: every day at 6 AM (site timezone)
# Daily checkin log_type fix: every day at 11 PM
scheduler_events = {
    "cron": {
        "0 6 * * *": [
            "enertech_hrms.tasks.send_celebration_mail"
        ],
        "0 23 * * *": [
            "enertech_hrms.attendance_events.fix_daily_checkin_log_types"
        ],
    }
}

# scheduler_events = {
# 	"all": [
# 		"enertech_hrms.tasks.all"
# 	],
# 	"daily": [
# 		"enertech_hrms.tasks.daily"
# 	],
# 	"hourly": [
# 		"enertech_hrms.tasks.hourly"
# 	],
# 	"weekly": [
# 		"enertech_hrms.tasks.weekly"
# 	],
# 	"monthly": [
# 		"enertech_hrms.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "enertech_hrms.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "enertech_hrms.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "enertech_hrms.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["enertech_hrms.utils.before_request"]
# after_request = ["enertech_hrms.utils.after_request"]

# Job Events
# ----------
# before_job = ["enertech_hrms.utils.before_job"]
# after_job = ["enertech_hrms.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"enertech_hrms.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

# Fixtures
# --------
fixtures = [
    {
        "dt": "Workspace",
        "filters": [
            ["module", "=", "Enertech HRMS"]
        ]
    },
    {
        "dt": "Email Template",
        "filters": [
            ["name", "in", ["Birthday Wishes", "Work Anniversary Wishes"]]
        ]
    },
    {
        "dt": "Custom Field",
        "filters": [
            ["name", "in", [
                "Attendance-custom_late_count",
                "Attendance-custom_late_half_day",
                "Employee-custom_late_grace_override_minutes",
            ]]
        ]
    },
    {
        "dt": "Workflow",
        "filters": [
            ["name", "in", ["Leave Application"]]
        ]
    },
    {
        "dt": "Workflow State",
        "filters": [
            ["name", "in", [
                "Pending Leave Approver",
                "Pending HR Approval",
                "Approved",
                "Rejected",
            ]]
        ]
    },
    {
        "dt": "Workflow Action Master",
        "filters": [
            ["name", "in", [
                "Approve",
                "Reject",
            ]]
        ]
    },
]