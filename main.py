from fastapi import FastAPI
from datetime import datetime
from pydantic import BaseModel
import gspread
from google.oauth2.service_account import Credentials

app = FastAPI()

# 🔴 PUT YOUR REAL SHEET ID HERE
SPREADSHEET_ID = "https://docs.google.com/spreadsheets/d/1bpHiBzSmx56LD_a-fkNinBvY4frY6q2JeSsdSDLPEkU/edit?gid=0#gid=0"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

class Reminder(BaseModel):
    task: str
    due_date: str
    email: str

def get_sheet():
    creds = Credentials.from_service_account_file(
        "credentials.json",
        scopes=SCOPES
    )
    client = gspread.authorize(creds)
    return client.open_by_key(SPREADSHEET_ID).sheet1

@app.post("/add-reminder")
def add_reminder(data: Reminder):
    sheet = get_sheet()
    sheet.append_row([
        data.task,
        data.due_date,
        data.email,
        3,
        "Pending",
        datetime.now().isoformat()
    ])
    return {"message": "Reminder added"}
