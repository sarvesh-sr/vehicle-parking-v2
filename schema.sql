-- ============================================================================
-- Vehicle Parking App - V2
-- Database Schema (SQLite)
-- ============================================================================
-- This file defines the full database schema for the Vehicle Parking App,
-- including table definitions, indexes, and example SQL commands for common
-- operations.
--
-- Tables:
--   users          - Platform users (customers and administrators)
--   parking_lots   - Physical parking facilities
--   parking_spots  - Individual parking spaces within a lot
--   bookings       - User reservations of parking spots
--   payments       - Payment records linked to bookings
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Enable foreign key enforcement (SQLite specific)
-- ----------------------------------------------------------------------------
PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. users
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      VARCHAR(80)  NOT NULL UNIQUE,
    email         VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(256) NOT NULL,
    role          VARCHAR(20)  NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    phone         VARCHAR(20),
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- 2. parking_lots
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS parking_lots (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    name             VARCHAR(100) NOT NULL,
    address          VARCHAR(255) NOT NULL,
    latitude         REAL,
    longitude        REAL,
    price_per_hour   REAL         NOT NULL,
    total_spots      INTEGER      NOT NULL,
    available_spots  INTEGER      NOT NULL,
    created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- 3. parking_spots
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS parking_spots (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id      INTEGER NOT NULL,
    spot_number VARCHAR(20) NOT NULL,
    status      VARCHAR(20) NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'occupied', 'reserved')),
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lot_id) REFERENCES parking_lots(id) ON DELETE CASCADE,
    UNIQUE (lot_id, spot_number)
);

