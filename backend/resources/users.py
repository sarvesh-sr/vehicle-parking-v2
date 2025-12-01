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

# get, update, delete a specific user
class UserDetail(Resource):
    @jwt_required()
    def get(self, user_id):
        user = db.session.scalar(db.select(User).where(User.id == user_id, User.is_deleted == False))
        if not user:
            return {"message": "User not found"}, 404
        
        return {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'mobile': user.mobile,
            'vehicle_number': user.vehicle_number
        }, 200
    
    @jwt_required()
    def put(self, user_id):
        user = db.session.scalar(db.select(User).where(User.id == user_id, User.is_deleted == False))
        if not user:
            return {"message": "User not found"}, 404
        
        data = request.get_json()
        user.name = data.get('name', user.name)
        user.email = data.get('email', user.email)
        user.mobile = data.get('mobile', user.mobile)
        user.vehicle_number = data.get('vehicle_number', user.vehicle_number)
        
        db.session.commit()
        return {"message": "User updated successfully"}, 200
    
    @jwt_required()
    def delete(self, user_id):
        user = db.session.scalar(db.select(User).where(User.id == user_id, User.is_deleted == False))
        if not user:
            return {"message": "User not found"}, 404
        
        user.is_deleted = True
        db.session.commit()
        return "", 204