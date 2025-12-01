from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db, cache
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


def calculate_duration_and_cost(booking):
    if not booking.start_time or not booking.end_time:
        return None, None
    
    # Ensure both datetimes are timezone-aware
    start_time = booking.start_time
    end_time = booking.end_time
    
    if start_time.tzinfo is None:
        start_time = start_time.replace(tzinfo=timezone.utc)
    if end_time.tzinfo is None:
        end_time = end_time.replace(tzinfo=timezone.utc)
    
    duration_seconds = (end_time - start_time).total_seconds()
    duration_hours = duration_seconds / 3600 
    
    hourly_rate = float(booking.spot.parking_lot.hourly_rate)
    
    # Calculate total cost: minimum 1 hour charge, then proportional after that
    if duration_hours <= 1:
        total_cost = hourly_rate
    else:
        total_cost = hourly_rate + ((duration_hours - 1) * hourly_rate)
    
    return duration_hours, total_cost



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
        
        user = db.session.scalar(db.select(User).where(User.id == user_id))
        if not user.vehicle_number:
            return {"message": "Please add vehicle number to your profile first"}, 400
        
        available_spot = db.session.scalar(
            db.select(ParkingSpot)
            .where(
                ParkingSpot.lot_id == lot_id,
                ParkingSpot.status == 0
            )
            .with_for_update()
            .limit(1)
        )
        
        if not available_spot:
            return {"message": "No available spots"}, 404
        
        try:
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
            
            # Invalidate cache as spot availability changed
            cache.delete('all_parking_lots')
            
            return {"message": "Spot reserved successfully", "booking_id": booking.id}, 201
        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to reserve spot. Please try again."}, 500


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
        
        duration_hours = None
        estimated_cost = None
        if booking.start_time and booking.status == 2:
            now_utc = datetime.now(timezone.utc)
            start_time = booking.start_time
            
            # If start_time is naive, make it timezone-aware
            if start_time.tzinfo is None:
                start_time = start_time.replace(tzinfo=timezone.utc)
            
            duration_seconds = (now_utc - start_time).total_seconds()
            duration_hours = round(duration_seconds / 3600, 2)
            
            hourly_rate = float(booking.spot.parking_lot.hourly_rate)
            
            if duration_hours <= 1:
                estimated_cost = hourly_rate
            else:
                estimated_cost = hourly_rate + ((duration_hours - 1) * hourly_rate)
        
        return {
            "id": booking.id,
            "parking_lot_name": booking.spot.parking_lot.name,
            "spot_number": booking.spot.spot_number,
            "hourly_rate": float(booking.spot.parking_lot.hourly_rate),
            "status": booking.status,
            "status_text": status_map.get(booking.status, "Unknown"),
            "reserved_at": convert_to_ist(booking.booking_time),
            "occupied_at": convert_to_ist(booking.start_time),
            "released_at": convert_to_ist(booking.end_time),
            "duration_hours": duration_hours,
            "estimated_cost": estimated_cost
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
        
        # Invalidate cache as spot status changed
        cache.delete('all_parking_lots')
        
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
        
        duration_hours = None
        total_cost = None
        
        if booking.start_time:
            duration_hours, total_cost = calculate_duration_and_cost(booking)
            if total_cost is not None:
                booking.cost = total_cost
        
        db.session.commit()
        
        # Invalidate cache as spot is now available again
        cache.delete('all_parking_lots')
        
        return {
            "message": "Spot released successfully",
            "duration_hours": round(duration_hours, 2) if duration_hours else 0,
            "total_cost": float(total_cost) if total_cost else 0,
            "hourly_rate": float(booking.spot.parking_lot.hourly_rate)
        }, 200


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
        
        result = []
        for booking in bookings:
            duration_hours, total_cost = calculate_duration_and_cost(booking)
            
            result.append({
                "id": booking.id,
                "parking_lot_name": booking.spot.parking_lot.name,
                "spot_number": booking.spot.spot_number,
                "hourly_rate": float(booking.spot.parking_lot.hourly_rate),
                "status": booking.status,
                "status_text": status_map.get(booking.status, "Unknown"),
                "reserved_at": convert_to_ist(booking.booking_time),
                "occupied_at": convert_to_ist(booking.start_time),
                "released_at": convert_to_ist(booking.end_time),
                "duration_hours": round(duration_hours, 2) if duration_hours else None,
                "cost": float(booking.cost) if booking.cost else (float(total_cost) if total_cost else None)
            })
        
        return result, 200


class BookingAll(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        current_user = db.session.scalar(db.select(User).where(User.id == user_id))
        
        if not current_user or not current_user.is_admin:
            return {"message": "Admin access required"}, 403
        
        bookings = db.session.scalars(
            db.select(Booking).order_by(Booking.created_at.desc())
        ).all()
        
        status_map = {0: "Cancelled", 1: "Reserved", 2: "Occupied", 3: "Released"}
        
        result = []
        for booking in bookings:
            duration_hours, total_cost = calculate_duration_and_cost(booking)
            
            result.append({
                "id": booking.id,
                "user_name": booking.user.name,
                "user_email": booking.user.email,
                "parking_lot_name": booking.spot.parking_lot.name,
                "spot_number": booking.spot.spot_number,
                "vehicle_number": booking.vehicle_number,
                "hourly_rate": float(booking.spot.parking_lot.hourly_rate),
                "status": booking.status,
                "status_text": status_map.get(booking.status, "Unknown"),
                "reserved_at": convert_to_ist(booking.booking_time),
                "occupied_at": convert_to_ist(booking.start_time),
                "released_at": convert_to_ist(booking.end_time),
                "duration_hours": round(duration_hours, 2) if duration_hours else None,
                "cost": float(booking.cost) if booking.cost else (float(total_cost) if total_cost else None)
            })
        
        return result, 200

