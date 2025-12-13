from fastapi import FastAPI
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials
import os
# print("Using credentials file at:", os.path.abspath("credentials.json"))

app = FastAPI()

# SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(
    "credentials.json", scopes=SCOPES
)
client = gspread.authorize(creds)
sheet = client.open("Reminders").sheet1
# sheet = client.open_by_key("Reminders").sheet1
@app.post("/add-reminder")
def add_reminder(data: dict):
    sheet.append_row([
        data["task"],
        data["due_date"],
        data["email"],
        3,
        "Pending",
        datetime.now().isoformat()
    ])
    return {"message": "Reminder added"}
