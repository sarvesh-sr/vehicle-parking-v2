# Vehicle Parking App - V2

A web application that helps users find and reserve parking spots in advance, eliminating the hassle of searching for parking at their destination.

---

## Table of Contents

1. [Overview](#overview)
2. [Workflows](#workflows)
3. [Tech Stack](#tech-stack)
4. [Database Schema](#database-schema)
5. [Project Structure](#project-structure)
6. [Getting Started](#getting-started)

---

## Overview

Vehicle Parking App - V2 is a reservation system that lets drivers locate, book, and pay for parking spots before they arrive, while giving administrators full control over lots, spots, users, bookings, and payments.

---

## Workflows

### User

1. **Authenticate** — Register or log in to the platform.
2. **Search for a parking spot** — Browse available lots and spots by location, price, or availability.
3. **View spot details** — See pricing, location, amenities, and real-time availability.
4. **Book a slot** — Select a spot and confirm the booking. Status flows: `Booked → Parked → Completed`.
5. **Parking time and leaving time are noted** — Check-in and check-out timestamps are recorded.
6. **Amount is calculated and paid** — Fees are computed based on duration and paid through the system.

### Admin

1. **Manage users** — View, add, edit, or deactivate user accounts.
2. **Manage parking lots and parking spots** — Create lots, add individual spots, set pricing, and mark spots as available or occupied.
3. **Handle bookings and payments** — Monitor active bookings, verify payments, and manage completed transactions.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, Bootstrap, Vue |
| Backend | Flask (Python) |
| ORM | SQLAlchemy |
| Database | SQLite |
| Caching / Messaging | Redis |

---

## Database Schema

The application uses a relational schema modeled in SQLite and accessed via SQLAlchemy. Below is the entity-relationship layout, table definitions, key relationships, and status lifecycles.

### Entity Relationship Overview

```text
USER (1) ──< BOOKING (many)      USER (1) ──< PAYMENT (many)
LOT   (1) ──< SPOT  (many)       SPOT  (1) ──< BOOKING (many)
BOOKING (1) ──< PAYMENT (1)
```

### Tables

#### `users`

Stores platform users (customers and administrators).

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK, autoincrement | Primary key |
| `username` | String(80) | NOT NULL, UNIQUE | Login username |
| `email` | String(120) | NOT NULL, UNIQUE | User email address |
| `password_hash` | String(256) | NOT NULL | Hashed password |
| `role` | String(20) | NOT NULL, default `user` | `user` or `admin` |
| `phone` | String(20) | Nullable | Contact phone number |
| `created_at` | DateTime | NOT NULL | Account creation timestamp |

#### `parking_lots`

Represents a physical parking facility containing multiple spots.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK, autoincrement | Primary key |
| `name` | String(100) | NOT NULL | Display name of the lot |
| `address` | String(255) | NOT NULL | Street address |
| `latitude` | Float | Nullable | GPS latitude |
| `longitude` | Float | Nullable | GPS longitude |
| `price_per_hour` | Float | NOT NULL | Hourly rate |
| `total_spots` | Integer | NOT NULL | Total number of spots |
| `available_spots` | Integer | NOT NULL | Currently available spots |
| `created_at` | DateTime | NOT NULL | Creation timestamp |

#### `parking_spots`

Individual parking spaces belonging to a lot.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK, autoincrement | Primary key |
| `lot_id` | Integer | FK → `parking_lots.id`, NOT NULL | Parent lot |
| `spot_number` | String(20) | NOT NULL | Spot identifier (e.g. `A-12`) |
| `status` | String(20) | NOT NULL, default `available` | `available`, `occupied`, or `reserved` |
| `created_at` | DateTime | NOT NULL | Creation timestamp |

#### `bookings`

Records a user's reservation of a parking spot.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK, autoincrement | Primary key |
| `user_id` | Integer | FK → `users.id`, NOT NULL | Booked by |
| `spot_id` | Integer | FK → `parking_spots.id`, NOT NULL | Reserved spot |
| `status` | String(20) | NOT NULL, default `booked` | `booked`, `parked`, `completed`, `cancelled` |
| `parking_time` | DateTime | Nullable | Check-in timestamp |
| `leaving_time` | DateTime | Nullable | Check-out timestamp |
| `total_amount` | Float | Nullable | Calculated fee |
| `created_at` | DateTime | NOT NULL | Booking creation timestamp |

#### `payments`

Payment records linked to a completed booking.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | Integer | PK, autoincrement | Primary key |
| `booking_id` | Integer | FK → `bookings.id`, NOT NULL, UNIQUE | Related booking |
| `amount` | Float | NOT NULL | Amount paid |
| `payment_method` | String(50) | Nullable | e.g. `card`, `wallet`, `cash` |
| `status` | String(20) | NOT NULL, default `pending` | `pending`, `paid`, `failed`, `refunded` |
| `paid_at` | DateTime | Nullable | Payment timestamp |

---

### Relationships

| Relationship | Cardinality | Notes |
|--------------|-------------|-------|
| User → Bookings | One-to-Many | A user can have multiple bookings over time. |
| Parking Lot → Parking Spots | One-to-Many | A lot contains many individual spots. |
| Parking Spot → Bookings | One-to-Many | A spot can be booked many times (historically). |
| Booking → Payment | One-to-One | Each booking has at most one payment record. |

---

### Status Lifecycles

**Booking status:** `booked` → `parked` → `completed` (may also be `cancelled`)

**Spot status:** `available` → `reserved` (on booking) → `occupied` (on check-in) → `available` (on completion)

---

## Project Structure

```
vehicle-parking-v2/
├── app/
│   ├── __init__.py
│   ├── models.py          # SQLAlchemy database models
│   ├── routes/            # Blueprint route modules
│   ├── services/          # Business logic (booking, payment, pricing)
│   ├── templates/         # Jinja2 HTML templates
│   └── static/            # CSS, JS, images
├── migrations/            # Database migration files
├── instance/              # SQLite database file (instance folder)
├── tests/
├── requirements.txt
├── config.py
└── run.py                 # Application entry point
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- `pip` and `venv`

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd vehicle-parking-v2

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt

# Initialize the database
flask db init
flask db migrate
flask db upgrade

# Run the application
flask run
```

The app will be available at `http://127.0.0.1:5000`.

### Seeding the Database (optional)

If seed data is provided:

```bash
flask seed
```

---

## License

MIT License