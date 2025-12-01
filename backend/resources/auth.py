from flask import request
from flask_restful import Resource
from extensions import db
from models import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

class UserRegister(Resource):
    def post(self):
        data = request.get_json()

        if db.session.scalar(db.select(User).where(User.email == data['email'])):
            return {'message': 'User with this email already exists'}, 409

        new_user = User(
            name=data['name'].strip(),
            email=data['email'].strip(),
            mobile=data['mobile'],
            vehicle_number=data.get('vehicle_number', "").strip().upper()
        )
        new_user.set_password(data['password'])

        db.session.add(new_user)
        db.session.commit()

        return {'message': 'User created successfully'}, 201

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
        uid = int(get_jwt_identity())
        user = db.session.scalar(db.select(User).where(User.id == uid))
        
        if not user:
            return {"message": "User not found"}, 404
        
        data = request.get_json()
        
        if 'name' in data and data['name']:
            user.name = data['name'].strip()
        
        if 'mobile' in data and data['mobile']:
            new_mobile = data['mobile'].strip()
            if new_mobile != user.mobile:
                existing_user = db.session.scalar(
                    db.select(User).where(User.mobile == new_mobile, User.id != uid)
                )
                if existing_user:
                    return {"message": "Mobile number already in use"}, 409
                user.mobile = new_mobile
        
        if 'vehicle_number' in data:
            user.vehicle_number = data['vehicle_number'].strip().upper() if data['vehicle_number'] else None
        
        if 'password' in data and data['password']:
            user.set_password(data['password'])
        
        db.session.commit()
        
        return {"message": "Profile updated successfully"}, 200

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