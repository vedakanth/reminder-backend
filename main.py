from fastapi import FastAPI, HTTPException
from datetime import datetime
from pydantic import BaseModel
from typing import Any
import gspread
from google.oauth2.service_account import Credentials

app = FastAPI()

SPREADSHEET_ID = "1bpHiBzSmx56LD_a-fkNinBvY4frY6q2JeSsdSDLPEkU"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

class Reminder(BaseModel):
    task: str
    due_date: Any   # 👈 accept anything Siri sends
    email: str

def get_sheet():
    creds = Credentials.from_service_account_file(
        "credentials.json",
        scopes=SCOPES
    )
    client = gspread.authorize(creds)
    return client.open_by_key(SPREADSHEET_ID).sheet1

def normalize_date(value) -> str:
    """
    Handles:
    - Date object
    - ISO strings
    - Plain strings
    """
    if isinstance(value, str):
        return value.split("T")[0]

    if isinstance(value, dict) and "$date" in value:
        return value["$date"]

    return str(value)

@app.post("/add-reminder")
def add_reminder(data: Reminder):
    try:
        sheet = get_sheet()
        due_date = normalize_date(data.due_date)

        sheet.append_row([
            data.task,
            due_date,
            data.email,
            3,
            "Pending",
            datetime.now().isoformat()
        ])

        return {"message": "Reminder added"}

    except Exception as e:
        print("ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))
