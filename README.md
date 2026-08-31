# 🏛️ CU Event Centre
### Covenant University — Event Management & Venue Rental System

> A full-stack Django web application for browsing, booking, and managing
> Covenant University's event spaces, photographers, decorators, caterers,
> entertainers, and MCs — all in one platform.

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Quick Start](#quick-start)
6. [Configuration](#configuration)
7. [Seed Data](#seed-data)
8. [Venues Reference](#venues-reference)
9. [Vendors & Services](#vendors--services)
10. [User Roles](#user-roles)
11. [API Endpoints](#api-endpoints)
12. [Email Notifications](#email-notifications)
13. [Deployment](#deployment)
14. [Contributing](#contributing)

---

## Project Overview

CU Event Centre is a **venue rental and event planning management system**
built for Covenant University, Ota. It allows:

- **Clients** to discover venues, browse service vendors, make bookings
  online, and receive email confirmations.
- **Vendors** (photographers, decorators, etc.) to receive booking
  notifications via email and track their assignments through a personal
  dashboard.
- **Admins** to manage venues, vendors, bookings, gallery images, and
  users through Django's admin interface.

---

## Features

### 🌐 Public (No Login Required)
| Page | Description |
|------|-------------|
| **Home** | Hero section, featured venues, services overview, gallery preview |
| **Venues** | Browse all 8 event spaces with capacity, pricing, and photos |
| **Venue Detail** | Full description, gallery, and booking CTA |
| **Gallery** | Photo gallery filterable by venue; lightbox viewer |
| **About Us** | Team profiles, venue overview, contact info |

### 👤 Client (Login Required)
| Feature | Description |
|---------|-------------|
| **Sign Up** | Registration with first name, last name, email, username, password |
| **Login / Logout** | Secure session-based authentication |
| **Book Us** | Multi-step booking: event details → venue selection → add services |
| **Live Price Summary** | Price updates in real time as you add/remove services |
| **Date Conflict Check** | API call prevents double-booking a venue on the same date |
| **My Bookings** | View all past and upcoming bookings with status badges |
| **Cancel Booking** | One-click cancellation for pending/confirmed bookings |
| **Profile** | Update name and email |

### 🛎️ Vendor
| Feature | Description |
|---------|-------------|
| **Vendor Dashboard** | Overview stats + table of all bookings they are assigned to |
| **Email Alerts** | Receive email when a client books them |

### 🔧 Admin
| Feature | Description |
|---------|-------------|
| **Django Admin** | Full CRUD for all models |
| **Booking Management** | Change booking status, view client and vendor details |
| **Gallery Upload** | Upload and tag gallery images per venue |
| **Vendor Approval** | Activate/deactivate vendors |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.10+, Django 4.2 |
| **Database** | SQLite (dev) · PostgreSQL (prod) |
| **Frontend** | Bootstrap 5.3, Vanilla JS (ES6) |
| **Icons** | Bootstrap Icons 1.11 |
| **Fonts** | Google Fonts — Playfair Display, Inter |
| **Email** | Django console backend (dev) · SMTP (prod) |
| **Storage** | Local filesystem (dev) · AWS S3 / Cloudinary (prod) |

---

## Project Structure

```
cu_event_centre/
│
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── eventcentre/                  # Django project package
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── events/                       # Core events app
│   ├── models.py                 # EventCentre, Vendor, Booking, GalleryImage …
│   ├── views.py                  # All page + JSON API views
│   ├── urls.py
│   ├── admin.py
│   └── management/
│       └── commands/
│           └── seed_data.py      # ← Database seeder
│
├── accounts/                     # Auth app
│   ├── views.py                  # signup, login, logout, profile
│   └── urls.py
│
├── templates/
│   ├── base.html                 # Navbar, footer, toast messages
│   ├── events/
│   │   ├── home.html
│   │   ├── venues.html
│   │   ├── venue_detail.html
│   │   ├── gallery.html
│   │   ├── about.html
│   │   ├── book_us.html
│   │   ├── my_bookings.html
│   │   └── vendor_dashboard.html
│   └── accounts/
│       ├── login.html
│       ├── signup.html
│       └── profile.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── media/                        # User-uploaded files (gitignored)
    ├── venues/
    ├── vendors/
    └── gallery/
```

---

## Quick Start

### Prerequisites
- Python 3.10 or higher
- pip

### 1 — Clone the repository
```bash
git clone https://github.com/your-username/cu-event-centre.git
cd cu-event-centre
```

### 2 — Create and activate a virtual environment
```bash
# macOS / Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### 4 — Apply database migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5 — Seed the database
```bash
python manage.py seed_data
```
This creates all 8 venues, 17 vendors, gallery records, 3 demo user
accounts, and 5 demo bookings.

### 6 — (Optional) Create your own superuser
```bash
python manage.py createsuperuser
```

### 7 — Start the development server
```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000** in your browser.
Admin panel: **http://127.0.0.1:8000/admin**

---

## Configuration

All configuration lives in `eventcentre/settings.py`.
Copy the relevant sections below into a `.env` file for production.

### Environment Variables (Production)

```env
SECRET_KEY=your-very-long-random-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database (PostgreSQL)
DB_NAME=cuevent_db
DB_USER=cuevent_user
DB_PASSWORD=strongpassword
DB_HOST=localhost
DB_PORT=5432

# Email (SMTP)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=CU Event Centre <noreply@cuevents.com>

# Media / Static (S3 — optional)
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
AWS_STORAGE_BUCKET_NAME=cu-event-centre
```

### Development Email (default)
Emails print to the terminal console. No SMTP setup needed:
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

---

## Seed Data

The seeder is a Django management command located at:
```
events/management/commands/seed_data.py
```

### Options
```bash
# Standard seed — skips records that already exist
python manage.py seed_data

# Wipe all existing data, then re-seed from scratch
python manage.py seed_data --clear

# Seed venues and vendors only — skip user accounts
python manage.py seed_data --no-users
```

### Demo Credentials Created by Seeder

| Username | Password | Role |
|----------|----------|------|
| `admin` | `Admin@1234` | Superuser — full Django admin access |
| `staff_user` | `Staff@1234` | Staff — admin panel read access |
| `demo_user` | `Demo@1234` | Regular client — has 5 demo bookings |

---

## Venues Reference

| # | Venue | Capacity | Price / Day |
|---|-------|----------|------------|
| 1 | Integrity Hall (Hall 1) | 2,500 | ₦500,000 |
| 2 | Dilecta Hall (Hall 2) | 300 | ₦150,000 |
| 3 | Gentleness Hall (Hall 3) | 30 | ₦50,000 |
| 4 | Goodness Field | 500 | ₦200,000 |
| 5 | Swimming Pool Area | 20 | ₦80,000 |
| 6 | Café 2 | 100 | ₦75,000 |
| 7 | Open Garden | 200 | ₦120,000 |
| 8 | Pall Mall Dining | 150 | ₦180,000 |

---

## Vendors & Services

| Category | Vendor | Price |
|----------|--------|-------|
| Photography | Daisy Photography | ₦80,000 |
| Photography | Nc Lauren Photography | ₦70,000 |
| Photography | Chukwuemeka Studios | ₦55,000 |
| Decoration | Phillips Decorations | ₦120,000 |
| Decoration | Bloom & Style Décor | ₦95,000 |
| Decoration | Adunni Elegance | ₦150,000 |
| Entertainment | CU Live Band | ₦100,000 |
| Entertainment | CU Contemporary Choir | ₦60,000 |
| Entertainment | CU Classical Choir | ₦60,000 |
| Entertainment | CU Choir (Main) | ₦80,000 |
| MC / Emcee | Miss Anita | ₦50,000 |
| MC / Emcee | Phillips (MC) | ₦45,000 |
| Event Coordination | Miss Gift | ₦150,000 |
| Event Coordination | Miss Cindy | ₦75,000 |
| Catering | Full Package (100 pax) | ₦200,000 |
| Catering | Drinks & Beverages | ₦50,000 |
| Catering | Event Cake | ₦30,000 |

---

## User Roles

```
Anonymous  →  Browse Home, Venues, Gallery, About
                    ↓  click "Book"
Client     →  Sign Up / Login → Full booking flow → My Bookings
                    ↓  vendor account linked
Vendor     →  Vendor Dashboard → see assigned bookings
                    ↓  is_staff = True
Staff      →  Django Admin (read + limited write)
                    ↓  is_superuser = True
Admin      →  Django Admin (full access)
```

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| `GET` | `/api/venue/<id>/availability/` | Returns booked dates + capacity |
| `GET` | `/api/price-summary/?venue=<id>&vendors[]=<id>…` | Live price breakdown |

### Example responses

**Venue availability**
```json
{
  "venue": "Integrity Hall (Hall 1)",
  "capacity": 2500,
  "price": "500000.00",
  "booked_dates": ["2024-12-25", "2024-12-31"]
}
```

**Price summary**
```json
{
  "total": "730000.00",
  "breakdown": [
    {"name": "Integrity Hall (Hall 1)", "price": "500000.00"},
    {"name": "Daisy Photography",       "price": "80000.00"},
    {"name": "Phillips Decorations",    "price": "120000.00"},
    {"name": "Miss Anita",              "price": "50000.00"}
  ]
}
```

---

## Email Notifications

| Trigger | Recipient | Email Content |
|---------|-----------|---------------|
| Successful sign-up | New user | Welcome email with username |
| Booking created | Client | Booking ID, venue, date, total, status |
| Booking created | Each booked vendor | Event details + client contact |

Configure SMTP in `settings.py` for production delivery (see
[Configuration](#configuration)).

---

## Deployment

### Gunicorn + Nginx (Ubuntu)
```bash
pip install gunicorn psycopg2-binary whitenoise
gunicorn eventcentre.wsgi:application --bind 0.0.0.0:8000
```

### Collect static files
```bash
python manage.py collectstatic --noinput
```

### Recommended production additions
- Add `whitenoise` to `MIDDLEWARE` for static file serving
- Set `DEBUG=False` and configure `ALLOWED_HOSTS`
- Use PostgreSQL instead of SQLite
- Store media files on AWS S3 or Cloudinary
- Set up SSL/TLS via Let's Encrypt

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "feat: add my feature"`
4. Push: `git push origin feature/my-feature`
5. Open a Pull Request

---

## Licence

This project was developed for academic purposes at Covenant University.
All rights reserved © 2024 CU Event Centre.
