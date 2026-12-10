import json
import os
from datetime import datetime
import html

JSON_PATH = os.path.join("reports", "testpilot_qa_results.json")
OUTPUT_HTML = os.path.join("reports", "TESTPILOT_EXECUTIVE_QA_SUMMARY.html")

TEST_CASE_CATALOG = {
    "test_backend_health_and_mongodb": ("TC-01", "Infrastructure", "Verify Render backend /api/health returns 200 OK & MongoDB dbState=connected"),
    "test_security_headers_and_cors": ("TC-02", "Security & CORS", "Verify CORS Allow-Origin policy and Netlify security headers"),
    "test_spa_direct_route_reloads[/login]": ("TC-03", "SPA Routing", "Verify direct reload on /login renders SPA without 404"),
    "test_spa_direct_route_reloads[/reset-password]": ("TC-04", "SPA Routing", "Verify direct reload on /reset-password renders SPA without 404"),
    "test_spa_direct_route_reloads[/verify-email]": ("TC-05", "SPA Routing", "Verify direct reload on /verify-email renders SPA without 404"),
    "test_demo_account_login": ("TC-06", "Authentication", "1-click 'Continue with Demo Account' redirects to /dashboard"),
    "test_live_registration_and_sign_out": ("TC-07", "Authentication", "Register new QA user -> /dashboard -> Sign Out -> /login"),
    "test_invalid_login_shows_error_banner": ("TC-08", "Authentication", "Invalid credentials display error alert banner on /login"),
    "test_forgot_password_confirmation_notice": ("TC-09", "Authentication", "Forgot Password flow submits recovery email & shows confirmation notice"),
    "test_create_project_and_run_24_point_scan": ("TC-10", "Scan Engine", "Create project (SauceDemo), run 24-point scan, verify Desktop/Mobile visuals & PDF export"),
    "test_ssrf_url_blocking[http://localhost:5000]": ("TC-11", "Security (SSRF)", "Block internal localhost URL (http://localhost:5000) during project creation"),
    "test_ssrf_url_blocking[http://127.0.0.1]": ("TC-12", "Security (SSRF)", "Block loopback IP URL (http://127.0.0.1) during project creation"),
    "test_sidebar_route_health_and_zero_errors[/dashboard]": ("TC-13", "Core Modules", "Load /dashboard with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/projects]": ("TC-14", "Core Modules", "Load /projects with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/uptime]": ("TC-15", "Core Modules", "Load /uptime with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/issues]": ("TC-16", "Core Modules", "Load /issues with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/ai-analyzer]": ("TC-17", "Core Modules", "Load /ai-analyzer with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/analytics]": ("TC-18", "Core Modules", "Load /analytics with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/visual-regression]": ("TC-19", "Core Modules", "Load /visual-regression with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/team]": ("TC-20", "Core Modules", "Load /team with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/subscription]": ("TC-21", "Core Modules", "Load /subscription with zero SEVERE console errors & zero HTTP 5xx"),
    "test_sidebar_route_health_and_zero_errors[/settings]": ("TC-22", "Core Modules", "Load /settings with zero SEVERE console errors & zero HTTP 5xx"),
    "test_subscription_plans_and_billing_toggle": ("TC-23", "Billing UI", "Verify /subscription pricing cards render and Monthly/Annual toggle updates UI"),
    "test_settings_controls_rendered": ("TC-24", "Settings UI", "Verify /settings interactive configuration inputs and switches render"),
    "test_login_no_horizontal_overflow[desktop_1440x900-1440-900]": ("TC-25", "Responsive", "Verify zero horizontal overflow on /login at Desktop (1440x900)"),
    "test_login_no_horizontal_overflow[mobile_390x844-390-844]": ("TC-26", "Responsive", "Verify zero horizontal overflow on /login at Mobile (390x844)"),
    "test_dashboard_no_horizontal_overflow[desktop_1440x900-1440-900]": ("TC-27", "Responsive", "Verify zero horizontal overflow on /dashboard at Desktop (1440x900)"),
    "test_dashboard_no_horizontal_overflow[mobile_390x844-390-844]": ("TC-28", "Responsive", "Verify zero horizontal overflow on /dashboard at Mobile (390x844)"),
    "test_cleanup_temporary_qa_projects": ("TC-29", "Housekeeping", "Delete temporary 'QA ' projects created during E2E test execution"),
}


def build_executive_html():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    metrics = data["metrics"]
    results = data["results"]

    rows_html = []
    defects_html = []

    for idx, r in enumerate(results, start=1):
        name = r["name"]
        tc_id, module, scenario = TEST_CASE_CATALOG.get(
            name, (f"TC-{idx:02d}", "General", name.replace("_", " "))
        )
        outcome = r["outcome"].upper()
        badge_cls = "badge-pass" if outcome == "PASSED" else "badge-fail"
        status_label = "PASS" if outcome == "PASSED" else "FAIL"
        duration = f"{r['duration_sec']:.2f}s"

        defect_summary = "—"
        screenshot_link = "—"
        if r.get("screenshot") and os.path.exists(r["screenshot"]):
            rel_shot = os.path.relpath(r["screenshot"], "reports").replace("\\", "/")
            screenshot_link = f'<a href="{rel_shot}" target="_blank" class="shot-link">View Screenshot</a>'

        if outcome == "FAILED":
            err_lines = [line.strip() for line in (r.get("error") or "").splitlines() if line.strip()]
            short_err = next((l for l in err_lines if l.startswith("E   ")), err_lines[-1] if err_lines else "Assertion failed")
            defect_id = f"DEF-{idx:02d}"
            defect_summary = f'<span class="defect-tag">{defect_id}</span> {html.escape(short_err[:140])}'
            defects_html.append(f"""
            <div class="defect-card">
                <div class="defect-header">
                    <span class="defect-tag">{defect_id}</span>
                    <strong>{tc_id} — {html.escape(scenario)}</strong>
                    <span class="severity-badge">Severity: Medium | Priority: P2</span>
                </div>
                <p><strong>Module:</strong> {html.escape(module)} | <strong>Test Function:</strong> <code>{html.escape(name)}</code></p>
                <pre class="trace-box">{html.escape((r.get("error") or "")[:1200])}</pre>
                <div class="defect-footer">{screenshot_link}</div>
            </div>
            """)

        rows_html.append(f"""
        <tr data-status="{status_label}">
            <td><strong>{tc_id}</strong></td>
            <td><span class="mod-pill">{html.escape(module)}</span></td>
            <td>{html.escape(scenario)}</td>
            <td><span class="badge {badge_cls}">{status_label}</span></td>
            <td>{duration}</td>
            <td>{defect_summary}</td>
            <td>{screenshot_link}</td>
        </tr>
        """)

    defect_section = (
        "".join(defects_html)
        if defects_html
        else '<div class="no-defects">Zero active defects detected. All 29 end-to-end assertions passed.</div>'
    )

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>TestPilot QA Executive Report</title>
<style>
  :root {{
    --bg: #0f172a; --card: #1e293b; --border: #334155; --text: #f8fafc;
    --muted: #94a3b8; --pass: #10b981; --fail: #ef4444; --accent: #38bdf8;
  }}
  * {{ box-sizing: border-box; font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
  body {{ margin: 0; background: var(--bg); color: var(--text); padding: 28px; }}
  .container {{ max-width: 1360px; margin: 0 auto; }}
  header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 24px; }}
  h1 {{ margin: 0; font-size: 1.65rem; }}
  .meta {{ color: var(--muted); font-size: 0.9rem; margin-top: 6px; }}
  .meta a {{ color: var(--accent); text-decoration: none; }}
  .gh-btn {{ background: #24292f; color: #fff; border: 1px solid #475569; padding: 10px 16px; border-radius: 8px; text-decoration: none; font-weight: 600; font-size: 0.9rem; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 16px; margin-bottom: 28px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }}
  .kpi .label {{ color: var(--muted); font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.05em; }}
  .kpi .value {{ font-size: 2rem; font-weight: 700; margin-top: 6px; }}
  .pass-txt {{ color: var(--pass); }} .fail-txt {{ color: var(--fail); }} .accent-txt {{ color: var(--accent); }}
  .toolbar {{ display: flex; gap: 10px; margin-bottom: 14px; align-items: center; }}
  .filter-btn {{ background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 7px 14px; border-radius: 6px; cursor: pointer; font-weight: 600; }}
  .filter-btn.active {{ background: var(--accent); color: #0f172a; border-color: var(--accent); }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card); border-radius: 12px; overflow: hidden; border: 1px solid var(--border); margin-bottom: 32px; }}
  th, td {{ padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--border); font-size: 0.9rem; vertical-align: top; }}
  th {{ background: #0b1120; color: var(--muted); font-weight: 600; text-transform: uppercase; font-size: 0.78rem; }}
  tr:hover {{ background: rgba(56, 189, 248, 0.05); }}
  .badge {{ padding: 4px 10px; border-radius: 999px; font-weight: 700; font-size: 0.75rem; display: inline-block; }}
  .badge-pass {{ background: rgba(16, 185, 129, 0.16); color: var(--pass); border: 1px solid rgba(16, 185, 129, 0.4); }}
  .badge-fail {{ background: rgba(239, 68, 68, 0.16); color: var(--fail); border: 1px solid rgba(239, 68, 68, 0.4); }}
  .mod-pill {{ background: rgba(148, 163, 184, 0.14); padding: 3px 8px; border-radius: 6px; font-size: 0.8rem; color: #cbd5e1; white-space: nowrap; }}
  .defect-tag {{ background: rgba(239, 68, 68, 0.2); color: #fca5a5; padding: 2px 7px; border-radius: 4px; font-weight: 700; font-size: 0.78rem; }}
  .shot-link {{ color: var(--accent); text-decoration: none; font-weight: 600; white-space: nowrap; }}
  .defect-card {{ background: var(--card); border: 1px solid rgba(239, 68, 68, 0.45); border-radius: 12px; padding: 18px; margin-bottom: 16px; }}
  .defect-header {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 8px; }}
  .severity-badge {{ margin-left: auto; background: rgba(245, 158, 11, 0.15); color: #fcd34d; padding: 3px 10px; border-radius: 6px; font-size: 0.8rem; font-weight: 600; }}
  .trace-box {{ background: #0b1120; color: #fca5a5; padding: 12px; border-radius: 8px; overflow-x: auto; font-size: 0.8rem; border: 1px solid var(--border); }}
  .no-defects {{ background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.4); padding: 16px; border-radius: 10px; color: var(--pass); font-weight: 600; }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h1>TestPilot SaaS — Selenium E2E Executive QA Report</h1>
      <div class="meta">
        Frontend: <a href="{data['frontend_url']}" target="_blank">{data['frontend_url']}</a> |
        Backend: <a href="{data['backend_url']}/health" target="_blank">{data['backend_url']}</a> |
        Executed (UTC): {data['executed_at_utc']}
      </div>
    </div>
    <a class="gh-btn" href="https://github.com/new" target="_blank">GitHub Repository &amp; CI/CD Suite</a>
  </header>

  <section class="kpi-grid">
    <div class="kpi"><div class="label">Total Test Cases</div><div class="value">{metrics['total']}</div></div>
    <div class="kpi"><div class="label">Passed</div><div class="value pass-txt">{metrics['passed']}</div></div>
    <div class="kpi"><div class="label">Failed / Defects</div><div class="value fail-txt">{metrics['failed']}</div></div>
    <div class="kpi"><div class="label">Pass Rate</div><div class="value accent-txt">{metrics['pass_rate_pct']}%</div></div>
    <div class="kpi"><div class="label">Execution Time</div><div class="value">{data['total_duration_sec']}s</div></div>
  </section>

  <div class="toolbar">
    <span>Filter Test Matrix:</span>
    <button class="filter-btn active" onclick="filterRows('ALL', this)">All ({metrics['total']})</button>
    <button class="filter-btn" onclick="filterRows('PASS', this)">Passed ({metrics['passed']})</button>
    <button class="filter-btn" onclick="filterRows('FAIL', this)">Failed ({metrics['failed']})</button>
  </div>

  <table id="tcTable">
    <thead>
      <tr>
        <th>Test Case ID</th>
        <th>Module</th>
        <th>Test Scenario</th>
        <th>Status</th>
        <th>Duration</th>
        <th>Defect ID &amp; Summary</th>
        <th>Evidence</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows_html)}
    </tbody>
  </table>

  <h2>Defect Log &amp; Root Cause Trace</h2>
  {defect_section}
</div>

<script>
function filterRows(status, btn) {{
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('#tcTable tbody tr').forEach(tr => {{
    tr.style.display = (status === 'ALL' || tr.dataset.status === status) ? '' : 'none';
  }});
}}
</script>
</body>
</html>"""

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(page_html)
    print(f"Executive HTML report generated: {os.path.abspath(OUTPUT_HTML)}")


if __name__ == "__main__":
    build_executive_html()
