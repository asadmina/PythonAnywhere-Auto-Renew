import os
import ssl
import smtplib
from pathlib import Path
from email.message import EmailMessage

report = Path("renewal_report.txt")
body = report.read_text(encoding="utf-8") if report.exists() else "No renewal report was produced. Check workflow logs."
status = os.environ.get("RENEWAL_OUTCOME", "unknown")
if status != "success":
    subject = "FAILED or incomplete"
elif "UNCHANGED" in body or "EXTENDED" not in body:
    subject = "Completed - expiry extension not fully verified"
else:
    subject = "Expiry extended"
msg = EmailMessage()
msg["Subject"] = f"PythonAnywhere renewal: {subject}"
msg["From"] = os.environ["EMAIL_USERNAME"]
msg["To"] = os.environ["EMAIL_TO"]
url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
msg.set_content(f"Renewal step: {status}\n\n{body}\nWorkflow: {url}")
for screenshot in sorted(Path("renewal_screenshots").glob("*.png")):
    msg.add_attachment(screenshot.read_bytes(), maintype="image", subtype="png", filename=screenshot.name)
with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=30) as smtp:
    smtp.login(os.environ["EMAIL_USERNAME"], os.environ["EMAIL_PASSWORD"])
    smtp.send_message(msg)
print("Email accepted by SMTP server")
