<div align="center">

# 🎗️ Cancer Care Network

**From "I'm worried" to "I'm getting help": screening camps, financial help and blood donors in one place.**

![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-A30000)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?logo=tailwindcss&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

</div>

> ⚠️ **Demo project.** It is not medical advice. Sample camps are not real events.

---

## 📌 The problem

Families facing cancer have to search in many places for screening camps, money for treatment and blood donors. This app brings these together, with help in English, Kannada and Hindi.

## ✨ Features

| | Feature | What it does |
|---|---|---|
| 🔐 | **Accounts** | Sign up, log in, password reset; patient, organiser and admin roles |
| 🏥 | **Screening camps** | Search by city and date, book and cancel slots |
| 📋 | **Organiser dashboard** | Add camps, view registrations, mark attendance |
| 💰 | **Financial help** | Suggests government schemes to check |
| 🩸 | **Donor matching** | Phone numbers are shared only after a donor accepts |
| 💬 | **Ask for help** | Checked, pre-written answers matched by keyword |
| 💊 | **My care** | Medicines and appointments |
| 📊 | **Statistics** | Totals and camps by district, for admins |

## 📸 Screenshots

| Home | Screening camps |
|---|---|
| ![Home page](https://github.com/Sumarmahadev/CancerWebiste/blob/2200ff2a4ab14d269fc5d2df319fb75e063a1060/Backend/Images/home.png) | ![Camp finder](https://github.com/Sumarmahadev/CancerWebiste/blob/2200ff2a4ab14d269fc5d2df319fb75e063a1060/Backend/Images/camps%20(1).png) |
| **Financial help** | **Ask for help** |
| ![Scheme finder](https://github.com/Sumarmahadev/CancerWebiste/blob/23d655b5082dc6a584528c282f45b02b3ded4351/Backend/Images/schemes.png) | ![Help assistant](https://github.com/Sumarmahadev/CancerWebiste/blob/2200ff2a4ab14d269fc5d2df319fb75e063a1060/Backend/Images/help.png) |

## 🏗️ How it works

```mermaid
flowchart LR
    U[Browser] --> R[React + Vite]
    R -->|/api with JWT| D[Django REST Framework]
    D --> DB[(SQLite)]
    A[Administrator] -->|verifies camps and requests| D
```

## 📂 Project structure

```
CancerWebiste/
├── Backend/
│   ├── Cancer/        # settings and URLs
│   ├── accounts/      # users, login, password reset
│   ├── camps/         # camps, bookings, organiser dashboard
│   ├── donors/        # donor matching
│   ├── care/          # medicines and appointments
│   └── core/          # contact, quotes, schemes, help assistant
└── vite-project/
    └── src/
        ├── auth/        # login state
        ├── components/  # shared parts
        └── pages/       # one file per screen
```

## 🚀 Getting started

You need **Python 3.12+** and **Node.js 22+**. Commands are for Windows Command Prompt.

### 1. Backend

```
cd Backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create `Backend\.env`:

```
DEBUG=true
SECRET_KEY=your-own-long-random-key
ALLOWED_HOSTS=localhost,127.0.0.1
FRONTEND_ORIGINS=http://localhost:5173
```

```
python manage.py migrate
python manage.py createsuperuser
python manage.py sample_camps
python manage.py runserver
```

### 2. Frontend (second terminal)

```
cd vite-project
npm install
npm run dev
```

| Open | Address |
|---|---|
| Website | http://localhost:5173 |
| Admin panel | http://localhost:8000/admin/ |

Password reset links are printed in the Django terminal. No real email is sent.

## 🔌 Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register/`, `/api/auth/login/` | Sign up and log in |
| GET | `/api/camps/` | List camps |
| POST | `/api/camps/<id>/book/` | Book a slot |
| POST | `/api/schemes/check/` | Find schemes |
| GET, PUT | `/api/donor/` | Donor profile and matching requests |
| POST | `/api/blood-requests/` | Request blood or platelets |
| POST | `/api/helper/ask/` | Ask a question |

## 🔒 Security choices

- Refresh token in an HttpOnly cookie; access token kept in memory
- Rate limits on login and registration
- Booking locks the camp record to prevent overbooking
- Camps and blood requests need admin verification (sample camps are labelled)

## 🧪 Tests

```
cd Backend
python manage.py test
```

30 backend tests cover login, booking, donor privacy, scheme matching and private care data.

## 🚧 Limitations

- Not deployed yet
- No automatic reminders or donor notifications
- The help assistant matches keywords; it is not an AI chatbot
- Health entries are not encrypted, so use test data only
- Scheme rules and Kannada and Hindi text need review before real use

## 🛣️ Roadmap

- [ ] Deploy with PostgreSQL
- [ ] Email verification and real email sending
- [ ] Reminders and donor notifications

## 👤 Author

**Sumar Chimacode**, Bangalore
