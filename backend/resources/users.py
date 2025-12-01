from flask import request
from flask_restful import Resource
from extensions import db
from models import User
from flask_jwt_extended import jwt_required
import re


def validate_email(email):
    if not email or not email.strip():
        return False, "Email is required"
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    return True, ""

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
        try:
            user = db.session.scalar(db.select(User).where(User.id == user_id, User.is_deleted == False))
            if not user:
                return {"message": "User not found"}, 404
            
            data = request.get_json()
            if not data:
                return {"message": "No data provided"}, 400
            
            if 'email' in data:
                is_valid, error_msg = validate_email(data['email'])
                if not is_valid:
                    return {"message": error_msg}, 400
                    
                existing_user = db.session.scalar(
                    db.select(User).where(User.email == data['email'].strip().lower(), User.id != user_id)
                )
                if existing_user:
                    return {"message": "Email already in use"}, 409
                user.email = data['email'].strip().lower()
            
            if 'name' in data:
                if not data['name'] or len(data['name'].strip()) < 2:
                    return {"message": "Name must be at least 2 characters"}, 400
                user.name = data['name'].strip()
            
            if 'mobile' in data:
                if data['mobile'] and not re.match(r'^[6-9]\\d{9}$', str(data['mobile']).strip()):
                    return {"message": "Invalid mobile number"}, 400
                user.mobile = data['mobile'].strip() if data['mobile'] else None
            
            if 'vehicle_number' in data:
                vehicle_number = data['vehicle_number'].strip().upper() if data['vehicle_number'] else None
                if vehicle_number and not re.match(r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$', vehicle_number):
                    return {"message": "Invalid vehicle number format"}, 400
                user.vehicle_number = vehicle_number
            
            db.session.commit()
            return {"message": "User updated successfully"}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": "Update failed. Please try again."}, 500
    
    @jwt_required()
    def delete(self, user_id):
        user = db.session.scalar(db.select(User).where(User.id == user_id, User.is_deleted == False))
        if not user:
            return {"message": "User not found"}, 404
        
        user.is_deleted = True
        db.session.commit()
        return "", 204