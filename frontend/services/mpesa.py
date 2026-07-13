"""
JuaKali Link - M-Pesa Integration Service
"""

import requests
import base64
import json
from datetime import datetime
from flask import current_app
import os

class MpesaService:
    """M-Pesa Daraja API Service"""
    
    def __init__(self):
        self.consumer_key = os.environ.get('MPESA_CONSUMER_KEY', '')
        self.consumer_secret = os.environ.get('MPESA_CONSUMER_SECRET', '')
        self.passkey = os.environ.get('MPESA_PASSKEY', '')
        self.shortcode = os.environ.get('MPESA_SHORTCODE', '174379')
        self.environment = os.environ.get('MPESA_ENVIRONMENT', 'sandbox')
        
        # Set base URL based on environment
        if self.environment == 'production':
            self.base_url = 'https://api.safaricom.co.ke'
        else:
            self.base_url = 'https://sandbox.safaricom.co.ke'
    
    def get_access_token(self):
        """Get OAuth access token"""
        auth = base64.b64encode(
            f"{self.consumer_key}:{self.consumer_secret}".encode()
        ).decode()
        
        headers = {
            'Authorization': f'Basic {auth}'
        }
        
        try:
            response = requests.get(
                f'{self.base_url}/oauth/v1/generate?grant_type=client_credentials',
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            return data.get('access_token')
        except Exception as e:
            print(f"❌ M-Pesa token error: {e}")
            return None
    
    def stk_push(self, phone_number, amount, account_reference, transaction_desc):
        """
        Initiate STK Push (Lipa Na M-Pesa Online)
        """
        token = self.get_access_token()
        if not token:
            return {'error': 'Failed to get access token'}
        
        # Format phone number (remove leading 0 or +254)
        phone = phone_number.replace('+', '').replace(' ', '')
        if phone.startswith('0'):
            phone = phone[1:]
        if not phone.startswith('254'):
            phone = '254' + phone[-9:]
        
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password = base64.b64encode(
            f"{self.shortcode}{self.passkey}{timestamp}".encode()
        ).decode()
        
        payload = {
            'BusinessShortCode': self.shortcode,
            'Password': password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': str(amount),
            'PartyA': phone,
            'PartyB': self.shortcode,
            'PhoneNumber': phone,
            'CallBackURL': os.environ.get('MPESA_CALLBACK_URL', 'https://your-domain.com/api/mpesa/callback'),
            'AccountReference': account_reference[:12],
            'TransactionDesc': transaction_desc[:30]
        }
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(
                f'{self.base_url}/mpesa/stkpush/v1/processrequest',
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ M-Pesa STK push error: {e}")
            return {'error': str(e)}
    
    def query_status(self, checkout_request_id):
        """Query STK Push transaction status"""
        token = self.get_access_token()
        if not token:
            return {'error': 'Failed to get access token'}
        
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password = base64.b64encode(
            f"{self.shortcode}{self.passkey}{timestamp}".encode()
        ).decode()
        
        payload = {
            'BusinessShortCode': self.shortcode,
            'Password': password,
            'Timestamp': timestamp,
            'CheckoutRequestID': checkout_request_id
        }
        
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(
                f'{self.base_url}/mpesa/stkpushquery/v1/query',
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ M-Pesa query error: {e}")
            return {'error': str(e)}

# Global instance
mpesa = MpesaService()
