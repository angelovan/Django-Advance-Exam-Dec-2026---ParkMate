# ParkMate — Smart Parking Management System

**ParkMate** is a full-stack web application built with **Django** and **PostgreSQL** for managing urban parking facilities, individual parking spots (including Electric Vehicle charging spots), user vehicles, monthly subscription plans, time-slot bookings, and real-time in-app notifications.

---

## Table of Contents

1. [Key Features & Business Rules](#key-features--business-rules)
2. [Tech Stack](#tech-stack)
3. [Project Architecture](#project-architecture)
4. [Prerequisites](#prerequisites)
5. [Installation & Local Setup (Step-by-Step)](#installation--local-setup-step-by-step)
6. [Administrator Guide & Sample Data](#administrator-guide--sample-data)
   * [Sample Parking Locations (Bulgaria)](#sample-parking-locations-bulgaria)
   * [Sample Subscription Plans](#sample-subscription-plans)
7. [Regular User Guide & Testing Walkthrough](#regular-user-guide--testing-walkthrough)
8. [Main Application Routes](#main-application-routes)
9. [Running Tests](#running-tests)

---

## Key Features & Business Rules

### Core Functionality

* **Authentication & Profiles (`user_accounts`):** Custom user model (`ParkMateUser`), full user registration, login, logout, and profile overview showing active subscription details and registered vehicles.
* **Vehicle Management (`user_accounts`):** Complete CRUD operations for personal vehicles, including license plate, brand, model, and fuel type (`Petrol`, `Diesel`, `Hybrid`, `Electric`).
* **Parking Locations & Dynamic Availability (`parking_locations`):**
  * Public catalog of active parking locations with live availability counters (`available / total`).
  * Dynamic spot filtering that automatically hides spots with active or upcoming confirmed bookings.
  * Inline management of multiple parking spots directly from the location page in Django Admin.
* **Subscription System (`subscriptions`):**
  * Browse active monthly plans, subscribe with one click, and cancel at any time.
  * Active subscribers automatically receive **`0.00 EUR`** booking rates across the platform.
* **Smart Booking Engine (`bookings`):**
  * Reserve available spots for a selected vehicle and time window.
  * Automatic total price calculation based on duration and the location's hourly rate (or `0.00 EUR` if covered by an active subscription).
  * Cancel upcoming bookings to immediately release the spot back to the available pool.
* **In-App Notification System (`hub`):**
  * Automatically generates notifications upon booking confirmation and cancellation.
  * Supports marking individual notifications or all notifications as read.

### Enforced Server-Side Validation Rules

* **EV Spot Restriction:** Only vehicles with fuel type `Electric` can reserve `EV` parking spots. Electric vehicles may book both `Standard` and `EV` spots.
* **No Spot Double-Booking:** A parking spot cannot be booked if another non-cancelled booking overlaps the requested time interval.
* **No Vehicle Double-Booking:** A single vehicle cannot hold two overlapping active bookings at the same time (even at different spots or locations).
* **Valid Time Intervals:** Bookings cannot start in the past, and `end_time` must strictly be after `start_time`.
* **Ownership & Access Control:** Users can only book with their own vehicles, view their own bookings/notifications, and cancel their own reservations (`LoginRequiredMixin` + queryset filtering).

---

## Tech Stack

* **Backend:** Python 3.13, Django `6.1.4`, Django REST Framework `3.18.3`
* **Frontend:** HTML5, CSS3, Bootstrap 5, Django Templates
* **Database:** PostgreSQL (`psycopg2-binary 2.9.13`)
* **Media & Image Handling:** Pillow `13.0.0`
* **Async Tasks & Caching Infrastructure:** Celery `5.7.0`, Redis `8.2.0`
* **Configuration & Utilities:** `python-dotenv 1.2.4`, `python-dateutil 2.9.0.post0`, `tzdata 2026.6` (Timezone: `Europe/Sofia`)
* **Version Control:** Git / GitHub

---

## Project Architecture

```text
ParkMate/
├── api/                 # Django REST Framework endpoints
├── bookings/            # Booking model, clean() business validations, forms, views, URLs
├── hub/                 # Landing page (HomeView) and Notification system
├── parking_locations/   # ParkingLocation & ParkingSpot models, inline admin, availability logic
├── parkmate/            # Main Django project configuration (settings.py, root urls.py)
├── static/              # Static assets (CSS, JS, images)
├── subscriptions/       # SubscriptionPlan model, subscribe/cancel workflow
├── templates/           # Global base.html and app-specific Bootstrap templates
├── user_accounts/       # Custom ParkMateUser model, Vehicle model, authentication & vehicle CRUD
├── .env                 # Environment variables (not committed to Git)
├── manage.py
├── requirements.txt
└── README.md
```

---

## Prerequisites

Before running the project locally, make sure you have the following installed:

* **Python 3.11+** (recommended: Python 3.13)
* **PostgreSQL** (running locally on port `5432`, or accessible via network)
* **pip** (Python package manager)
* **Git**
* *(Optional)* **Redis** — required only if running Celery background workers

---

## Installation & Local Setup (Step-by-Step)

Follow these exact steps to download, configure, and run **ParkMate** on your computer.

### Step 1: Clone the Repository

```bash
git clone https://github.com/angelovan/Django-Advance-Exam-Dec-2026---ParkMate.git 
cd ParkMate
```

### Step 2: Create and Activate a Virtual Environment

**On Windows (PowerShell / Command Prompt):**

```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

*(You should see `(venv)` at the beginning of your terminal prompt.)*

### Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 4: Create the PostgreSQL Database

Open **pgAdmin** or **psql** and create an empty database for the project:

```sql
CREATE DATABASE parkmate_db;
```

### Step 5: Configure Environment Variables (`.env`)

Create a `.env` file in the project root directory (next to `manage.py`) and populate it with your local credentials:

```env
SECRET_KEY=your-django-secret-key-here
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=parkmate_db
DB_USER=postgres
DB_PASSWORD=your-postgres-password
DB_HOST=localhost
DB_PORT=5432

CELERY_BROKER_URL=redis://localhost:6379/0
```

### Step 6: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 7: Create an Administrator Account (Superuser)

```bash
python manage.py createsuperuser
```

Follow the terminal prompts to enter a **username**, **email**, and **password**.

### Step 8: Start the Development Server

```bash
python manage.py runserver
```

### Step 9: Open the Application in Your Browser

* **Web Application:** `http://127.0.0.1:8000/`
* **Django Admin Panel:** `http://127.0.0.1:8000/admin/`

---

## Administrator Guide & Sample Data

Because a fresh PostgreSQL database starts empty, the administrator should first populate **Parking Locations (with spots)** and **Subscription Plans** via the Django Admin Panel.

### Step-by-Step Admin Setup

1. **Open** `http://127.0.0.1:8000/admin/` **and log in** with your superuser credentials.
2. **Add Parking Locations & Spots:**
   * Click **Parking Locations → Add Parking Location**.
   * Fill in **Name**, **Address**, **Description**, **Hourly rate**, and optionally upload an **Image**.
   * Ensure **Is active** is checked.
   * Scroll down to the **Parking spots** inline section on the same page to add multiple spots at once (enter **Spot number**, select **Spot type** — `Standard` or `Electric Vehicle (EV)`, and keep **Is available** checked).
   * Click **Save**.
3. **Add Subscription Plans:**
   * Click **Subscriptions → Subscription Plans → Add Subscription Plan**.
   * Fill in the plan title, monthly price, description, monthly booking limit, and EV spot inclusion.
   * Ensure **Is active** is checked so the plan is visible to users on `/subscriptions/`.
   * Click **Save**.
4. **Monitor System Activity:**
   * Review all reservations and statuses under **Bookings → Bookings**.
   * Inspect system-generated alerts under **Hub → Notifications**.

### Sample Parking Locations (Bulgaria)

Use the following ready-to-enter sample data to populate the catalog quickly:

| Location Name | City | Address | Hourly Rate | Total Spots | Suggested Spot Breakdown |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Sofia Center Garage** | Sofia | 42 Vitosha Blvd., Sofia 1000 | 2.00 EUR/h | 8 | 5 Standard (`A1`–`A5`), 3 EV (`E1`–`E3`) |
| **Megapark Business Parking** | Sofia | 115 Tsarigradsko Shousse Blvd., Sofia 1784 | 1.50 EUR/h | 7 | 4 Standard (`13`, `23`, `45`, `79`), 3 EV (`2`, `12`, `46`) |
| **Plovdiv Kapana Lot** | Plovdiv | 18 Hristo Dyukmedzhiev St., Plovdiv 4000 | 1.20 EUR/h | 6 | 4 Standard (`P1`–`P4`), 2 EV (`PE1`–`PE2`) |
| **Varna Sea Garden Parking** | Varna | 85 Primorski Blvd., Varna 9000 | 1.50 EUR/h | 6 | 4 Standard (`V1`–`V4`), 2 EV (`VE1`–`VE2`) |
| **Burgas Marina Park** | Burgas | 12 Aleksandrovska St., Burgas 8000 | 1.00 EUR/h | 5 | 4 Standard (`B1`–`B4`), 1 EV (`BE1`) |

### Sample Subscription Plans

Create the following plans in **Admin → Subscription Plans** to give users clear choices:

| Plan Title | Monthly Fee | EV Spots Included | Suggested Booking Limit | Features & Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **City Starter** | 19.99 EUR / month | No | 15 bookings / month | Ideal for occasional city drivers. Covers standard parking spots at `0.00 EUR` per booking across all active locations. |
| **Daily Commuter** | 39.99 EUR / month | No | 40 bookings / month | Built for everyday office commuters. Offers generous monthly bookings on standard spots with zero hourly fees. |
| **EV Eco Pass** | 49.99 EUR / month | Yes | 35 bookings / month | Tailored for electric vehicle owners. Includes full access to both Standard and EV charging spots at `0.00 EUR` per booking. |
| **Unlimited Pro** | 69.99 EUR / month | Yes | Unlimited (e.g., `999`) | Designed for frequent drivers and business travelers. Provides unrestricted monthly bookings across all locations, including EV spots. |

---

## Regular User Guide & Testing Walkthrough

This walkthrough allows both regular users and project evaluators to test every core feature end-to-end:

1. **Create an Account & Log In:**
   * Click **Register** in the navigation bar, complete the registration form, and log in.
2. **Register Vehicles (Test EV & Non-EV Rules):**
   * Navigate to **Profile** → **Add Vehicle**.
   * Add two vehicles for testing: one **Petrol/Diesel** car and one **Electric** car.
3. **Explore Parking Locations:**
   * Open **Locations** (`/locations/`) and click on any parking facility.
   * Observe the live availability badge (e.g., `7 / 7 available`) and the list of available spots.
4. **Make a Booking & Verify Validation:**
   * Click **Book Now** on an **EV** spot and try selecting your **Petrol** car → the form will block submission with a validation error.
   * Switch to your **Electric** car, select a future start and end time, and click **Confirm Booking**.
   * Return to the location page: the availability counter decreases by 1, and the booked spot is no longer listed as available.
   * Try booking a second spot for the **same vehicle** during an overlapping time window → the form will block submission with a validation error.
5. **Test Subscription Pricing:**
   * Go to **Plans** (`/subscriptions/`) and click **Subscribe** on any plan.
   * Verify the active plan and expiration date on your **Profile** page.
   * Make a new booking — the calculated price in **My Bookings** will automatically be **`0.00 EUR`**.
   * Optionally cancel your subscription from your **Profile** page.
6. **Cancel a Booking:**
   * Go to **My Bookings** (`/bookings/`) and click **Cancel** on an active booking.
   * The status changes to `Cancelled`, and the spot immediately becomes available again on the location page.
7. **Check Notifications:**
   * Open **Notifications** (`/notifications/`).
   * Verify that automatic notifications were created for both the confirmed and cancelled bookings.
   * Test **Mark as Read** on a single item and **Mark All as Read** for the remaining items.

---

## Main Application Routes

| URL Path | Description | Access |
| :--- | :--- | :--- |
| `/` | Home page with platform overview | Public |
| `/locations/` | List of active parking locations | Public |
| `/locations/<id>/` | Location details and available spots | Public |
| `/subscriptions/` | Available monthly subscription plans | Public |
| `/accounts/register/` | New user registration | Public |
| `/accounts/login/` | User login | Public |
| `/accounts/profile/` | User profile, active plan, and vehicles | Authenticated |
| `/bookings/` | User's booking history and cancellations | Authenticated |
| `/bookings/create/<spot_id>/` | Create a new booking for a specific spot | Authenticated |
| `/notifications/` | User's in-app notifications | Authenticated |
| `/admin/` | Django Administration Panel | Staff / Superuser |

---

## Running Tests

To run the automated test suite, execute the following command from the project root directory (with your virtual environment activated):

```bash
python manage.py test
```