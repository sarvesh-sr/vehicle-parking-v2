from flask import request
from flask_restful import Resource
from extensions import db
from models import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import re


def validate_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    return True, ""


def validate_mobile(mobile):
    if not mobile:
        return True, ""  # Mobile is optional
    mobile = str(mobile).strip()
    if not re.match(r'^[6-9]\d{9}$', mobile):
        return False, "Invalid mobile number. Must be 10 digits starting with 6-9"
    return True, ""


def validate_email(email):
    if not email or not email.strip():
        return False, "Email is required"
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    return True, ""


def validate_name(name):
    if not name or not name.strip():
        return False, "Name is required"
    if len(name.strip()) < 2:
        return False, "Name must be at least 2 characters"
    if len(name.strip()) > 80:
        return False, "Name must be less than 80 characters"
    return True, ""

class UserRegister(Resource):
    def post(self):
        try:
            data = request.get_json()
            
            if not data:
                return {'message': 'No data provided'}, 400
            
            required_fields = ['name', 'email', 'password']
            for field in required_fields:
                if field not in data:
                    return {'message': f'{field} is required'}, 400
            
            is_valid, error_msg = validate_name(data['name'])
            if not is_valid:
                return {'message': error_msg}, 400
            
            is_valid, error_msg = validate_email(data['email'])
            if not is_valid:
                return {'message': error_msg}, 400
            
            if db.session.scalar(db.select(User).where(User.email == data['email'].strip().lower())):
                return {'message': 'User with this email already exists'}, 409
            
            is_valid, error_msg = validate_password(data['password'])
            if not is_valid:
                return {'message': error_msg}, 400
            
            if 'mobile' in data and data['mobile']:
                is_valid, error_msg = validate_mobile(data['mobile'])
                if not is_valid:
                    return {'message': error_msg}, 400
            
            vehicle_number = data.get('vehicle_number', '').strip().upper()
            if vehicle_number and not re.match(r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$', vehicle_number):
                return {'message': 'Invalid vehicle number format (e.g., MH12AB1234)'}, 400
            
            new_user = User(
                name=data['name'].strip(),
                email=data['email'].strip().lower(),
                mobile=data.get('mobile', '').strip() if data.get('mobile') else None,
                vehicle_number=vehicle_number if vehicle_number else None
            )
            new_user.set_password(data['password'])

            db.session.add(new_user)
            db.session.commit()

            return {'message': 'User created successfully'}, 201
        except Exception as e:
            db.session.rollback()
            return {'message': 'Registration failed. Please try again.'}, 500

class UserLogin(Resource):
    def post(self):
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        user = db.session.scalar(db.select(User).where(User.email == email, User.is_deleted == False))

        if user and user.check_password(password):
            access_token = create_access_token(identity=str(user.id))
            role = 'admin' if user.is_admin else 'user'
            return {'access_token': access_token, 'role': role}, 200

        return {"message": "Invalid credentials"}, 401

class UserProfile(Resource):
    @jwt_required()
    def get(self):
        uid = get_jwt_identity()
        user = db.session.scalar(db.select(User).where(User.id == int(uid)))

        return {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'mobile': user.mobile,
            'vehicle_number': user.vehicle_number
        }, 200
    
    @jwt_required()
    def put(self):
        try:
            uid = int(get_jwt_identity())
            user = db.session.scalar(db.select(User).where(User.id == uid))
            
            if not user:
                return {"message": "User not found"}, 404
            
            data = request.get_json()
            if not data:
                return {"message": "No data provided"}, 400
            
            if 'name' in data and data['name']:
                is_valid, error_msg = validate_name(data['name'])
                if not is_valid:
                    return {"message": error_msg}, 400
                user.name = data['name'].strip()
            
            if 'mobile' in data and data['mobile']:
                is_valid, error_msg = validate_mobile(data['mobile'])
                if not is_valid:
                    return {"message": error_msg}, 400
                    
                new_mobile = data['mobile'].strip()
                if new_mobile != user.mobile:
                    existing_user = db.session.scalar(
                        db.select(User).where(User.mobile == new_mobile, User.id != uid)
                    )
                    if existing_user:
                        return {"message": "Mobile number already in use"}, 409
                    user.mobile = new_mobile
            
            if 'vehicle_number' in data:
                vehicle_number = data['vehicle_number'].strip().upper() if data['vehicle_number'] else None
                if vehicle_number and not re.match(r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$', vehicle_number):
                    return {"message": "Invalid vehicle number format (e.g., MH12AB1234)"}, 400
                user.vehicle_number = vehicle_number
            
            if 'password' in data and data['password']:
                is_valid, error_msg = validate_password(data['password'])
                if not is_valid:
                    return {"message": error_msg}, 400
                user.set_password(data['password'])
            
            db.session.commit()
            
            return {"message": "Profile updated successfully"}, 200
        except Exception as e:
            db.session.rollback()
            return {"message": "Update failed. Please try again."}, 500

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