import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings


async def send_reset_password_email(email: str, reset_link: str, firstname: str):
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Réinitialiser votre mot de passe - Mini Marketplace"
        msg["From"] = settings.SMTP_USER
        msg["To"] = email

        text = f"Bonjour {firstname},\n\nCliquez sur ce lien pour réinitialiser votre mot de passe:\n{reset_link}\n\nCe lien expire dans 24 heures.\n\nCordialement,\nMini Marketplace"
        
        html = f"""
        <html>
          <body>
            <p>Bonjour {firstname},</p>
            <p>Cliquez sur le lien ci-dessous pour réinitialiser votre mot de passe:</p>
            <p><a href="{reset_link}">Réinitialiser mon mot de passe</a></p>
            <p>Ce lien expire dans 24 heures.</p>
            <p>Cordialement,<br>Mini Marketplace</p>
          </body>
        </html>
        """

        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")
        msg.attach(part1)
        msg.attach(part2)

        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_USER, email, msg.as_string())

        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi d'email à {email}: {str(e)}")
        return False
