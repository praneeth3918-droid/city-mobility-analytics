"""
weekly_report.py
CAPSTONE CHALLENGE: Automated weekly mobility report.

Generates a Markdown + plain-text summary of the previous week's mobility data
and emails it to configured recipients. Designed to run unattended every
Monday morning via a scheduler (cron / GitHub Actions / Windows Task
Scheduler / `schedule` library loop) — no manual trigger required.

Two ways this is wired up:
  1. `schedule`-based loop (run.py) for a local/server always-on process.
  2. .github/workflows/weekly_report.yml — a GitHub Actions cron job
     (`0 4 * * MON` UTC ≈ 9:30 AM IST) that runs this script on Monday
     without needing any machine to stay on. This is the recommended
     path for a portfolio deployment since it needs no server uptime.

Email credentials are read from environment variables — never hardcoded.
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from analysis import load_data, build_weekly_summary, blackspot_risk_scores, top_congested_zones


def generate_report_text():
    traffic, ridership, accidents = load_data()
    summary = build_weekly_summary(traffic, ridership, accidents)
    risk = blackspot_risk_scores(accidents).head(3)
    congested = top_congested_zones(traffic, n=3)

    lines = [
        f"CITY SMART MOBILITY — WEEKLY SUMMARY",
        f"Period: {summary['period_start']} to {summary['period_end']}",
        f"Generated: {datetime.now().isoformat(timespec='minutes')}",
        "",
        f"- Average congestion index: {summary['avg_congestion_index']}",
        f"- Most congested zone: {summary['most_congested_zone']}",
        f"- Total ridership: {summary['total_ridership']:,}",
        f"- Busiest route: {summary['busiest_route']}",
        f"- Accidents this period: {summary['accidents_this_period']} "
        f"({summary['fatal_accidents_this_period']} fatal)",
        f"- Highest-risk zone: {summary['top_risk_zone']}",
        "",
        "Top 3 congested zones (period avg):",
    ]
    for zone, val in congested.items():
        lines.append(f"  - {zone}: {val}")
    lines.append("")
    lines.append("Top 3 accident risk zones:")
    for _, row in risk.iterrows():
        lines.append(f"  - {row['zone']}: risk {row['risk_index_0_100']}/100 "
                      f"({row['risk_tier']}), {row['fatal_count']} fatal")
    return "\n".join(lines)


def send_email(report_text, recipients):
    sender = os.environ.get("REPORT_EMAIL_SENDER")
    password = os.environ.get("REPORT_EMAIL_PASSWORD")  # use an app password, not your real password
    if not sender or not password:
        raise RuntimeError(
            "Set REPORT_EMAIL_SENDER and REPORT_EMAIL_PASSWORD environment variables "
            "(use a Gmail App Password, not your login password)."
        )

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = f"City Mobility Weekly Report — {datetime.now().strftime('%d %b %Y')}"
    msg.attach(MIMEText(report_text, "plain"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, recipients, msg.as_string())


def run(recipients=None, dry_run=True):
    report = generate_report_text()
    with open("latest_weekly_report.txt", "w") as f:
        f.write(report)
    print(report)
    if not dry_run and recipients:
        send_email(report, recipients)
        print(f"\nEmailed to: {recipients}")
    elif not dry_run:
        print("\nNo recipients configured — skipped email send.")
    else:
        print("\n[dry_run=True] Report generated and saved, email NOT sent. "
              "Set dry_run=False with recipients to actually send.")


if __name__ == "__main__":
    # For the live demo: dry_run=True so it doesn't require real SMTP creds.
    run(recipients=["planner@example-city.gov.in"], dry_run=True)
