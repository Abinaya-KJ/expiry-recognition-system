Cloud-Based Document Verification and Expiry Recognition
A web application that allows users to register personal documents like debit/credit cards, verify their authenticity, detect expiry status using Machine Learning, and receive automatic email alerts for expired documents. Deployed on the CloudMe cloud platform.

Tech Stack

Backend: Python, Flask
Database: SQLite
Frontend: HTML, CSS 
Machine Learning: Random Forest
Cloud: CloudMe
Auth: Werkzeug password hashing


Features

User registration and login with secure hashed passwords
Add documents/cards with image upload
ML-based verification to detect duplicate or forged entries
Auto expiry detection — Valid / Near-Expiry / Expired status
Auto email alert when an expired document is detected
Masked card number display (only last 4 digits shown)
Export document data as CSV
Admin panel to manage all users and documents
Sessions auto-expire after 15 minutes
Secure cloud storage via CloudMe


Project Structure
SC - Final With Updated1/
├── app.py
├── mail_code.py
├── database.db
├── static/
│   ├── style.css
│   └── uploads/
└── templates/
├── login.html
├── register.html
├── dashboard.html
├── add_card.html
├── verify.html
├── profile.html
└── admin.html

Getting Started

Clone the repo and navigate into it
Install dependencies:

pip install flask werkzeug

Run the app:

python app.py

Visit http://127.0.0.1:5000


Environment Variables
Before running in production, set these as environment variables instead of hardcoding:
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
EMAIL_RECEIVER=receiver@gmail.com

License
Academic project — K.L.N. College of Engineering, Dept. of CSE.
