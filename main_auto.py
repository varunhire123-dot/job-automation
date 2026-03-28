import smtplib
import csv
import time
import imaplib
import email
from datetime import datetime, timedelta
from email.mime.text import MIMEText

# ===== CONFIG =====
EMAIL = "varunhire30@gmail.com"
PASSWORD = "wczk ilry ovdi rfxk"
DAILY_LIMIT = 20
DELAY = 40


# ===== SEND EMAIL =====
def send_email(to_email, company, role, type="new"):
    if type == "new":
        subject = f"Application for {role} role"
        body = f"""
Dear Hiring Team at {company},

I am interested in opportunities for {role} roles.

I have experience in operations and supply chain and would love to contribute.

Looking forward to your response.

Regards,
Varun
"""
    else:
        subject = "Following up on my application"
        body = f"""
Dear Team,

Just following up on my previous email regarding {role} role at {company}.

Looking forward to your response.

Regards,
Varun
"""

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL
    msg['To'] = to_email

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(EMAIL, PASSWORD)
        server.send_message(msg)


# ===== SEND NEW EMAILS =====
def send_new_emails(rows):
    sent_today = 0

    for row in rows:
        if row['status'] == "not_sent" and sent_today < DAILY_LIMIT:
            try:
                send_email(row['email'], row['name'], row['role'])
                print(f"Sent to {row['name']}")

                row['status'] = "sent"
                row['last_sent'] = datetime.now().isoformat()
                sent_today += 1

                time.sleep(DELAY)

            except Exception as e:
                print("Error:", e)

    return rows


# ===== FOLLOW-UP =====
def send_followups(rows):
    for row in rows:
        if row['status'] == "sent" and row['followups'] < 2 and row['last_sent']:
            last = datetime.fromisoformat(row['last_sent'])

            if (datetime.now() - last) >= timedelta(days=5):
                try:
                    send_email(row['email'], row['name'], row['role'], type="followup")
                    print(f"Follow-up sent to {row['name']}")

                    row['followups'] = str(int(row['followups']) + 1)
                    row['last_sent'] = datetime.now().isoformat()

                    time.sleep(DELAY)

                except Exception as e:
                    print("Follow-up error:", e)

    return rows


# ===== TRACK REPLIES =====
def track_replies():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL, PASSWORD)
    mail.select("inbox")

    status, messages = mail.search(None, "UNSEEN")

    senders = []

    for num in messages[0].split():
        _, data = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(data[0][1])
        senders.append(msg['from'])

    return senders


# ===== UPDATE REPLIES =====
def update_replies(rows, senders):
    for row in rows:
        for sender in senders:
            if row['email'].split('@')[-1] in sender:
                row['status'] = "replied"
    return rows


# ===== MAIN LOOP =====
def run_bot():
    while True:
        print("\n--- Running Job Bot ---\n")

        # Load CSV
        with open("companies.csv", "r") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        # Step 1: Send new emails
        rows = send_new_emails(rows)

        # Step 2: Track replies
        senders = track_replies()
        rows = update_replies(rows, senders)

        # Step 3: Follow-ups
        rows = send_followups(rows)

        # Save back
        with open("companies.csv", "w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=["name","email","role","status","last_sent","followups"])
            writer.writeheader()
            writer.writerows(rows)

        print("\nSleeping for 24 hours...\n")
        time.sleep(86400)   # runs daily


# ===== START =====
run_bot()
