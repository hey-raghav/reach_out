import os
import pandas as pd
import smtplib
import time
import random
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
EMAIL = os.getenv('EMAIL')
APP_PASSWORD = os.getenv('APP_PASSWORD')
RESUME_PATH = 'Raghav_Resume.pdf'
EXCEL_FILE = 'company_sheet.xlsx'
MAX_EMAILS = 30

# Role-specific email templates
ROLE_TEMPLATES = {
    'cybersecurity analyst': {
        'subject': "Application for {job_position} – Raghav (CRTA | CNSP | CSEDP)",
        'body': """Dear Hiring Manager,

I am writing to express my interest in the {job_position} role at {company_name}. I am a third-year B.Tech CSE student at ABESIT, Ghaziabad, with a specialization in cybersecurity and hands-on experience in vulnerability assessment, threat analysis, and security tooling.

I hold three industry certifications — CRTA (CyberWarfare Labs), CNSP, and CSEDP (The SecOps Group) — and actively sharpen my skills on TryHackMe, HackTheBox, and PortSwigger Web Security Academy. I have also built WAPT-AI, an AI-powered web application penetration testing framework capable of detecting 23+ vulnerability classes with automated report generation, which reflects both my technical depth and initiative in the security domain.

I am confident I can contribute meaningfully to {company_name}'s security operations and would welcome the opportunity to discuss further. Please find my resume attached.

Thank you for your time and consideration.

Best regards,
Raghav
wrk.raghav@gmail.com
linkedin.com/in/heyraghav
heyraghav.in"""
    },
    'junior pentester': {
        'subject': "Application for {job_position} – Raghav (CRTA | CNSP | CSEDP)",
        'body': """Dear Hiring Manager,

I am writing to apply for the {job_position} position at {company_name}. I am a third-year B.Tech CSE student at ABESIT, Ghaziabad, with focused experience in web application penetration testing, VAPT methodology, and security tool development.

I hold the CRTA (CyberWarfare Labs), CNSP, and CSEDP (The SecOps Group) certifications and regularly practice on TryHackMe, HackTheBox, and PortSwigger Web Security Academy across vulnerability classes including SQLi, XSS, IDOR, SSRF, JWT attacks, OAuth flaws, and more. I have built WAPT-AI from scratch — an AI-powered WAPT framework with 1,200+ dynamic payloads, multi-threaded scanning, Burp Suite integration, and HTML/JSON reporting.

I am actively targeting a junior pentester role and believe {company_name} would be an excellent place to grow. Please find my resume attached for your review.

Thank you for your time.

Best regards,
Raghav
wrk.raghav@gmail.com
linkedin.com/in/heyraghav
heyraghav.in"""
    }
}

FALLBACK_TEMPLATE = {
    'subject': "Application for {job_position} – Raghav (CRTA | CNSP | CSEDP)",
    'body': """Dear Hiring Manager,

I am writing to apply for the {job_position} role at {company_name}. I am a third-year B.Tech CSE student at ABESIT, Ghaziabad, specializing in cybersecurity with experience in web application penetration testing and vulnerability assessment.

I hold three certifications — CRTA, CNSP, and CSEDP — and actively practice on TryHackMe, HackTheBox, and PortSwigger Web Security Academy. I have built WAPT-AI, an AI-powered web application penetration testing framework, as my key project. Please find my resume attached.

Thank you for your time and consideration.

Best regards,
Raghav
wrk.raghav@gmail.com
linkedin.com/in/heyraghav
heyraghav.in"""
}


def get_template(job_position):
    """Match job position string to the closest role template"""
    position_lower = job_position.lower()
    for role_key, template in ROLE_TEMPLATES.items():
        if any(word in position_lower for word in role_key.split()):
            return template
    return FALLBACK_TEMPLATE


def send_email(recipient_email, job_position, company_name):
    """Send a role-matched email with resume attachment"""
    try:
        template = get_template(job_position)

        msg = MIMEMultipart()
        msg['From'] = EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = template['subject'].format(job_position=job_position)

        body = template['body'].format(
            job_position=job_position,
            company_name=company_name
        )
        msg.attach(MIMEText(body, 'plain'))

        if os.path.exists(RESUME_PATH):
            with open(RESUME_PATH, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename={os.path.basename(RESUME_PATH)}'
                )
                msg.attach(part)
        else:
            print(f"Warning: Resume file '{RESUME_PATH}' not found!")
            return False

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL, APP_PASSWORD)
        server.sendmail(EMAIL, recipient_email, msg.as_string())
        server.quit()

        print(f"✓ Sent to {recipient_email} — {job_position} at {company_name}")
        return True

    except Exception as e:
        print(f"✗ Failed [{recipient_email}]: {str(e)}")
        return False


def main():
    if not os.path.exists(EXCEL_FILE):
        print(f"Error: '{EXCEL_FILE}' not found.")
        print("Create an Excel file with columns: RecipientEmail, JobPosition, CompanyName, Status")
        return

    try:
        df = pd.read_excel(EXCEL_FILE)
    except Exception as e:
        print(f"Error reading Excel file: {str(e)}")
        return

    required_columns = ['RecipientEmail', 'JobPosition', 'CompanyName', 'Status']
    if not all(col in df.columns for col in required_columns):
        print(f"Error: Excel file must have columns: {', '.join(required_columns)}")
        return

    if not EMAIL or not APP_PASSWORD:
        print("Error: Email credentials not found in .env file.")
        return

    print(f"\n reach-out — Job Application Sender")
    print(f" Total rows: {len(df)} | Limit: {MAX_EMAILS} emails\n")

    sent_count = 0

    for index, row in df.iterrows():
        if sent_count >= MAX_EMAILS:
            print(f"\n⚠ Rate limit reached ({MAX_EMAILS} emails). Run again to continue.")
            break

        status = row['Status']
        if pd.notna(status) and str(status).strip().lower() == 'sent':
            print(f"⊘ Skipping {row['RecipientEmail']} — already sent")
            continue

        success = send_email(
            str(row['RecipientEmail']).strip(),
            str(row['JobPosition']).strip(),
            str(row['CompanyName']).strip()
        )

        if success:
            df.at[index, 'Status'] = 'Sent'
            sent_count += 1
            if sent_count < MAX_EMAILS and index < len(df) - 1:
                delay = random.randint(90, 100)
                print(f"  ⏳ Waiting {delay}s before next email...")
                time.sleep(delay)
        else:
            df.at[index, 'Status'] = 'Failed'

    try:
        df.to_excel(EXCEL_FILE, index=False)
        print(f"\n{'='*45}")
        print(f" Done! Emails sent this run: {sent_count}")
        print(f" Status saved to '{EXCEL_FILE}'")
        print(f"{'='*45}")
    except Exception as e:
        print(f"Warning: Could not save Excel file: {str(e)}")


if __name__ == "__main__":
    main()
