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
            name=data['name'],
            email=data['email'],
            mobile=data['mobile'],
            vehicle_number=data.get('vehicle_number', "")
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

        user = db.session.scalar(db.select(User).where(User.email == email))

        if user and user.check_password(password):
            access_token = create_access_token(identity=str(user.id))
            return {'access_token': access_token}, 200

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

