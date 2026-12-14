CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      VARCHAR(80)  NOT NULL UNIQUE,
    email         VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(256) NOT NULL,
    role          VARCHAR(20)  NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    phone         VARCHAR(20),
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS parking_lots (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            VARCHAR(100) NOT NULL,
    address         VARCHAR(255) NOT NULL,
    latitude        REAL,
    longitude       REAL,
    price_per_hour  REAL         NOT NULL CHECK (price_per_hour >= 0),
    total_spots     INTEGER      NOT NULL CHECK (total_spots >= 0),
    available_spots INTEGER      NOT NULL CHECK (available_spots >= 0),
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS parking_spots (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    lot_id      INTEGER     NOT NULL,
    spot_number VARCHAR(20) NOT NULL,
    status      VARCHAR(20) NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'occupied', 'reserved')),
    created_at  DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lot_id) REFERENCES parking_lots(id) ON DELETE CASCADE,
    UNIQUE (lot_id, spot_number)
);

CREATE TABLE IF NOT EXISTS bookings (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER     NOT NULL,
    spot_id      INTEGER     NOT NULL,
    status       VARCHAR(20) NOT NULL DEFAULT 'booked' CHECK (status IN ('booked', 'parked', 'completed', 'cancelled')),
    parking_time DATETIME,
    leaving_time DATETIME,
    total_amount REAL        CHECK (total_amount >= 0),
    created_at   DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (spot_id) REFERENCES parking_spots(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS payments (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id     INTEGER     NOT NULL UNIQUE,
    amount         REAL        NOT NULL CHECK (amount >= 0),
    payment_method VARCHAR(50),
    status         VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'paid', 'failed', 'refunded')),
    paid_at        DATETIME,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_parking_spots_lot_status ON parking_spots(lot_id, status);
CREATE INDEX IF NOT EXISTS idx_bookings_user_status     ON bookings(user_id, status);
CREATE INDEX IF NOT EXISTS idx_bookings_spot_status     ON bookings(spot_id, status);

-- Sample analytical query: revenue and completed bookings per lot
SELECT pl.name AS lot_name,
       COUNT(b.id) AS completed_bookings,
       COALESCE(SUM(p.amount), 0) AS total_revenue
FROM parking_lots pl
LEFT JOIN parking_spots ps ON ps.lot_id = pl.id
LEFT JOIN bookings b      ON b.spot_id = ps.id AND b.status = 'completed'
LEFT JOIN payments p      ON p.booking_id = b.id AND p.status = 'paid'
GROUP BY pl.id, pl.name
ORDER BY total_revenue DESC;
