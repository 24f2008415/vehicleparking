
from celery_worker import celery_app
from models import Reservation, User
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
import smtplib

SERVER_SMTP_HOST = 'localhost'
SERVER_SMTP_PORT = 1025
SENDER_ADDRESS = 'sk@gmail.com'
SENDER_PASSWORD = ''


def send_email(to_address, subject, body, content='text', attachment_path=None):

    msg = MIMEMultipart()

    msg['To'] = to_address
    msg['From'] = SENDER_ADDRESS
    msg['Subject'] = subject

    if content == 'html':
        msg.attach(MIMEText(body, 'html'))
    else:
        msg.attach(MIMEText(body, 'plain'))

    # Attach file if provided
    if attachment_path:
        with open(attachment_path, 'rb') as a:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(a.read())

            encoders.encode_base64(part)

            filename = Path(attachment_path).name
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{filename}"'
            )

            msg.attach(part)

    # Send email
    s = smtplib.SMTP(SERVER_SMTP_HOST, SERVER_SMTP_PORT)
    s.login(SENDER_ADDRESS, SENDER_PASSWORD)
    s.send_message(msg)
    s.quit()
    return True




@celery_app.task
def send_daily_reminder():

    active_reservations = Reservation.query.filter(
        Reservation.status == 'active'
    ).all()

    for reservation in active_reservations:

        user = User.query.get(reservation.user_id)

        if user:
            subject = "Daily Reminder: Your Parking Reservation"

            body = f"""
            Hello {user.name},

            This is a reminder that you have an active
            parking reservation.

            Please remember to check your reservation details.

            Thank you!
            """

            send_email(
                to_address=user.email,
                subject=subject,
                body=body
            )

    return "Daily reminders sent successfully"
