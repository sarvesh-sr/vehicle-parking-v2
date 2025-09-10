from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, String, ForeignKey, Float, Text
from typing import List, Optional
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    mobile: Mapped[Optional[str]] = mapped_column(Text, unique=True)
    vehicle_number: Mapped[Optional[str]] = mapped_column(Text) # in the format "AB-12-CD-1234"
    is_admin: Mapped[bool] = mapped_column(default=False)
    is_deleted: Mapped[bool] = mapped_column(default=False)

    bookings: Mapped[List['Booking']] = relationship('Booking', back_populates='user')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        return str(self.id)



class ParkingLot(db.Model):
    __tablename__ = 'parking_lots'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(Text)
    location: Mapped[str] = mapped_column(Text)
    pin_code: Mapped[str] = mapped_column(Text)
    capacity: Mapped[int]
    hourly_rate: Mapped[float] = mapped_column(Float(precision=2))
    is_deleted: Mapped[bool] = mapped_column(default=False)

    parking_spots: Mapped[List["ParkingSpot"]] = relationship("ParkingSpot", back_populates="parking_lot", passive_deletes=True)


    
class ParkingSpot(db.Model):
    __tablename__ = 'parking_spots'
    spot_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    lot_id: Mapped[int] = mapped_column(ForeignKey('parking_lots.id'))
    spot_number: Mapped[int]
    status: Mapped[int] = mapped_column(default=0)  # 0 => free, 1 => booked

    parking_lot: Mapped["ParkingLot"] = relationship("ParkingLot", back_populates="parking_spots")
    bookings: Mapped[List["Booking"]] = relationship("Booking", back_populates="spot")


    
class Booking(db.Model):
    __tablename__ = 'bookings'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    spot_id: Mapped[int] = mapped_column(ForeignKey('parking_spots.spot_id'))
    vehicle_number: Mapped[str] = mapped_column(Text)  # in the format "AB-12-CD-1234"
    booking_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    cost: Mapped[Optional[float]] = mapped_column(Float(precision=2))
    status: Mapped[int] = mapped_column(default=1)  # 1 => booked, 2 => parked, 3 => completed, 0 => cancelled

    user: Mapped["User"] = relationship("User", back_populates="bookings")
    spot: Mapped["ParkingSpot"] = relationship("ParkingSpot", back_populates="bookings")
    payment: Mapped[Optional["Payment"]] = relationship("Payment", back_populates="bookings", uselist=False)


class Payment(db.Model):
    __tablename__ = 'payments'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey('bookings.id'), unique=True)
    amount: Mapped[float] = mapped_column(Float(precision=2))
    payment_method: Mapped[Optional[str]] = mapped_column(String(20))  # upi, netbanking, card
    payment_status: Mapped[str] = mapped_column(Text, default='pending')  # pending, completed, failed
    transaction_id: Mapped[Optional[str]] = mapped_column(Text, unique=True)
    payment_details: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    booking: Mapped["Booking"] = relationship("Booking", back_populates="payment")  