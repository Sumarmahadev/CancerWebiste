# Cancer Care Network

A web app that helps cancer patients and families find screening camps, financial help and blood donors.

> **Demo project.** It is not medical advice. Sample camps are not real events.

## Features

| Feature | What it does |
|---|---|
| Accounts | Sign up, log in, password reset; patient, organiser and admin roles |
| Screening camps | Search by city and date, book and cancel slots |
| Organiser dashboard | Add camps, see registrations, mark attendance |
| Financial help | Suggests government schemes to check |
| Donor matching | Phone numbers are shared only after a donor accepts a verified request |
| Ask for help | Keyword-based checked answers in English, Kannada and Hindi |
| My care | Medicines and appointments |
| Statistics | Totals and camps by district, for admins |

## Tech stack

- **Frontend:** React, Vite, Tailwind CSS, React Router
- **Backend:** Django, Django REST Framework, Simple JWT
- **Database:** SQLite

## Run it locally

You need Python 3.12 or newer and Node.js 22 or newer. The commands below are for Windows Command Prompt.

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

Then:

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

Open http://localhost:5173. The admin panel is at http://localhost:8000/admin/.

Password reset links are printed in the Django terminal. No real email is sent.

## Tests

```
cd Backend
python manage.py test
```

30 backend tests cover login, booking, donor privacy, scheme matching and private care data.

## Security choices

- The refresh token is kept in an HttpOnly cookie; the access token stays in memory.
- Login and registration are rate limited.
- Booking locks the camp record to prevent overbooking.
- Camps and blood requests need admin verification before others see them (sample camps are clearly labelled).

## Limitations

- Not deployed yet.
- No automatic reminders or donor notifications.
- Health entries are not encrypted: use test data only.
- Scheme rules and Kannada and Hindi text need review before real use.

## Author
Sumar Chimacode
