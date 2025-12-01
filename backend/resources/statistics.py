from flask import request
from flask_restful import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, ParkingLot, ParkingSpot, Booking
from sqlalchemy import func, case
from datetime import datetime, timezone, timedelta
from decimal import Decimal


class AdminStatsParking(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        current_user = db.session.scalar(db.select(User).where(User.id == user_id))
        
        if not current_user or not current_user.is_admin:
            return {"message": "Admin access required"}, 403
        
        # Total parking lots
        total_lots = db.session.scalar(
            db.select(func.count(ParkingLot.id)).where(ParkingLot.is_deleted == False)
        ) or 0
        
        # Total parking spots
        total_spots = db.session.scalar(
            db.select(func.count(ParkingSpot.id))
            .join(ParkingLot)
            .where(ParkingLot.is_deleted == False)
        ) or 0
        
        # Occupied spots (status 1 or 2)
        occupied_spots = db.session.scalar(
            db.select(func.count(ParkingSpot.id))
            .join(ParkingLot)
            .where(
                ParkingLot.is_deleted == False,
                ParkingSpot.status.in_([1, 2])
            )
        ) or 0
        
        # Available spots
        available_spots = total_spots - occupied_spots
        
        # Occupancy percentage
        occupancy_rate = round((occupied_spots / total_spots * 100), 2) if total_spots > 0 else 0
        
        # Most popular parking lot (by number of bookings)
        most_popular = db.session.execute(
            db.select(
                ParkingLot.name,
                func.count(Booking.id).label('booking_count')
            )
            .join(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)
            .join(Booking, ParkingSpot.id == Booking.spot_id)
            .where(ParkingLot.is_deleted == False)
            .group_by(ParkingLot.id, ParkingLot.name)
            .order_by(func.count(Booking.id).desc())
            .limit(1)
        ).first()
        
        most_popular_lot = {
            "name": most_popular[0] if most_popular else "N/A",
            "bookings": most_popular[1] if most_popular else 0
        }
        
        # Spot utilization by parking lot
        utilization_by_lot = []
        lots = db.session.scalars(
            db.select(ParkingLot).where(ParkingLot.is_deleted == False)
        ).all()
        
        for lot in lots:
            total = len(lot.parking_spots)
            occupied = sum(1 for spot in lot.parking_spots if spot.status in [1, 2])
            utilization_by_lot.append({
                "name": lot.name,
                "total_spots": total,
                "occupied_spots": occupied,
                "utilization_rate": round((occupied / total * 100), 2) if total > 0 else 0
            })
        
        return {
            "total_lots": total_lots,
            "total_spots": total_spots,
            "occupied_spots": occupied_spots,
            "available_spots": available_spots,
            "occupancy_rate": occupancy_rate,
            "most_popular_lot": most_popular_lot,
            "utilization_by_lot": utilization_by_lot
        }, 200


class AdminStatsRevenue(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        current_user = db.session.scalar(db.select(User).where(User.id == user_id))
        
        if not current_user or not current_user.is_admin:
            return {"message": "Admin access required"}, 403
        
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = now - timedelta(days=now.weekday())
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Total revenue (all completed bookings)
        total_revenue = db.session.scalar(
            db.select(func.sum(Booking.cost)).where(
                Booking.status == 3,
                Booking.cost.isnot(None)
            )
        ) or Decimal('0')
        
        # Revenue today
        revenue_today = db.session.scalar(
            db.select(func.sum(Booking.cost)).where(
                Booking.status == 3,
                Booking.cost.isnot(None),
                Booking.end_time >= today_start
            )
        ) or Decimal('0')
        
        # Revenue this week
        revenue_week = db.session.scalar(
            db.select(func.sum(Booking.cost)).where(
                Booking.status == 3,
                Booking.cost.isnot(None),
                Booking.end_time >= week_start
            )
        ) or Decimal('0')
        
        # Revenue this month
        revenue_month = db.session.scalar(
            db.select(func.sum(Booking.cost)).where(
                Booking.status == 3,
                Booking.cost.isnot(None),
                Booking.end_time >= month_start
            )
        ) or Decimal('0')
        
        # Revenue by parking lot
        revenue_by_lot = db.session.execute(
            db.select(
                ParkingLot.name,
                func.sum(Booking.cost).label('revenue')
            )
            .join(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)
            .join(Booking, ParkingSpot.id == Booking.spot_id)
            .where(
                Booking.status == 3,
                Booking.cost.isnot(None),
                ParkingLot.is_deleted == False
            )
            .group_by(ParkingLot.id, ParkingLot.name)
            .order_by(func.sum(Booking.cost).desc())
        ).all()
        
        by_lot = [{"name": row[0], "revenue": float(row[1])} for row in revenue_by_lot]
        
        # Revenue trend (last 7 days)
        trend_data = []
        for i in range(6, -1, -1):
            day_start = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            day_revenue = db.session.scalar(
                db.select(func.sum(Booking.cost)).where(
                    Booking.status == 3,
                    Booking.cost.isnot(None),
                    Booking.end_time >= day_start,
                    Booking.end_time < day_end
                )
            ) or Decimal('0')
            
            trend_data.append({
                "date": day_start.strftime('%Y-%m-%d'),
                "revenue": float(day_revenue)
            })
        
        # Average revenue per booking
        total_bookings = db.session.scalar(
            db.select(func.count(Booking.id)).where(
                Booking.status == 3,
                Booking.cost.isnot(None)
            )
        ) or 0
        
        avg_revenue = float(total_revenue / total_bookings) if total_bookings > 0 else 0
        
        return {
            "total_revenue": float(total_revenue),
            "today": float(revenue_today),
            "this_week": float(revenue_week),
            "this_month": float(revenue_month),
            "by_parking_lot": by_lot,
            "trend": trend_data,
            "average_per_booking": round(avg_revenue, 2)
        }, 200


class AdminStatsBookings(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        current_user = db.session.scalar(db.select(User).where(User.id == user_id))
        
        if not current_user or not current_user.is_admin:
            return {"message": "Admin access required"}, 403
        
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = now - timedelta(days=now.weekday())
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Total bookings
        total_bookings = db.session.scalar(
            db.select(func.count(Booking.id))
        ) or 0
        
        # Active bookings (reserved or occupied)
        active_bookings = db.session.scalar(
            db.select(func.count(Booking.id)).where(
                Booking.status.in_([1, 2])
            )
        ) or 0
        
        # Bookings today
        bookings_today = db.session.scalar(
            db.select(func.count(Booking.id)).where(
                Booking.booking_time >= today_start
            )
        ) or 0
        
        # Bookings this week
        bookings_week = db.session.scalar(
            db.select(func.count(Booking.id)).where(
                Booking.booking_time >= week_start
            )
        ) or 0
        
        # Bookings this month
        bookings_month = db.session.scalar(
            db.select(func.count(Booking.id)).where(
                Booking.booking_time >= month_start
            )
        ) or 0
        
        # Booking status breakdown
        status_breakdown = db.session.execute(
            db.select(
                Booking.status,
                func.count(Booking.id).label('count')
            )
            .group_by(Booking.status)
        ).all()
        
        status_map = {0: "Cancelled", 1: "Reserved", 2: "Occupied", 3: "Released"}
        breakdown = [
            {
                "status": status_map.get(row[0], "Unknown"),
                "count": row[1]
            }
            for row in status_breakdown
        ]
        
        # Average parking duration (only for completed bookings)
        completed_bookings = db.session.scalars(
            db.select(Booking).where(
                Booking.status == 3,
                Booking.start_time.isnot(None),
                Booking.end_time.isnot(None)
            )
        ).all()
        
        total_duration = 0
        for booking in completed_bookings:
            start = booking.start_time
            end = booking.end_time
            
            if start.tzinfo is None:
                start = start.replace(tzinfo=timezone.utc)
            if end.tzinfo is None:
                end = end.replace(tzinfo=timezone.utc)
            
            duration_hours = (end - start).total_seconds() / 3600
            total_duration += duration_hours
        
        avg_duration = round(total_duration / len(completed_bookings), 2) if completed_bookings else 0
        
        # Bookings per day (last 7 days)
        daily_bookings = []
        for i in range(6, -1, -1):
            day_start = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            count = db.session.scalar(
                db.select(func.count(Booking.id)).where(
                    Booking.booking_time >= day_start,
                    Booking.booking_time < day_end
                )
            ) or 0
            
            daily_bookings.append({
                "date": day_start.strftime('%Y-%m-%d'),
                "count": count
            })
        
        # Peak hours (bookings by hour of day)
        peak_hours_data = db.session.execute(
            db.select(
                func.extract('hour', Booking.booking_time).label('hour'),
                func.count(Booking.id).label('count')
            )
            .group_by(func.extract('hour', Booking.booking_time))
            .order_by(func.extract('hour', Booking.booking_time))
        ).all()
        
        peak_hours = [
            {
                "hour": int(row[0]),
                "count": row[1]
            }
            for row in peak_hours_data
        ]
        
        return {
            "total_bookings": total_bookings,
            "active_bookings": active_bookings,
            "today": bookings_today,
            "this_week": bookings_week,
            "this_month": bookings_month,
            "status_breakdown": breakdown,
            "average_duration_hours": avg_duration,
            "daily_trend": daily_bookings,
            "peak_hours": peak_hours
        }, 200


class AdminStatsUsers(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        current_user = db.session.scalar(db.select(User).where(User.id == user_id))
        
        if not current_user or not current_user.is_admin:
            return {"message": "Admin access required"}, 403
        
        now = datetime.now(timezone.utc)
        week_start = now - timedelta(days=now.weekday())
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Total registered users
        total_users = db.session.scalar(
            db.select(func.count(User.id)).where(User.is_deleted == False)
        ) or 0
        
        # Active users (users with at least one booking)
        active_users = db.session.scalar(
            db.select(func.count(func.distinct(Booking.user_id)))
        ) or 0
        
        # New users this week
        new_users_week = db.session.scalar(
            db.select(func.count(User.id)).where(
                User.created_at >= week_start,
                User.is_deleted == False
            )
        ) or 0
        
        # New users this month
        new_users_month = db.session.scalar(
            db.select(func.count(User.id)).where(
                User.created_at >= month_start,
                User.is_deleted == False
            )
        ) or 0
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "new_this_week": new_users_week,
            "new_this_month": new_users_month
        }, 200


class UserStats(Resource):
    @jwt_required()
    def get(self):
        user_id = int(get_jwt_identity())
        
        # Total bookings made
        total_bookings = db.session.scalar(
            db.select(func.count(Booking.id)).where(Booking.user_id == user_id)
        ) or 0
        
        # Total amount spent
        total_spent = db.session.scalar(
            db.select(func.sum(Booking.cost)).where(
                Booking.user_id == user_id,
                Booking.cost.isnot(None)
            )
        ) or Decimal('0')
        
        # Most visited parking lot
        most_visited = db.session.execute(
            db.select(
                ParkingLot.name,
                func.count(Booking.id).label('visit_count')
            )
            .join(ParkingSpot, ParkingLot.id == ParkingSpot.lot_id)
            .join(Booking, ParkingSpot.id == Booking.spot_id)
            .where(Booking.user_id == user_id)
            .group_by(ParkingLot.id, ParkingLot.name)
            .order_by(func.count(Booking.id).desc())
            .limit(1)
        ).first()
        
        most_visited_lot = {
            "name": most_visited[0] if most_visited else "N/A",
            "visits": most_visited[1] if most_visited else 0
        }
        
        # Average parking duration
        completed_bookings = db.session.scalars(
            db.select(Booking).where(
                Booking.user_id == user_id,
                Booking.status == 3,
                Booking.start_time.isnot(None),
                Booking.end_time.isnot(None)
            )
        ).all()
        
        total_duration = 0
        for booking in completed_bookings:
            start = booking.start_time
            end = booking.end_time
            
            if start.tzinfo is None:
                start = start.replace(tzinfo=timezone.utc)
            if end.tzinfo is None:
                end = end.replace(tzinfo=timezone.utc)
            
            duration_hours = (end - start).total_seconds() / 3600
            total_duration += duration_hours
        
        avg_duration = round(total_duration / len(completed_bookings), 2) if completed_bookings else 0
        
        # Spending over time (last 30 days)
        now = datetime.now(timezone.utc)
        spending_trend = []
        
        for i in range(29, -1, -1):
            day_start = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            day_spending = db.session.scalar(
                db.select(func.sum(Booking.cost)).where(
                    Booking.user_id == user_id,
                    Booking.cost.isnot(None),
                    Booking.end_time >= day_start,
                    Booking.end_time < day_end
                )
            ) or Decimal('0')
            
            spending_trend.append({
                "date": day_start.strftime('%Y-%m-%d'),
                "amount": float(day_spending)
            })
        
        # Bookings per month (last 6 months)
        monthly_bookings = []
        for i in range(5, -1, -1):
            month_start = (now.replace(day=1) - timedelta(days=i*30)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if i > 0:
                month_end = (now.replace(day=1) - timedelta(days=(i-1)*30)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            else:
                month_end = now
            
            count = db.session.scalar(
                db.select(func.count(Booking.id)).where(
                    Booking.user_id == user_id,
                    Booking.booking_time >= month_start,
                    Booking.booking_time < month_end
                )
            ) or 0
            
            monthly_bookings.append({
                "month": month_start.strftime('%b %Y'),
                "count": count
            })
        
        return {
            "total_bookings": total_bookings,
            "total_spent": float(total_spent),
            "most_visited_lot": most_visited_lot,
            "average_duration_hours": avg_duration,
            "spending_trend": spending_trend,
            "monthly_bookings": monthly_bookings
        }, 200
