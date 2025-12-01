from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource
from extensions import db
from models import ParkingLot, ParkingSpot


# create new parking lot
# get all parking lots
class ParkingLotList(Resource):
    @jwt_required()
    def get(self):
        lots = db.session.scalars(db.select(ParkingLot).where(ParkingLot.is_deleted == False)).all()
        return [
            {
                'id': lot.id,
                'name': lot.name,
                'location': lot.location,
                'pin_code': lot.pin_code,
                'capacity': lot.capacity,
                'occupied': sum(1 for spot in lot.parking_spots if spot.status != 0),
                'hourly_rate': float(lot.hourly_rate),
                'is_deleted': lot.is_deleted,
                'created_at': lot.created_at.isoformat(),
                'updated_at': lot.updated_at.isoformat() if lot.updated_at else None
            } 
            for lot in lots
        ], 200
    
    @jwt_required()
    def post(self):
        data = request.get_json()

        new_lot = ParkingLot(
            name=data['name'],
            location=data['location'],
            pin_code=data['pin_code'],
            capacity=data['capacity'],
            hourly_rate=data['hourly_rate']
        )
        db.session.add(new_lot)
        db.session.flush()  # get id of new lot to create spots

        # Create spots
        for i in range(1, data['capacity'] + 1):
            spot = ParkingSpot(
                lot_id=new_lot.id,
                spot_number=i,
                status=0
            )
            db.session.add(spot)

        db.session.commit()
        return {"message": "Parking lot created successfully.", "id": new_lot.id}, 201


# get a specific parking lot
# update the lot
# delete the lot
class ParkingLotDetail(Resource):
    @jwt_required()
    def get(self, lot_id):
        lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
        if not lot:
            return {"message": "Parking lot not found"}, 404
        
        occupied_count = sum(1 for spot in lot.parking_spots if spot.status != 0)

        return {
            'id': lot.id,
            'name': lot.name,
            'location': lot.location,
            'pin_code': lot.pin_code,
            'capacity': lot.capacity,
            'hourly_rate': float(lot.hourly_rate),
            'is_deleted': lot.is_deleted,
            'created_at': lot.created_at.isoformat(),
            'updated_at': lot.updated_at.isoformat() if lot.updated_at else None,
            
            'occupied': occupied_count,
            'available': lot.capacity - occupied_count,

            'parking_spots': [
                {
                    'id': spot.id,
                    'spot_id': spot.id,
                    'spot_number': spot.spot_number,
                    'status': spot.status,
                    'booked_by': self._get_booking_info(spot)
                }
                for spot in lot.parking_spots
            ]
        }, 200
    
    def _get_booking_info(self, spot):
        """Get booking information for a spot"""
        if spot.status == 0:
            return None
        
        # Find active booking for this spot
        from models import Booking
        active_booking = db.session.scalar(
            db.select(Booking).where(
                Booking.spot_id == spot.id,
                Booking.status.in_([1, 2])
            )
        )
        
        if active_booking:
            return f"{active_booking.user.name} ({active_booking.user.email})"
        return "N/A"
    
    @jwt_required()
    def patch(self, lot_id):
        lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
        if not lot:
            return {"message": "Parking lot not found"}, 404

        data = request.get_json()

        lot.name = data.get('name', lot.name)
        lot.location = data.get('location', lot.location)
        lot.pin_code = data.get('pin_code', lot.pin_code)
        lot.hourly_rate = data.get('hourly_rate', lot.hourly_rate)

        if 'capacity' in data:
            new_capacity = data['capacity']
            current_capacity = lot.capacity
            
            if new_capacity > current_capacity:
                for i in range(current_capacity + 1, new_capacity + 1):
                    spot = ParkingSpot(lot_id=lot.id, spot_number=i, status=0)
                    db.session.add(spot)
            elif new_capacity < current_capacity:
                spots_to_remove = lot.parking_spots[new_capacity:]
                for spot in spots_to_remove:
                    db.session.delete(spot)
            
            lot.capacity = new_capacity

        db.session.commit()
        return {'message': 'Parking lot updated successfully.'}, 200
    
    @jwt_required()
    def delete(self, lot_id):
        lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
        if not lot:
            return {"message": "Parking lot not found"}, 404
        
        for spot in lot.parking_spots:
            if spot.status != 0:  # spots are not free
                return {"message": "Spots not empty"}, 409

        lot.is_deleted = True
        db.session.commit()
        return "", 204
