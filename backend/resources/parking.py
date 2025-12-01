from flask import request
from flask_jwt_extended import jwt_required
from flask_restful import Resource
from extensions import db, cache
from models import ParkingLot, ParkingSpot


# create new parking lot
# get all parking lots
class ParkingLotList(Resource):
    @jwt_required()
    @cache.cached(timeout=60, key_prefix='all_parking_lots')  # Cache for 1 minute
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
        try:
            data = request.get_json()
            
            if not data:
                return {"message": "No data provided"}, 400
            
            # Validate required fields
            required_fields = ['name', 'location', 'pin_code', 'capacity', 'hourly_rate']
            for field in required_fields:
                if field not in data:
                    return {"message": f"{field} is required"}, 400
            
            # Validate name
            if not data['name'] or len(data['name'].strip()) < 2:
                return {"message": "Parking lot name must be at least 2 characters"}, 400
            if len(data['name'].strip()) > 100:
                return {"message": "Parking lot name must be less than 100 characters"}, 400
            
            # Validate location
            if not data['location'] or len(data['location'].strip()) < 2:
                return {"message": "Location must be at least 2 characters"}, 400
            
            # Validate pin code
            if not str(data['pin_code']).strip().isdigit() or len(str(data['pin_code']).strip()) != 6:
                return {"message": "PIN code must be 6 digits"}, 400
            
            # Validate capacity
            try:
                capacity = int(data['capacity'])
                if capacity <= 0:
                    return {"message": "Capacity must be greater than 0"}, 400
                if capacity > 1000:
                    return {"message": "Capacity cannot exceed 1000 spots"}, 400
            except (ValueError, TypeError):
                return {"message": "Invalid capacity value"}, 400
            
            # Validate hourly rate
            try:
                hourly_rate = float(data['hourly_rate'])
                if hourly_rate <= 0:
                    return {"message": "Hourly rate must be greater than 0"}, 400
                if hourly_rate > 10000:
                    return {"message": "Hourly rate seems unreasonably high"}, 400
            except (ValueError, TypeError):
                return {"message": "Invalid hourly rate value"}, 400

            new_lot = ParkingLot(
                name=data['name'].strip(),
                location=data['location'].strip(),
                pin_code=str(data['pin_code']).strip(),
                capacity=capacity,
                hourly_rate=hourly_rate
            )
            db.session.add(new_lot)
            db.session.flush()  # get id of new lot to create spots

            # Create spots
            for i in range(1, capacity + 1):
                spot = ParkingSpot(
                    lot_id=new_lot.id,
                    spot_number=i,
                    status=0
                )
                db.session.add(spot)

            db.session.commit()
            
            # Invalidate cache after creating new parking lot
            cache.delete('all_parking_lots')
            
            return {"message": "Parking lot created successfully.", "id": new_lot.id}, 201
        except Exception as e:
            db.session.rollback()
            return {"message": "Failed to create parking lot. Please try again."}, 500


# get a specific parking lot
# update the lot
# delete the lot
class ParkingLotDetail(Resource):
    @jwt_required()
    @cache.cached(timeout=30, query_string=True)  # Cache for 30 seconds, unique per lot_id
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
        try:
            lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
            if not lot:
                return {"message": "Parking lot not found"}, 404

            data = request.get_json()
            if not data:
                return {"message": "No data provided"}, 400
            
            # Validate name if provided
            if 'name' in data:
                if not data['name'] or len(data['name'].strip()) < 2:
                    return {"message": "Parking lot name must be at least 2 characters"}, 400
                lot.name = data['name'].strip()
            
            # Validate location if provided
            if 'location' in data:
                if not data['location'] or len(data['location'].strip()) < 2:
                    return {"message": "Location must be at least 2 characters"}, 400
                lot.location = data['location'].strip()
            
            # Validate pin code if provided
            if 'pin_code' in data:
                if not str(data['pin_code']).strip().isdigit() or len(str(data['pin_code']).strip()) != 6:
                    return {"message": "PIN code must be 6 digits"}, 400
                lot.pin_code = str(data['pin_code']).strip()
            
            # Validate hourly rate if provided
            if 'hourly_rate' in data:
                try:
                    hourly_rate = float(data['hourly_rate'])
                    if hourly_rate <= 0:
                        return {"message": "Hourly rate must be greater than 0"}, 400
                    lot.hourly_rate = hourly_rate
                except (ValueError, TypeError):
                    return {"message": "Invalid hourly rate value"}, 400

            # Validate capacity if provided
            if 'capacity' in data:
                try:
                    new_capacity = int(data['capacity'])
                    if new_capacity <= 0:
                        return {"message": "Capacity must be greater than 0"}, 400
                    if new_capacity > 1000:
                        return {"message": "Capacity cannot exceed 1000 spots"}, 400
                except (ValueError, TypeError):
                    return {"message": "Invalid capacity value"}, 400
                    
                current_capacity = lot.capacity
                
                if new_capacity > current_capacity:
                    for i in range(current_capacity + 1, new_capacity + 1):
                        spot = ParkingSpot(lot_id=lot.id, spot_number=i, status=0)
                        db.session.add(spot)
                elif new_capacity < current_capacity:
                    # Check if any spots to be removed are occupied
                    spots_to_check = lot.parking_spots[new_capacity:]
                    for spot in spots_to_check:
                        if spot.status != 0:
                            return {"message": "Cannot reduce capacity. Some spots are currently occupied."}, 409
                    
                    spots_to_remove = lot.parking_spots[new_capacity:]
                    for spot in spots_to_remove:
                        db.session.delete(spot)
                
                lot.capacity = new_capacity

            db.session.commit()
            
            # Invalidate cache after updating
            cache.delete('all_parking_lots')
            cache.delete_memoized(self.get, self, lot_id)
            
            return {'message': 'Parking lot updated successfully.'}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": "Update failed. Please try again."}, 500
    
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
        
        # Invalidate cache after deletion
        cache.delete('all_parking_lots')
        cache.delete_memoized(self.get, self, lot_id)
        
        return "", 204
