from flask import Blueprint
from flask_restful import Api
from .parking import ParkingLotList, ParkingLotDetail
from .auth import UserLogin, UserRegister, UserProfile

api_bp = Blueprint('api', __name__)

api = Api(api_bp)

api.add_resource(UserLogin, '/login')
api.add_resource(UserRegister, '/register')
api.add_resource(UserProfile, '/profile')
api.add_resource(ParkingLotList, '/parking-lots')
api.add_resource(ParkingLotDetail, '/parking-lots/<int:lot_id>')