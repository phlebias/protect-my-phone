import os
import json
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv, set_key

# Constants
ENV_PATH = '.env'
PROVIDERS_PATH = 'providers.json'
USER_INFO_PATH = 'user_info.json'
TEMPLATES_PATH = 'templates.json'

def init_env():
    """Ensure .env exists or create it from .env.example"""
    if not os.path.exists(ENV_PATH):
        if os.path.exists('.env.example'):
            import shutil
            shutil.copy('.env.example', ENV_PATH)
        else:
            with open(ENV_PATH, 'w') as f:
                f.write("# SMTP Credentials\n")
    load_dotenv(ENV_PATH)

def setup_smtp():
    print("\n--- SMTP Configuration Setup ---")
    server = input(f"SMTP Server [{os.getenv('SMTP_SERVER', 'smtp.gmail.com')}]: ") or os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    port = input(f"SMTP Port [{os.getenv('SMTP_PORT', '587')}]: ") or os.getenv('SMTP_PORT', '587')
    email = input(f"Sender Email [{os.getenv('SENDER_EMAIL', '')}]: ") or os.getenv('SENDER_EMAIL', '')
    password = input("Sender Password / App Password: ") or os.getenv('SENDER_PASSWORD', '')

    set_key(ENV_PATH, "SMTP_SERVER", server)
    set_key(ENV_PATH, "SMTP_PORT", port)
    set_key(ENV_PATH, "SENDER_EMAIL", email)
    set_key(ENV_PATH, "SENDER_PASSWORD", password)
    
    load_dotenv(ENV_PATH, override=True)
    print("SMTP settings updated successfully!")

def manage_providers():
    while True:
        with open(PROVIDERS_PATH, 'r') as f:
            data = json.load(f)
            providers = data['providers']
        
        print("\n--- Provider Management ---")
        for i, p in enumerate(providers):
            print(f"{i+1}. {p['name']} ({p['email']})")
        
        print("\nOptions: [a]dd, [d]elete, [b]ack")
        choice = input("Choice: ").lower()
        
        if choice == 'a':
            name = input("Provider Name: ")
            email = input("Contact Email: ")
            template = input("Template ID (phone_lost/bank_lost): ")
            providers.append({"id": name.lower().replace(" ", "_"), "name": name, "email": email, "template": template})
            with open(PROVIDERS_PATH, 'w') as f:
                json.dump({"providers": providers}, f, indent=2)
            print("Provider added.")
        elif choice == 'd':
            idx = int(input("Enter number to delete: ")) - 1
            if 0 <= idx < len(providers):
                removed = providers.pop(idx)
                with open(PROVIDERS_PATH, 'w') as f:
                    json.dump({"providers": providers}, f, indent=2)
                print(f"Removed {removed['name']}.")
        elif choice == 'b':
            break

def load_config():
    with open(PROVIDERS_PATH, 'r') as f:
        providers = json.load(f)['providers']
    with open(USER_INFO_PATH, 'r') as f:
        user_info = json.load(f)
    with open(TEMPLATES_PATH, 'r') as f:
        templates = json.load(f)
    return providers, user_info, templates

def send_email(to_email, subject, body):
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = os.getenv('SENDER_EMAIL')
    msg['To'] = to_email

    try:
        with smtplib.SMTP(os.getenv('SMTP_SERVER'), int(os.getenv('SMTP_PORT'))) as server:
            server.starttls()
            server.login(os.getenv('SENDER_EMAIL'), os.getenv('SENDER_PASSWORD'))
            server.send_message(msg)
        print(f"Successfully sent email to {to_email}")
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")

def run_notifications():
    providers, user, templates = load_config()
    
    print("\n--- Preparing Notifications ---")
    for p in providers:
        template = templates.get(p['template'])
        if not template:
            print(f"Warning: Template {p['template']} not found for {p['name']}")
            continue
            
        subject = template['subject']
        body = template['body'].format(
            provider_name=p['name'],
            user_name=user['name'],
            user_phone=user['phone'],
            user_imei=user['imei'],
            user_account=user['account_number']
        )
        
        print(f"\nNotification for {p['name']}:")
        print(f"Subject: {subject}")
        print(f"To: {p['email']}")
        
        confirm = input("Send this email? (y/n): ")
        if confirm.lower() == 'y':
            send_email(p['email'], subject, body)
        else:
            print("Skipped.")

def main():
    init_env()
    while True:
        print("\n=== Phone Theft Notification System ===")
        print("1. Trigger Notifications")
        print("2. Setup SMTP Credentials")
        print("3. Manage Providers")
        print("4. Exit")
        
        choice = input("Choice: ")
        
        if choice == '1':
            run_notifications()
        elif choice == '2':
            setup_smtp()
        elif choice == '3':
            manage_providers()
        elif choice == '4':
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
