import asyncio
import os
import smtplib
from email.message import EmailMessage


def _env_bool(value: str | None, default: bool = False) -> bool:
  if value is None:
    return default
  return value.strip().lower() in {"1", "true", "yes", "on"}


def _send_email_sync(to_email: str, subject: str, body: str) -> None:
  smtp_host = os.getenv("SMTP_HOST")
  smtp_port = int(os.getenv("SMTP_PORT", "587"))
  smtp_username = os.getenv("SMTP_USERNAME")
  smtp_password = os.getenv("SMTP_PASSWORD")
  smtp_from_email = os.getenv("SMTP_FROM_EMAIL") or smtp_username
  use_tls = _env_bool(os.getenv("SMTP_USE_TLS"), default=True)
  use_ssl = _env_bool(os.getenv("SMTP_USE_SSL"), default=False)

  if not smtp_host or not smtp_from_email:
    raise RuntimeError("SMTP configuration is missing. Set SMTP_HOST and SMTP_FROM_EMAIL.")

  message = EmailMessage()
  message["Subject"] = subject
  message["From"] = smtp_from_email
  message["To"] = to_email
  message.set_content(body)

  if use_ssl:
    with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
      if smtp_username and smtp_password:
        server.login(smtp_username, smtp_password)
      server.send_message(message)
    return

  with smtplib.SMTP(smtp_host, smtp_port) as server:
    if use_tls:
      server.starttls()
    if smtp_username and smtp_password:
      server.login(smtp_username, smtp_password)
    server.send_message(message)


async def send_invitation_email(
  to_email: str,
  organization_name: str,
  role: str,
  invitation_token: str,
  inviter_name: str,
) -> None:
  base_url = os.getenv("APP_BASE_URL", "http://localhost:8000")
  invitation_link = f"{base_url}/api/v1/invitations/invitation-action"
  subject = f"Invitation to join {organization_name}"
  body = (
    f"Hello,\n\n"
    f"You have been invited by {inviter_name} to join the organization '{organization_name}' "
    f"as '{role}'.\n\n"
    f"Invitation token:\n{invitation_token}\n\n"
    f"Use this token with:\nPOST {invitation_link}\n"
    f"Body: {{\"invitation_token\": \"{invitation_token}\", \"action\": \"accept\"}}\n\n"
    f"If you were not expecting this invitation, you can ignore this email."
  )
  await asyncio.to_thread(_send_email_sync, to_email, subject, body)


async def send_new_user_credentials_email(
  to_email: str,
  name: str,
  temporary_password: str,
  organization_name: str,
) -> None:
  subject = f"Your account for {organization_name} is ready"
  body = (
    f"Hello {name},\n\n"
    f"Your account has been created after accepting an invitation to '{organization_name}'.\n\n"
    f"Login details:\n"
    f"Name: {name}\n"
    f"Email: {to_email}\n"
    f"Password: {temporary_password}\n\n"
    f"Please login and change your password immediately."
  )
  await asyncio.to_thread(_send_email_sync, to_email, subject, body)
