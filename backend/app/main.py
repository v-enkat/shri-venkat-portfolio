import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

app = FastAPI(
    title="Shri Venkat Portfolio API",
    description="Backend API for my personal portfolio website",
    version="1.0.0"
)

# Allow requests from the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ContactMessage(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    subject: str = Field(min_length=3, max_length=150)
    message: str = Field(min_length=10, max_length=3000)


@app.get("/")
def home():
    return {
        "message": "Shri Venkat Portfolio API is running successfully!"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/contact")
def send_contact_message(contact: ContactMessage):

    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_APP_PASSWORD")
    receiver_email = os.getenv("RECEIVER_EMAIL")

    if not sender_email or not sender_password or not receiver_email:
        raise HTTPException(
            status_code=500,
            detail="Email service is not configured."
        )

    email_message = EmailMessage()
    email_message["Subject"] = f"Portfolio Contact: {contact.subject}"
    email_message["From"] = sender_email
    email_message["To"] = receiver_email
    email_message["Reply-To"] = contact.email

    email_message.set_content(
        f"""
New message from your portfolio website.

Name: {contact.name}
Email: {contact.email}
Subject: {contact.subject}

Message:
{contact.message}
"""
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(email_message)

        return {
            "success": True,
            "message": "Your message has been sent successfully!"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to send your message. Please try again."
        )