from datetime import datetime, date
import gspread
import smtplib
from email.mime.text import MIMEText
from google.oauth2.service_account import Credentials
import os

EMAIL_ADDRESS = os.environ.get("vedakanth007@gmail.com")
EMAIL_PASSWORD = os.environ.get("xszgrlqplcifhbqr")

SPREADSHEET_ID = "1bpHiBzSmx56LD_a-fkNinBvY4frY6q2JeSsdSDLPEkU"
# EMAIL_ADDRESS = "vedakanth007@gmail.com"
# EMAIL_PASSWORD = "xszgrlqplcifhbqr"


REMINDER_DAYS = [10, 1, 0]


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

def parse_due_date(value):
    if isinstance(value, str):
        try:
            return datetime.strptime(value[:10], "%Y-%m-%d").date()
        except:
            return datetime.strptime(value.split(" at ")[0], "%d %b %Y").date()
    raise ValueError("Invalid date")

def send_email(to_email, subject, html_body):
    msg = MIMEText(html_body, "html")
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)

creds = Credentials.from_service_account_file(
    "credentials.json", scopes=SCOPES
)
client = gspread.authorize(creds)
sheet = client.open_by_key(SPREADSHEET_ID).sheet1

rows = sheet.get_all_records()
today = date.today()

for index, row in enumerate(rows, start=2):
    if row["Status"] != "Pending":
        continue

    due_date = parse_due_date(row["Due Date"])
    days_left = (due_date - today).days

    sent = row.get("Sent Reminders", "")
    sent_days = [int(x) for x in sent.split(",") if x.isdigit()]

    for r in REMINDER_DAYS:
        if days_left == r and r not in sent_days:
            html = f"""
            <html>
              <body style="font-family:Arial">
                <h2>⏰ Reminder</h2>
                <p><b>{row['Task']}</b></p>
                <p>Due date: <b>{row['Due Date']}</b></p>
                <p>Days remaining: <b>{days_left}</b></p>
              </body>
            </html>
            """

            send_email(
                row["Email"],
                f"Reminder: {row['Task']}",
                html
            )

            sent_days.append(r)
            sheet.update_cell(index, 6, ",".join(map(str, sent_days)))

    if days_left < 0:
        sheet.update_cell(index, 5, "Completed")
