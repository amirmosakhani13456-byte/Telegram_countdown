
import os
import time
import json
import calendar
import urllib.request
import urllib.error
from datetime import datetime
from zoneinfo import ZoneInfo

TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

TZ = ZoneInfo("Asia/Tehran")
TARGET = datetime(2027, 3, 20, 23, 53, tzinfo=TZ)

BASE = f"https://api.telegram.org/bot{TOKEN}/"

def add_months(date, months):
    index = date.month - 1 + months
    year = date.year + index // 12
    month = index % 12 + 1
    day = min(date.day, calendar.monthrange(year, month)[1])
    return date.replace(year=year, month=month, day=day)

def countdown_text():
    now = datetime.now(TZ)

    if now >= TARGET:
        return "🎉 زمان موردنظر فرا رسیده است!"

    months = (TARGET.year - now.year) * 12 + TARGET.month - now.month
    candidate = add_months(now, months)

    if candidate > TARGET:
        months -= 1
        candidate = add_months(now, months)

    remaining = TARGET - candidate
    days = remaining.days
    hours, remainder = divmod(remaining.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    return (
        "⏳ شمارش معکوس\n\n"
        f"📅 {months} ماه و {days} روز\n"
        f"🕒 {hours:02d} ساعت : "
        f"{minutes:02d} دقیقه : "
        f"{seconds:02d} ثانیه\n\n"
        "تا زمان مقرر..."
    )

def telegram(method, data):
    request = urllib.request.Request(
        BASE + method,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode())

result = telegram("sendMessage", {
    "chat_id": CHAT_ID,
    "text": countdown_text()
})

message_id = result["result"]["message_id"]

while True:
    try:
        telegram("editMessageText", {
            "chat_id": CHAT_ID,
            "message_id": message_id,
            "text": countdown_text()
        })
        time.sleep(5)

    except urllib.error.HTTPError as error:
        if error.code == 429:
            details = json.loads(error.read().decode())
            wait = details.get("parameters", {}).get("retry_after", 10)
            time.sleep(wait + 1)
        else:
            time.sleep(10)

    except Exception:
        time.sleep(10)
