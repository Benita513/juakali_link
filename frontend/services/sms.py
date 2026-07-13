"""
JuaKali Link - SMS Notification Service
"""

import os
import requests

class SMSService:
    """Africa's Talking SMS Service"""
    
    def __init__(self):
        self.api_key = os.environ.get('AT_API_KEY', '')
        self.username = os.environ.get('AT_USERNAME', 'sandbox')
        self.sender_id = os.environ.get('AT_SMS_SENDER_ID', 'JUAKALI')
        self.base_url = 'https://api.sandbox.africastalking.com/version1'
        
        if os.environ.get('AT_ENVIRONMENT') == 'production':
            self.base_url = 'https://api.africastalking.com/version1'
    
    def send_sms(self, phone_number, message):
        """
        Send SMS to a single recipient
        """
        # Clean phone number
        phone = phone_number.replace('+', '').replace(' ', '')
        if phone.startswith('0'):
            phone = phone[1:]
        if not phone.startswith('254'):
            phone = '254' + phone[-9:]
        
        url = f'{self.base_url}/messaging'
        headers = {
            'apiKey': self.api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        data = {
            'username': self.username,
            'to': phone,
            'message': message,
            'from': self.sender_id
        }
        
        try:
            response = requests.post(url, headers=headers, data=data)
            response.raise_for_status()
            result = response.json()
            return result
        except Exception as e:
            print(f"❌ SMS error: {e}")
            return {'error': str(e)}
    
    def send_bulk_sms(self, phone_numbers, message):
        """
        Send SMS to multiple recipients
        """
        # Clean phone numbers
        cleaned_numbers = []
        for phone in phone_numbers:
            phone = phone.replace('+', '').replace(' ', '')
            if phone.startswith('0'):
                phone = phone[1:]
            if not phone.startswith('254'):
                phone = '254' + phone[-9:]
            cleaned_numbers.append(phone)
        
        url = f'{self.base_url}/messaging'
        headers = {
            'apiKey': self.api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        data = {
            'username': self.username,
            'to': ','.join(cleaned_numbers),
            'message': message,
            'from': self.sender_id
        }
        
        try:
            response = requests.post(url, headers=headers, data=data)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ Bulk SMS error: {e}")
            return {'error': str(e)}

# Global instance
sms = SMSService()
