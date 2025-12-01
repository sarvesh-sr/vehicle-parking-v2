from flask import Blueprint
from flask_restful import Api
from .parking import ParkingLotList, ParkingLotDetail
from .auth import UserLogin, UserRegister, UserProfile
from .users import UserList, UserDetail
from .bookings import BookingReserve, BookingCurrent, BookingOccupy, BookingRelease, BookingHistory, BookingAll
from .statistics import AdminStatsParking, AdminStatsRevenue, AdminStatsBookings, AdminStatsUsers, UserStats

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

# Booking endpoints
api.add_resource(BookingReserve, '/bookings/reserve')
api.add_resource(BookingCurrent, '/bookings/current')
api.add_resource(BookingOccupy, '/bookings/<int:booking_id>/occupy')
api.add_resource(BookingRelease, '/bookings/<int:booking_id>/release')
api.add_resource(BookingHistory, '/bookings/history')
api.add_resource(BookingAll, '/bookings/all')

# Statistics endpoints
api.add_resource(AdminStatsParking, '/admin/stats/parking')
api.add_resource(AdminStatsRevenue, '/admin/stats/revenue')
api.add_resource(AdminStatsBookings, '/admin/stats/bookings')
api.add_resource(AdminStatsUsers, '/admin/stats/users')
api.add_resource(UserStats, '/user/stats')