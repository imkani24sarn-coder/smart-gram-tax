
# Smart Gram Tax
### Digital House Tax Management System for Rural Communities

## About the Project

Smart Gram Tax is a digital house tax information and assistance system designed to help rural residents access basic house tax information easily.

The project focuses especially on elderly people and residents who may have limited digital knowledge. It provides a simple interface with multilingual support and voice-based assistance.

This project is developed as a prototype for educational purposes.

## Objectives

- Make house tax information easier to understand and access.
- Provide voice-based assistance for users.
- Support Kannada, English and Hindi.
- Help users understand their annual tax, paid amount and pending amount.
- Assist residents in preparing formal house tax-related complaint letters.

## Features

1. **Property Search** – Search property information using a Property ID.
2. **Tax Information** – View annual tax, amount paid and pending amount.
3. **Voice Assistant** – Ask house tax-related questions using voice.
4. **Multilingual Support** – Supports Kannada, English and Hindi.
5. **Voice Responses** – Provides spoken responses to users.
6. **Complaint Assistance** – Generate formal complaint letters for house tax-related issues.
7. **Payment History** – View sample payment records associated with properties.

## Technologies Used

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask

### Database
- SQLite

### APIs and Tools
- Sarvam AI Text-to-Speech API
- Translation API
- Browser Speech Recognition
- Git and GitHub

## Project Structure

smart-gram-tax/
│
├── backend/
│   └── app.py
│
├── database/
│   ├── database.py
│   └── smart_gram_tax.db
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
└── .gitignore

## How to Run the Project

### 1. Clone the Repository

git clone https://github.com/imkani24sarn-coder/smart-gram-tax.git

### 2. Open the Project Folder

cd smart-gram-tax

### 3. Install Required Packages

pip install flask flask-cors requests

### 4. Configure API Keys

Set the required API keys as environment variables:

- INDIA_API_KEY
- SARVAM_API_KEY

Never share your API keys publicly.

### 5. Run the Database File

python database/database.py

### 6. Start the Flask Server

python backend/app.py

### 7. Open the Website

Open your browser and visit:

http://127.0.0.1:5000/

## Sample Property Data

The project includes nine fictional sample property records for demonstration.

Property IDs:

- SGT101
- SGT102
- SGT103
- SGT104
- SGT105
- SGT106
- SGT107
- SGT108
- SGT109

## Important Note

This project is an educational prototype. The property information and payment records are sample data and are not connected to actual Gram Panchayat or government databases.

It does not process real government tax payments or officially submit complaints.

Residents should verify actual tax details and payment procedures with their local Gram Panchayat or authorised service centre.

## Future Enhancements

- Integration with verified government property tax services.
- More regional language support.
- Improved voice recognition for rural users.
- Additional accessibility features.
- Secure integration with official payment services, where available.

## Project Purpose

Smart Gram Tax aims to make house tax information more accessible, understandable and convenient for rural communities through simple digital technology.

---

**Developed as an academic project.**
