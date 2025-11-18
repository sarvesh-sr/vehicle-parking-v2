from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, String, ForeignKey, Numeric, Text
from werkzeug.security import generate_password_hash, check_password_hash
from typing import List, Optional
from decimal import Decimal
from datetime import datetime, timezone
from extensions import db


class BaseModel(db.Model):
    __abstract__ = True
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda:datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda:datetime.now(timezone.utc), onupdate=lambda:datetime.now(timezone.utc))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)


class User(BaseModel):
    __tablename__ = 'users'
    
    name: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(Text)
    mobile: Mapped[Optional[str]] = mapped_column(String(15), unique=True)
    vehicle_number: Mapped[Optional[str]] = mapped_column(String(20))
    is_admin: Mapped[bool] = mapped_column(default=False)
    is_deleted: Mapped[bool] = mapped_column(default=False)

    bookings: Mapped[List['Booking']] = relationship('Booking', back_populates='user')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class ParkingLot(BaseModel):
    __tablename__ = 'parking_lots'
    
    name: Mapped[str] = mapped_column(String(100))
    location: Mapped[str] = mapped_column(String(255))
    pin_code: Mapped[str] = mapped_column(String(10))
    capacity: Mapped[int]
    hourly_rate: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    is_deleted: Mapped[bool] = mapped_column(default=False)

    parking_spots: Mapped[List["ParkingSpot"]] = relationship("ParkingSpot", back_populates="parking_lot")



class ParkingSpot(BaseModel):
    __tablename__ = 'parking_spots'
    
    lot_id: Mapped[int] = mapped_column(ForeignKey('parking_lots.id'))
    spot_number: Mapped[int]
    status: Mapped[int] = mapped_column(default=0)  # 0 => free, 1 => booked

    parking_lot: Mapped["ParkingLot"] = relationship("ParkingLot", back_populates="parking_spots")
    bookings: Mapped[List["Booking"]] = relationship("Booking", back_populates="spot")



class Booking(BaseModel):
    __tablename__ = 'bookings'
    
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    spot_id: Mapped[int] = mapped_column(ForeignKey('parking_spots.id'))
    vehicle_number: Mapped[str] = mapped_column(String(20))
    booking_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda:datetime.now(timezone.utc))
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    cost: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    status: Mapped[int] = mapped_column(default=1)  # 1 => booked, 2 => parked, 3 => completed, 0 => cancelled

    user: Mapped["User"] = relationship("User", back_populates="bookings")
    spot: Mapped["ParkingSpot"] = relationship("ParkingSpot", back_populates="bookings")
    # payment: Mapped[Optional["Payment"]] = relationship("Payment", back_populates="booking", uselist=False)



# class Payment(BaseModel):
#     __tablename__ = 'payments'
    
#     booking_id: Mapped[int] = mapped_column(ForeignKey('bookings.id'), unique=True)
#     amount: Mapped[float] = mapped_column(Float(precision=2))
#     payment_method: Mapped[Optional[str]] = mapped_column(String(30))
#     payment_status: Mapped[str] = mapped_column(String(30), default='pending')
#     transaction_id: Mapped[Optional[str]] = mapped_column(String(100), unique=True)
#     payment_details: Mapped[Optional[str]] = mapped_column(Text)
#     completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

#     booking: Mapped["Booking"] = relationship("Booking", back_populates="payment")