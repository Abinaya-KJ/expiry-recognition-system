from email.message import EmailMessage
# Email config (don't hardcode sensitive data in production)
EMAIL_ADDRESS = '@gmail.com'
EMAIL_PASSWORD = 'jepq mlla sqrz fzbx'
EMAIL_RECEIVER = '@gmail.com'

def send_alert_email(prediction_label, user_email):
    # List of possible reasons for system overload
    reasons = [
        "Expired", 
        "Invalid", 

    ]
    
    overload_reason = random.choice(reasons)

    subject = f"⚠️ Expire Alert: {prediction_label} - {overload_reason}"
    body = f"""
    Alert Triggered!

    Predicted Class: {prediction_label}

    Please take immediate action if necessary.
    """

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = user_email  # Send from the logged-in user's email
    msg['To'] = EMAIL_RECEIVER  # Receiver remains the same
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_RECEIVER, 'jepq mlla sqrz fzbx')  # Login with the logged-in user's email and password
            smtp.send_message(msg)
            print("Email sent successfully.")
    except Exception as e:
        print("Failed to send email:", e)

prediction = 'Found Card Expired'
user_email = ''
send_alert_email(prediction, user_email)  # Pass user's email to send_email function
