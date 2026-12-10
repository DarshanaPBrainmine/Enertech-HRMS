frappe.pages["daily-update"].on_page_load = function (wrapper) {

    let page = frappe.ui.make_app_page({
        parent: wrapper,
        title: "Todays Update",
        single_column: true
    });


    // =========================================================
    // GET THE PAGE CONTAINER
    // =========================================================

    let $container = $(wrapper).find(".layout-main-section");


    // =========================================================
    // PAGE HTML
    // =========================================================

    $container.html(`

        <div class="hr-dashboard">

            <!-- HEADER -->
            <div class="hr-dashboard-header">

                <div>
                    <h2>Todays Update</h2>

                    <div class="hr-dashboard-date">
                        <span id="dashboard-date"></span>
                    </div>
                </div>

                <button class="btn btn-default" id="refresh-dashboard">
                    🔄 Refresh
                </button>

            </div>


            <!-- SUMMARY CARDS -->
            <div class="hr-summary-grid">

                <div class="hr-summary-card">
                    <div class="summary-icon">🎂</div>
                    <div>
                        <div class="summary-title">Birthdays Today</div>
                        <div class="summary-number" id="birthday-count">0</div>
                    </div>
                </div>

                <div class="hr-summary-card">
                    <div class="summary-icon">🎉</div>
                    <div>
                        <div class="summary-title">Anniversaries</div>
                        <div class="summary-number" id="anniversary-count">0</div>
                    </div>
                </div>

                <div class="hr-summary-card">
                    <div class="summary-icon">🏖️</div>
                    <div>
                        <div class="summary-title">On Leave Today</div>
                        <div class="summary-number" id="leave-count">0</div>
                    </div>
                </div>

                <div class="hr-summary-card">
                    <div class="summary-icon">🏠</div>
                    <div>
                        <div class="summary-title">Work From Home</div>
                        <div class="summary-number" id="wfh-count">0</div>
                    </div>
                </div>

            </div>


            <!-- DASHBOARD GRID -->
            <div class="hr-dashboard-grid">

                <!-- BIRTHDAYS -->
                <div class="hr-section">
                    <div class="hr-section-header">
                        <span>🎂 Birthdays Today</span>
                        <span class="section-count" id="birthday-section-count">0</span>
                    </div>
                    <div id="birthdays-list">
                        <div class="hr-loading">Loading...</div>
                    </div>
                </div>

                <!-- ANNIVERSARIES -->
                <div class="hr-section">
                    <div class="hr-section-header">
                        <span>🎉 Work Anniversaries</span>
                        <span class="section-count" id="anniversary-section-count">0</span>
                    </div>
                    <div id="anniversaries-list">
                        <div class="hr-loading">Loading...</div>
                    </div>
                </div>

                <!-- LEAVE -->
                <div class="hr-section">
                    <div class="hr-section-header">
                        <span>🏖️ On Leave Today</span>
                        <span class="section-count" id="leave-section-count">0</span>
                    </div>
                    <div id="leave-list">
                        <div class="hr-loading">Loading...</div>
                    </div>
                </div>

                <!-- WFH -->
                <div class="hr-section">
                    <div class="hr-section-header">
                        <span>🏠 Work From Home</span>
                        <span class="section-count" id="wfh-section-count">0</span>
                    </div>
                    <div id="wfh-list">
                        <div class="hr-loading">Loading...</div>
                    </div>
                </div>

                <!-- UPCOMING BIRTHDAYS -->
                <div class="hr-section">
                    <div class="hr-section-header">
                        <span>🎈 Upcoming Birthdays</span>
                        <span class="section-count" id="upcoming-birthday-count">0</span>
                    </div>
                    <div id="upcoming-birthdays-list">
                        <div class="hr-loading">Loading...</div>
                    </div>
                </div>

                <!-- UPCOMING ANNIVERSARIES -->
                <div class="hr-section">
                    <div class="hr-section-header">
                        <span>🥂 Upcoming Anniversaries</span>
                        <span class="section-count" id="upcoming-anniversary-count">0</span>
                    </div>
                    <div id="upcoming-anniversaries-list">
                        <div class="hr-loading">Loading...</div>
                    </div>
                </div>

            </div>

        </div>

    `);


    // =========================================================
    // LOAD DATA
    // =========================================================

    function load_dashboard() {

        frappe.call({

            // Enertech backend method (apps/enertech_hrms/enertech_hrms/api.py)
            method: "enertech_hrms.api.get_daily_hr_status",

            callback: function (r) {

                if (r.exc) {
                    console.error(r.exc);
                    return;
                }

                render_dashboard(r.message || {});

            },

            error: function (error) {
                console.error("API ERROR:", error);
            }

        });

    }


    // =========================================================
    // RENDER
    // =========================================================

    function render_dashboard(data) {

        let birthdays = data.birthdays || [];
        let anniversaries = data.anniversaries || [];
        let leaves = data.on_leave || [];
        let wfh = data.work_from_home || [];
        let up_birthdays = data.upcoming_birthdays || [];
        let up_anniversaries = data.upcoming_anniversaries || [];


        // DATE

        if (data.date) {

            let date = frappe.datetime.str_to_obj(data.date);

            $container
                .find("#dashboard-date")
                .text(frappe.datetime.obj_to_user(date));

        }


        // COUNTS

        $container.find("#birthday-count").text(birthdays.length);
        $container.find("#anniversary-count").text(anniversaries.length);
        $container.find("#leave-count").text(leaves.length);
        $container.find("#wfh-count").text(wfh.length);

        $container.find("#birthday-section-count").text(birthdays.length);
        $container.find("#anniversary-section-count").text(anniversaries.length);
        $container.find("#leave-section-count").text(leaves.length);
        $container.find("#wfh-section-count").text(wfh.length);

        $container.find("#upcoming-birthday-count").text(up_birthdays.length);
        $container.find("#upcoming-anniversary-count").text(up_anniversaries.length);


        // LISTS

        render_birthdays(birthdays);
        render_anniversaries(anniversaries);
        render_leaves(leaves);
        render_wfh(wfh);

        render_upcoming(
            up_birthdays,
            "#upcoming-birthdays-list",
            "🎈",
            "No upcoming birthdays",
            false
        );

        render_upcoming(
            up_anniversaries,
            "#upcoming-anniversaries-list",
            "🥂",
            "No upcoming anniversaries",
            true
        );

    }


    // =========================================================
    // BIRTHDAYS
    // =========================================================

    function render_birthdays(list) {

        let $list = $container.find("#birthdays-list");

        if (!list.length) {

            $list.html(`
                <div class="hr-empty">
                    <div class="empty-icon">🎂</div>
                    No birthdays today
                </div>
            `);

            return;

        }

        let html = "";

        list.forEach(function (employee) {

            html += `
                <div class="employee-row">

                    <div class="employee-avatar">
                        ${avatar_html(employee)}
                    </div>

                    <div class="employee-info">
                        <div class="employee-name">
                            ${escape_html(employee.employee_name)}
                        </div>
                        <div class="employee-meta">
                            ${employee.department ? escape_html(employee.department) : ""}
                        </div>
                    </div>

                </div>
            `;

        });

        $list.html(html);

    }


    // =========================================================
    // ANNIVERSARIES
    // =========================================================

    function render_anniversaries(list) {

        let $list = $container.find("#anniversaries-list");

        if (!list.length) {

            $list.html(`
                <div class="hr-empty">
                    <div class="empty-icon">🎉</div>
                    No anniversaries today
                </div>
            `);

            return;

        }

        let html = "";

        list.forEach(function (employee) {

            let years = Number(employee.years || 0);

            html += `
                <div class="employee-row">

                    <div class="employee-avatar">
                        ${avatar_html(employee)}
                    </div>

                    <div class="employee-info">
                        <div class="employee-name">
                            ${escape_html(employee.employee_name)}
                        </div>
                        <div class="employee-meta">
                            ${employee.department ? escape_html(employee.department) : ""}
                        </div>
                    </div>

                    <div class="anniversary-years">
                        <strong>${years}</strong>
                        <span>${years === 1 ? "year" : "years"}</span>
                    </div>

                </div>
            `;

        });

        $list.html(html);

    }


    // =========================================================
    // LEAVE
    // =========================================================

    function render_leaves(list) {

        let $list = $container.find("#leave-list");

        if (!list.length) {

            $list.html(`
                <div class="hr-empty">
                    <div class="empty-icon">🏖️</div>
                    No employees are on leave today
                </div>
            `);

            return;

        }

        let html = "";

        list.forEach(function (leave) {

            html += `
                <div class="employee-row">

                    <div class="employee-avatar">
                        <span>${get_initials(leave.employee_name)}</span>
                    </div>

                    <div class="employee-info">
                        <div class="employee-name">
                            ${escape_html(leave.employee_name)}
                        </div>
                        ${
                            Number(leave.half_day) === 1
                            ? `<div class="employee-meta">Half Day</div>`
                            : ""
                        }
                    </div>

                </div>
            `;

        });

        $list.html(html);

    }


    // =========================================================
    // WFH
    // =========================================================

    function render_wfh(list) {

        let $list = $container.find("#wfh-list");

        if (!list.length) {

            $list.html(`
                <div class="hr-empty">
                    <div class="empty-icon">🏠</div>
                    No employees are working from home today
                </div>
            `);

            return;

        }

        let html = "";

        list.forEach(function (employee) {

            html += `
                <div class="employee-row">

                    <div class="employee-avatar">
                        ${avatar_html(employee)}
                    </div>

                    <div class="employee-info">
                        <div class="employee-name">
                            ${escape_html(employee.employee_name)}
                        </div>
                        <div class="employee-meta">
                            ${employee.department ? escape_html(employee.department) : ""}
                        </div>
                    </div>

                </div>
            `;

        });

        $list.html(html);

    }


    // =========================================================
    // UPCOMING (BIRTHDAYS / ANNIVERSARIES)
    // =========================================================

    function render_upcoming(list, selector, icon, empty_text, show_years) {

        let $list = $container.find(selector);

        if (!list.length) {

            $list.html(`
                <div class="hr-empty">
                    <div class="empty-icon">${icon}</div>
                    ${empty_text}
                </div>
            `);

            return;

        }

        let html = "";

        list.forEach(function (employee) {

            let days = Number(employee.days_left || 0);
            let when = days === 1 ? "Tomorrow" : `In ${days} days`;

            let date_label = frappe.datetime.str_to_user(employee.date);

            let meta = [
                employee.department ? escape_html(employee.department) : "",
                show_years
                    ? `${employee.years} ${employee.years === 1 ? "year" : "years"}`
                    : ""
            ].filter(Boolean).join(" • ");

            html += `
                <div class="employee-row">

                    <div class="employee-avatar">
                        ${avatar_html(employee)}
                    </div>

                    <div class="employee-info">
                        <div class="employee-name">
                            ${escape_html(employee.employee_name)}
                        </div>
                        <div class="employee-meta">${meta}</div>
                    </div>

                    <div class="upcoming-date">
                        <strong>${date_label}</strong>
                        <span>${when}</span>
                    </div>

                </div>
            `;

        });

        $list.html(html);

    }


    // =========================================================
    // HELPERS
    // =========================================================

    function avatar_html(employee) {

        if (employee.image) {
            return `<img src="${escape_html(employee.image)}">`;
        }

        return `<span>${get_initials(employee.employee_name)}</span>`;

    }


    function get_initials(name) {

        if (!name) {
            return "?";
        }

        return String(name)
            .trim()
            .split(/\s+/)
            .slice(0, 2)
            .map(function (word) {
                return word.charAt(0).toUpperCase();
            })
            .join("");

    }


    function escape_html(value) {

        if (!value) {
            return "";
        }

        return frappe.utils.escape_html(String(value));

    }


    // =========================================================
    // REFRESH
    // =========================================================

    $container
        .find("#refresh-dashboard")
        .on("click", function () {
            load_dashboard();
        });


    // =========================================================
    // INITIAL LOAD
    // =========================================================

    load_dashboard();

};