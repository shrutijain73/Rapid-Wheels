INBOX_FILE = "inbox_practice.json"
import json
import time
from actions import reset_all
from agent import run_job

WAIT = 10     # seconds of rest between messages
INBOX = json.load(open(INBOX_FILE, encoding="utf-8"))

reset_all()     # every run starts from the same register and an empty waiting list
rows = []
for item in INBOX:
    try:
        row = run_job(item["text"], item["from"])
    except Exception as e:
        row = {"status": "needs_person", "actions": [],
               "summary": "The agent stopped: " + str(e)[:60]}
    row["id"] = item["id"]
    row["from"] = item["from"]
    rows.append(row)
    print(row["id"], "|", row["from"], "|", row["status"], "|", row["summary"])
    time.sleep(WAIT)

with open("report.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, indent=2)

# ---------- Level 2: add the report here ----------
count = {}
for row in rows:
    count[row["status"]] = count.get(row["status"], 0) + 1
print("Messages handled:", len(rows), count)
print("A person should look at:")
for row in rows:
    if row["status"] == "needs_person":
        print("  ", row["id"], "from", row["from"], "|", row["summary"])
