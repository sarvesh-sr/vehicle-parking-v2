from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Booking, ParkingSpot, ParkingLot, User
from datetime import datetime, timezone, timedelta


def convert_to_ist(utc_dt):
    if utc_dt is None:
        return None
    
    ist_offset = timedelta(hours=5, minutes=30)

    if utc_dt.tzinfo is None:
        ist_dt = utc_dt + ist_offset
    else:
        utc_dt = utc_dt.astimezone(timezone.utc).replace(tzinfo=None)
        ist_dt = utc_dt + ist_offset
    return ist_dt.isoformat()



class BookingReserve(Resource):
    @jwt_required()
    def post(self):
        user_id = int(get_jwt_identity())
        data = request.get_json()
        lot_id = data.get('lot_id')
        
        # Check if user already has an active booking
        active_booking = db.session.scalar(
            db.select(Booking).where(
                Booking.user_id == user_id,
                Booking.status.in_([1, 2])
            )
        )
        
        if active_booking:
            return {"message": "You already have an active booking"}, 400
        
        # Get user vehicle number
        user = db.session.scalar(db.select(User).where(User.id == user_id))
        if not user.vehicle_number:
            return {"message": "Please add vehicle number to your profile first"}, 400
        
        # Find first available spot
        available_spot = db.session.scalar(
            db.select(ParkingSpot).where(
                ParkingSpot.lot_id == lot_id,
                ParkingSpot.status == 0
            )
        )
        
        if not available_spot:
            return {"message": "No available spots"}, 404
        
        # Create booking and update spot status
        booking = Booking(
            user_id=user_id,
            spot_id=available_spot.id,
            vehicle_number=user.vehicle_number,
            status=1,  # Reserved
            booking_time=datetime.now(timezone.utc)
        )
        available_spot.status = 1
        
        db.session.add(booking)
        db.session.commit()
        
        return {"message": "Spot reserved successfully", "booking_id": booking.id}, 201


class BookingCurrent(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        
        booking = db.session.scalar(
            db.select(Booking).where(
                Booking.user_id == user_id,
                Booking.status.in_([1, 2])
            )
        )
        
        if not booking:
            return None, 204
        
        status_map = {1: "Reserved", 2: "Occupied", 3: "Released"}
        
        return {
            "id": booking.id,
            "parking_lot_name": booking.spot.parking_lot.name,
            "spot_number": booking.spot.spot_number,
            "status": booking.status,
            "status_text": status_map.get(booking.status, "Unknown"),
            "reserved_at": convert_to_ist(booking.booking_time),
            "occupied_at": convert_to_ist(booking.start_time),
            "released_at": convert_to_ist(booking.end_time)
        }, 200


class BookingOccupy(Resource):
    @jwt_required()
    def post(self, booking_id):
        user_id = int(get_jwt_identity())
        
        booking = db.session.scalar(
            db.select(Booking).where(
                Booking.id == booking_id,
                Booking.user_id == user_id
            )
        )
        
        if not booking:
            return {"message": "Booking not found"}, 404
        
        if booking.status != 1:
            return {"message": "Booking is not in reserved state"}, 400
        
        booking.status = 2  # Occupied
        booking.start_time = datetime.now(timezone.utc)
        booking.spot.status = 2
        
        db.session.commit()
        
        return {"message": "Spot occupied successfully"}, 200


class BookingRelease(Resource):
    @jwt_required()
    def post(self, booking_id):
        user_id = int(get_jwt_identity())
        
        booking = db.session.scalar(
            db.select(Booking).where(
                Booking.id == booking_id,
                Booking.user_id == user_id
            )
        )
        
        if not booking:
            return {"message": "Booking not found"}, 404
        
        if booking.status not in [1, 2]:
            return {"message": "Booking is not active"}, 400
        
        booking.status = 3  # Released
        booking.end_time = datetime.now(timezone.utc)
        booking.spot.status = 0  # Free the spot
        
        db.session.commit()
        
        return {"message": "Spot released successfully"}, 200


class BookingHistory(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        
        bookings = db.session.scalars(
            db.select(Booking).where(
                Booking.user_id == user_id
            ).order_by(Booking.created_at.desc())
        ).all()
        
        status_map = {1: "Reserved", 2: "Occupied", 3: "Released"}
        
        return [
            {
                "id": booking.id,
                "parking_lot_name": booking.spot.parking_lot.name,
                "spot_number": booking.spot.spot_number,
                "status": booking.status,
                "status_text": status_map.get(booking.status, "Unknown"),
                "reserved_at": convert_to_ist(booking.booking_time),
                "occupied_at": convert_to_ist(booking.start_time),
                "released_at": convert_to_ist(booking.end_time)
            }
            for booking in bookings
        ], 200


class BookingAll(Resource):
    @jwt_required()
    def get(self):
        # Get identity and verify admin role
        user_id = int(get_jwt_identity())
        current_user = db.session.scalar(db.select(User).where(User.id == user_id))
        
        if not current_user or not current_user.is_admin:
            return {"message": "Admin access required"}, 403
        
        # Fetch all bookings
        bookings = db.session.scalars(
            db.select(Booking).order_by(Booking.created_at.desc())
        ).all()
        
        status_map = {0: "Cancelled", 1: "Reserved", 2: "Occupied", 3: "Released"}
        
        return [
            {
                "id": booking.id,
                "user_name": booking.user.name,
                "user_email": booking.user.email,
                "parking_lot_name": booking.spot.parking_lot.name,
                "spot_number": booking.spot.spot_number,
                "vehicle_number": booking.vehicle_number,
                "status": booking.status,
                "status_text": status_map.get(booking.status, "Unknown"),
                "reserved_at": convert_to_ist(booking.booking_time),
                "occupied_at": convert_to_ist(booking.start_time),
                "released_at": convert_to_ist(booking.end_time)
            }
            for booking in bookings
        ], 200

