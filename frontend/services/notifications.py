"""
JuaKali Link - Notification Service
Handles all notifications (SMS, email, in-app)
"""

from services.sms import sms
from models import Notification, User
from database import db
from datetime import datetime

class NotificationService:
    """Centralized notification service"""
    
    @staticmethod
    def send_exchange_request_notification(exchange):
        """Notify owner about new exchange request"""
        owner = User.query.get(exchange.tool_owner_id)
        borrower = User.query.get(exchange.borrower_id)
        tool = exchange.tool
        
        if not owner:
            return
        
        # SMS notification
        message = f"JuaKali Link: {borrower.full_name} requested your {tool.name} for {exchange.start_date.strftime('%d/%m')} to {exchange.end_date.strftime('%d/%m')}. Total: Ksh {exchange.total_amount}. Reply with CODE to accept."
        sms.send_sms(owner.phone_number, message)
        
        # In-app notification
        notif = Notification(
            user_id=owner.id,
            type='exchange_request',
            title=f"New request for {tool.name}",
            message=f"{borrower.full_name} wants to borrow your {tool.name} for {exchange.total_amount}",
            data={
                'exchange_id': exchange.id,
                'borrower_id': borrower.id,
                'tool_id': tool.id
            }
        )
        db.session.add(notif)
        db.session.commit()
    
    @staticmethod
    def send_exchange_accepted_notification(exchange):
        """Notify borrower that request was accepted"""
        borrower = User.query.get(exchange.borrower_id)
        tool = exchange.tool
        
        if not borrower:
            return
        
        message = f"JuaKali Link: Your request for {tool.name} has been ACCEPTED. Please arrange to pick up the tool from {tool.location}."
        sms.send_sms(borrower.phone_number, message)
        
        notif = Notification(
            user_id=borrower.id,
            type='exchange_accepted',
            title=f"Request accepted: {tool.name}",
            message=f"Your request has been accepted. Pickup location: {tool.location}",
            data={'exchange_id': exchange.id}
        )
        db.session.add(notif)
        db.session.commit()
    
    @staticmethod
    def send_exchange_completed_notification(exchange):
        """Notify both parties about completed exchange"""
        borrower = User.query.get(exchange.borrower_id)
        owner = User.query.get(exchange.tool_owner_id)
        tool = exchange.tool
        
        # Notify borrower
        if borrower:
            msg = f"JuaKali Link: Exchange for {tool.name} completed successfully. Please rate your experience."
            sms.send_sms(borrower.phone_number, msg)
        
        # Notify owner
        if owner:
            msg = f"JuaKali Link: {borrower.full_name} returned your {tool.name}. Thank you for using JuaKali Link!"
            sms.send_sms(owner.phone_number, msg)
    
    @staticmethod
    def send_emergency_notification(emergency):
        """Notify nearby artisans about emergency"""
        # Get nearby users (simplified)
        nearby_users = User.query.filter_by(is_active=True).limit(10).all()
        
        message = f"íº¨ JuaKali Link Emergency: {emergency.description[:100]}. Location: {emergency.location}. Priority: {emergency.priority.upper()}. Please help if you can!"
        
        for user in nearby_users:
            sms.send_sms(user.phone_number, message)
        
        # In-app notifications
        for user in nearby_users:
            notif = Notification(
                user_id=user.id,
                type='emergency',
                title=f"íº¨ Emergency: Tool needed",
                message=emergency.description[:200],
                data={'emergency_id': emergency.id}
            )
            db.session.add(notif)
        db.session.commit()
    
    @staticmethod
    def send_rating_notification(exchange, rating):
        """Notify user about new rating"""
        # Determine who is being rated
        # If rater is borrower, rate the owner, and vice versa
        # This needs to be handled in the rating route
        pass

notification = NotificationService()
