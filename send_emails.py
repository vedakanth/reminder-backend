from datetime import datetime, date
import gspread
import warnings
warnings.filterwarnings("ignore", category=Warning)
import smtplib
from email.mime.text import MIMEText
from google.oauth2.service_account import Credentials
def parse_due_date(value):
    """
    Handles:
    - 2025-12-31
    - 31 Dec 2025 at 6:00 AM
    - 31 Dec 2025
    """
    if isinstance(value, str):
        try:
            # Try ISO format first
            return datetime.strptime(value[:10], "%Y-%m-%d").date()
        except:
            try:
                # Try Google Sheets readable format
                return datetime.strptime(value.split(" at ")[0], "%d %b %Y").date()
            except:
                raise ValueError(f"Unsupported date format: {value}")

    raise ValueError("Invalid date value")


# ---- CONFIG ----
SPREADSHEET_ID = "1bpHiBzSmx56LD_a-fkNinBvY4frY6q2JeSsdSDLPEkU"
EMAIL_ADDRESS = "vedakanth007@gmail.com"
EMAIL_PASSWORD = "xszgrlqplcifhbqr"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# ---- CONNECT TO SHEET ----
creds = Credentials.from_service_account_file(
    "credentials.json", scopes=SCOPES
)
client = gspread.authorize(creds)
sheet = client.open_by_key(SPREADSHEET_ID).sheet1

rows = sheet.get_all_records()
today = date.today()

# ---- EMAIL SETUP ----
def send_email(to_email, subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)

# ---- PROCESS REMINDERS ----
for index, row in enumerate(rows, start=2):
    if row["Status"] != "Pending":
        continue

    # due_date = datetime.strptime(row["Due Date"], "%Y-%m-%d").date()
    due_date = parse_due_date(row["Due Date"])
    days_before = int(row["Days Before"])
    days_left = (due_date - today).days

    if days_left <= days_before:
        send_email(
            row["Email"],
            f"Reminder: {row['Task']}",
            f"Your task '{row['Task']}' is due on {row['Due Date']}."
        )

        sheet.update_cell(index, 5, "Sent")
        print(f"Email sent for: {row['Task']}")
