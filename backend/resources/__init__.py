from flask import Blueprint
from flask_restful import Api
from .parking import ParkingLotList, ParkingLotDetail
from .auth import UserLogin, UserRegister, UserProfile
from .users import UserList, UserDetail

api_bp = Blueprint('api', __name__)

api = Api(api_bp)

# Auth endpoints
api.add_resource(UserLogin, '/login')
api.add_resource(UserRegister, '/register')
api.add_resource(UserProfile, '/profile')

# Admin: Users endpoint
api.add_resource(UserList, '/users')
api.add_resource(UserDetail, '/users/<int:user_id>')

# Parking Lot endpoints
api.add_resource(ParkingLotList, '/parking-lots')
api.add_resource(ParkingLotDetail, '/parking-lots/<int:lot_id>')