-- ----------------------------------------------------------------------------
-- 4. bookings
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bookings (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    spot_id       INTEGER NOT NULL,
    status        VARCHAR(20) NOT NULL DEFAULT 'booked' CHECK (status IN ('booked', 'parked', 'completed', 'cancelled')),
    parking_time  DATETIME,
    leaving_time  DATETIME,
    total_amount  REAL,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (spot_id) REFERENCES parking_spots(id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- 5. payments
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS payments (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id     INTEGER NOT NULL UNIQUE,
    amount         REAL     NOT NULL,
    payment_method VARCHAR(50),
    status         VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'paid', 'failed', 'refunded')),
    paid_at        DATETIME,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- Indexes for common query patterns
-- ----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_users_email     ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role      ON users(role);

CREATE INDEX IF NOT EXISTS idx_parking_lots_address ON parking_lots(address);

CREATE INDEX IF NOT EXISTS idx_parking_spots_lot_id ON parking_spots(lot_id);
CREATE INDEX IF NOT EXISTS idx_parking_spots_status ON parking_spots(status);

CREATE INDEX IF NOT EXISTS idx_bookings_user_id   ON bookings(user_id);
CREATE INDEX IF NOT EXISTS idx_bookings_spot_id   ON bookings(spot_id);
CREATE INDEX IF NOT EXISTS idx_bookings_status    ON bookings(status);
CREATE INDEX IF NOT EXISTS idx_bookings_created_at ON bookings(created_at);

CREATE INDEX IF NOT EXISTS idx_payments_booking_id ON payments(booking_id);
CREATE INDEX IF NOT EXISTS idx_payments_status     ON payments(status);

-- ============================================================================
-- EXAMPLE SQL COMMANDS
-- ============================================================================

-- ----------------------------------------------------------------------------
-- INSERT: Seed an admin user
-- ----------------------------------------------------------------------------
INSERT INTO users (username, email, password_hash, role, phone)
VALUES ('admin', 'admin@parkingapp.com', 'pbkdf2:sha256:260000$...$...', 'admin', '+1-555-0100');

-- ----------------------------------------------------------------------------
-- INSERT: Seed a regular user
-- ----------------------------------------------------------------------------
INSERT INTO users (username, email, password_hash, role, phone)
VALUES ('jdoe', 'jane.doe@example.com', 'pbkdf2:sha256:260000$...$...', 'user', '+1-555-0101');

-- ----------------------------------------------------------------------------
-- INSERT: Seed parking lots
-- ----------------------------------------------------------------------------
INSERT INTO parking_lots (name, address, latitude, longitude, price_per_hour, total_spots, available_spots)
VALUES ('Downtown Central Garage', '123 Main St, Downtown', 40.7128, -74.0060, 5.00, 50, 50);

INSERT INTO parking_lots (name, address, latitude, longitude, price_per_hour, total_spots, available_spots)
VALUES ('Airport Long-Term Lot', 'Terminal 2, Airport Blvd', 40.6413, -73.7781, 3.50, 200, 200);

-- ----------------------------------------------------------------------------
-- INSERT: Seed parking spots for lot id=1 (Downtown Central Garage)
-- ----------------------------------------------------------------------------
INSERT INTO parking_spots (lot_id, spot_number, status)
VALUES (1, 'A-01', 'available');

INSERT INTO parking_spots (lot_id, spot_number, status)
VALUES (1, 'A-02', 'available');

INSERT INTO parking_spots (lot_id, spot_number, status)
VALUES (1, 'B-01', 'available');

-- ----------------------------------------------------------------------------
-- INSERT: Create a booking (user 2 books spot 1 in lot 1)
-- ----------------------------------------------------------------------------
INSERT INTO bookings (user_id, spot_id, status, parking_time, leaving_time, total_amount)
VALUES (2, 1, 'booked', NULL, NULL, NULL);

-- Mark the spot as reserved once booked
UPDATE parking_spots
SET status = 'reserved'
WHERE id = 1;

-- Decrement available spots on the lot
UPDATE parking_lots
SET available_spots = available_spots - 1
WHERE id = 1;

-- ----------------------------------------------------------------------------
-- INSERT: Record a payment for booking id=1
-- ----------------------------------------------------------------------------
INSERT INTO payments (booking_id, amount, payment_method, status, paid_at)
VALUES (1, 15.00, 'card', 'paid', CURRENT_TIMESTAMP);

-- Mark booking as completed
UPDATE bookings
SET status = 'completed',
    leaving_time = CURRENT_TIMESTAMP,
    total_amount = 15.00
WHERE id = 1;

-- Mark spot as available again after completion
UPDATE parking_spots
SET status = 'available'
WHERE id = 1;

-- Increment available spots back on the lot
UPDATE parking_lots
SET available_spots = available_spots + 1
WHERE id = 1;

-- ----------------------------------------------------------------------------
-- SELECT: List all users
-- ----------------------------------------------------------------------------
SELECT id, username, email, role, created_at
FROM users
ORDER BY created_at DESC;

-- ----------------------------------------------------------------------------
-- SELECT: Find available parking lots with at least one open spot
-- ----------------------------------------------------------------------------
SELECT id, name, address, price_per_hour, available_spots
FROM parking_lots
WHERE available_spots > 0
ORDER BY name;

-- ----------------------------------------------------------------------------
-- SELECT: View available spots in a specific lot (lot_id = 1)
-- ----------------------------------------------------------------------------
SELECT id, spot_number, status
FROM parking_spots
WHERE lot_id = 1
  AND status = 'available'
ORDER BY spot_number;

-- ----------------------------------------------------------------------------
-- SELECT: Booking details with user and spot info (join across 3 tables)
-- ----------------------------------------------------------------------------
SELECT b.id            AS booking_id,
       u.username      AS user,
       u.email         AS user_email,
       pl.name         AS lot_name,
       ps.spot_number  AS spot_number,
       b.status        AS booking_status,
       b.parking_time,
       b.leaving_time,
       b.total_amount,
       b.created_at
FROM bookings b
JOIN users u          ON b.user_id   = u.id
JOIN parking_spots ps ON b.spot_id   = ps.id
JOIN parking_lots pl  ON ps.lot_id   = pl.id
ORDER BY b.created_at DESC;

-- ----------------------------------------------------------------------------
-- SELECT: Payments with booking and user context
-- ----------------------------------------------------------------------------
SELECT p.id             AS payment_id,
       b.id             AS booking_id,
       u.username       AS user,
       p.amount,
       p.payment_method,
       p.status         AS payment_status,
       p.paid_at
FROM payments p
JOIN bookings b ON p.booking_id = b.id
JOIN users u    ON b.user_id    = u.id
ORDER BY p.paid_at DESC;

-- ----------------------------------------------------------------------------
-- SELECT: Active bookings (status = 'booked' or 'parked')
-- ----------------------------------------------------------------------------
SELECT b.id, u.username, ps.spot_number, pl.name AS lot_name, b.status, b.created_at
FROM bookings b
JOIN users u         ON b.user_id = u.id
JOIN parking_spots ps ON b.spot_id = ps.id
JOIN parking_lots pl ON ps.lot_id = pl.id
WHERE b.status IN ('booked', 'parked')
ORDER BY b.created_at;

-- ----------------------------------------------------------------------------
-- UPDATE: Change a user's role to admin
-- ----------------------------------------------------------------------------
UPDATE users
SET role = 'admin'
WHERE id = 2;

-- ----------------------------------------------------------------------------
-- UPDATE: Cancel a booking and free the spot
-- ----------------------------------------------------------------------------
UPDATE bookings
SET status = 'cancelled'
WHERE id = 1 AND status = 'booked';

UPDATE parking_spots
SET status = 'available'
WHERE id = 1;

UPDATE parking_lots
SET available_spots = available_spots + 1
WHERE id = (SELECT lot_id FROM parking_spots WHERE id = 1);

-- ----------------------------------------------------------------------------
-- DELETE: Remove a payment record (cascade protects booking integrity)
-- ----------------------------------------------------------------------------
DELETE FROM payments
WHERE id = 1;

-- ----------------------------------------------------------------------------
-- DELETE: Remove a user and all their bookings/payments (via ON DELETE CASCADE)
-- ----------------------------------------------------------------------------
-- DELETE FROM users WHERE id = 99;

-- ============================================================================
-- End of schema.sql
-- ============================================================================