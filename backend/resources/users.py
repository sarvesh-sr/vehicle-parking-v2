from flask import request
from flask_restful import Resource
from extensions import db
from models import User
from flask_jwt_extended import jwt_required

# get all users for admin dashboard
class UserList(Resource):
    @jwt_required()
    def get(self):
        users = db.session.scalars(db.select(User).where(User.is_deleted == False)).all()
        
        result = []
        for user in users:
            user_data = {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'mobile': user.mobile,
                'vehicle_number': user.vehicle_number,
                'active_spot': None,
                'active_spot_id': None
            }
            
            for booking in user.bookings:
                if booking.status in [1, 2]:
                     user_data['active_spot'] = f"{booking.spot.parking_lot.name} - #{booking.spot.spot_number}"
                     user_data['active_spot_id'] = booking.spot_id
                     break
            
            result.append(user_data)
            
        return result, 200