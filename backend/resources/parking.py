from flask import request
from flask_restful import Resource
from extensions import db
from models import ParkingLot, ParkingSpot

class ParkingLotList(Resource):
    def get(self):
        lots = db.session.scalars(db.select(ParkingLot).where(ParkingLot.is_deleted == False)).all()
        return [
            {
                'id': lot.id,
                'name': lot.name,
                'location': lot.location,
                'pin_code': lot.pin_code,
                'capacity': lot.capacity,
                'hourly_rate': float(lot.hourly_rate),
                'is_deleted': lot.is_deleted,
                'created_at': lot.created_at.isoformat(),
                'updated_at': lot.updated_at.isoformat() if lot.updated_at else None
            } 
            for lot in lots
        ], 200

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

        # Create spots automatically
        for i in range(1, data['capacity'] + 1):
            spot = ParkingSpot(
                lot_id=new_lot.id,
                spot_number=i,
                status=0
            )
            db.session.add(spot)

        db.session.commit()
        return {"message": "Parking lot created successfully.", "id": new_lot.id}, 201


class ParkingLotDetail(Resource):
    def get(self, lot_id):
        lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
        if not lot:
            return {"message": "Parking lot not found"}, 404
            
        return {
            'id': lot.id,
            'name': lot.name,
            'location': lot.location,
            'pin_code': lot.pin_code,
            'capacity': lot.capacity,
            'hourly_rate': float(lot.hourly_rate),
            'is_deleted': lot.is_deleted,
            'created_at': lot.created_at.isoformat(),
            'updated_at': lot.updated_at.isoformat() if lot.updated_at else None
        }, 200

    def patch(self, lot_id):
        """Update a parking lot"""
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

    def delete(self, lot_id):
        lot = db.session.scalar(db.select(ParkingLot).where(ParkingLot.id == lot_id, ParkingLot.is_deleted == False))
        if not lot:
            return {"message": "Parking lot not found"}, 404

        lot.is_deleted = True
        db.session.commit()
        return "", 204
