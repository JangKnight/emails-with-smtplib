#!.venv/bin/python
import os

import smtplib

import dotenv

import requests

dotenv.load_dotenv()


def main():
    email_sent = False
    sender_email = os.getenv("SENDER_EMAIL", "sender@test.com")
    receiver_email = os.getenv("RECEIVER_EMAIL", "receiver@test.com")
    subject = os.getenv("EMAIL_SUBJECT", "Test Email")
    message = os.getenv("EMAIL_MESSAGE", "This is a test email.")
    content = f"Subject: {subject}\n\n{message}"
    if "@test.com" in sender_email or "@test.com" in receiver_email:
        print("test email detected, skipping...")
        return
    print("initializing...\n")
    email_sent = purely_send_email(sender_email, receiver_email, content)

    #email_sent = False  # THIS IS A TESTING LINE TO FORCE GMAIL SMTP SEND, REMOVE THIS LINE WHEN DONE TESTING

    if not email_sent:
        print(
            "PurelyMail email process failed... Trying to send email using Gmail SMTP server...\n"
        )
        sender_email = os.getenv("GMAIL")
        print("reinitializing...\n")
        email_sent = gmail_send_email(sender_email, receiver_email, content)

    # if not email_sent:
    #     print("Gmail email process failed... Trying purely api...")
    #     print("reinitializing...\n")
    #     sender_email = os.getenv("SENDER_EMAIL", "sender@test.com")
    #     if "@test.com" in sender_email or "@test.com" in receiver_email:
    #         print("test email detected, skipping...")
    #         return
    #     email_sent = purely_api_send_email(sender_email, receiver_email, subject, message)

    if not email_sent:
        print("Gmail emailing process failed... Email could not be sent.")


def purely_api_send_email(send_from, send_to, subject, message):
    '''
    Purpose: Send an email using the PurelyMail API.
    Reality: This API functionality doesn't even exist lol. :/
    '''

    api_key = str(os.getenv("PURELY_API_KEY"))
    if not api_key:
        print("PURELY_API_KEY environment variable not set, skipping...")
        return

    # url = "https://api.purelymail.com/v1/send"
    url = "https://purelymail.com"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    data = {
        "sender": send_from,
        "recipient": send_to,
        "subject": subject,
        "textBody": message,
    }

    try:
        print("making request...")
        response = requests.post(url, headers=headers, json=data)
        print("evaluating response...")
        response.raise_for_status()
        print(f"sending email from {send_from} to {send_to} using PurelyMail API...")
        print("Email sent successfully via PurelyMail API!")
        return True
    except Exception as e:
        print(f"Error sending email via PurelyMail API: {e}")
        return False


def purely_send_email(send_from, send_to, content):
    sent = False

    server_app_password = str(os.getenv("EMAIL_PASSWORD"))
    if not server_app_password:
        print("EMAIL_PASSWORD environment variable not set, skipping...")
        return

    try:
        print("Connecting to smtp.purelymail.com on port 465...")
        with smtplib.SMTP_SSL("smtp.purelymail.com", 465) as server:
            print("Logging in...")
            server.login(send_from, server_app_password)
            print(f"sending email from {send_from} to {send_to}...")
            server.sendmail(send_from, send_to, content)
            print("Email sent successfully!")
            sent = True
    except Exception as e:
        print(f"Error sending email: {e}")

    if not sent:
        print("\nFailed to send email using SMTP_SSL, trying SMTP with STARTTLS...\n")
        try:
            print("Connecting to smtp.purelymail.com on port 587...")
            with smtplib.SMTP("smtp.purelymail.com", 587) as server:
                print("Starting TLS...")
                server.starttls()
                print("Logging in...")
                server.login(send_from, server_app_password)
                print(f"sending email from {send_from} to {send_to}...")
                server.sendmail(send_from, send_to, content)
                print("Email sent successfully!")
                sent = True
        except Exception as e:
            print(f"Error sending email: {e}")
    print()
    return sent


def gmail_send_email(send_from, send_to, content):
    sent = False
    server_app_password = str(os.getenv("GMAIL_PASSWORD"))
    if not server_app_password:
        print("GMAIL_PASSWORD environment variable not set, skipping...")
        return

    try:
        print("Connecting to smtp.gmail.com on port 587...")
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            print("Starting TLS...")
            server.starttls()
            print("Logging in...")
            server.login(send_from, server_app_password)
            print(f"sending email from {send_from} to {send_to}...")
            server.sendmail(send_from, send_to, content)
            print("Email sent successfully!")
            sent = True
    except Exception as e:
        print(f"Error sending email: {e}")

    if not sent:
        print("\nFailed to send email using SMTP with STARTTLS, trying SMTP_SSL...\n")
        try:
            print("Connecting to smtp.gmail.com on port 465...")
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                print("Logging in...")
                server.login(send_from, server_app_password)
                print(f"sending email from {send_from} to {send_to}...")
                server.sendmail(send_from, send_to, content)
                print("Email sent successfully!")
                sent = True
        except Exception as e:
            print(f"Error sending email: {e}")

    print()
    return sent


if __name__ == "__main__":
    main()
