# routes/mpesa.py - NEW FILE
from flask import Blueprint, request, jsonify
import requests
import base64
from datetime import datetime
import os

mpesa_bp = Blueprint('mpesa', __name__)

class MpesaClient:
    def __init__(self):
        self.consumer_key = os.getenv('MPESA_CONSUMER_KEY')
        self.consumer_secret = os.getenv('MPESA_CONSUMER_SECRET')
        self.passkey = os.getenv('MPESA_PASSKEY')
        self.shortcode = os.getenv('MPESA_SHORTCODE')
        self.base_url = 'https://sandbox.safaricom.co.ke'  # Change to live later
        
    def get_access_token(self):
        """Get OAuth token from Safaricom"""
        url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
        credentials = f"{self.consumer_key}:{self.consumer_secret}"
        encoded = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded}'
        }
        
        response = requests.get(url, headers=headers)
        return response.json().get('access_token')
    
    def stk_push(self, phone_number, amount, account_ref, transaction_desc):
        """
        Initiate STK Push (M-Pesa prompt)
        """
        access_token = self.get_access_token()
        url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
        
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password = base64.b64encode(
            f"{self.shortcode}{self.passkey}{timestamp}".encode()
        ).decode()
        
        payload = {
            'BusinessShortCode': self.shortcode,
            'Password': password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': amount,
            'PartyA': phone_number,
            'PartyB': self.shortcode,
            'PhoneNumber': phone_number,
            'CallBackURL': 'https://your-domain.com/api/mpesa/callback',
            'AccountReference': account_ref,
            'TransactionDesc': transaction_desc
        }
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(url, json=payload, headers=headers)
        return response.json()

mpesa_client = MpesaClient()

@mpesa_bp.route('/mpesa/initiate', methods=['POST'])
def initiate_payment():
    """Initiate M-Pesa payment for tool deposit"""
    data = request.json
    phone = data.get('phone_number')
    amount = data.get('amount')
    loan_id = data.get('loan_id')
    
    result = mpesa_client.stk_push(
        phone_number=phone,
        amount=amount,
        account_ref=f'JL{loan_id}',
        transaction_desc=f'Tool deposit for Loan #{loan_id}'
    )
    
    return jsonify(result)

@mpesa_bp.route('/mpesa/callback', methods=['POST'])
def mpesa_callback():
    """
    M-Pesa callback URL
    Safaricom will POST here after payment
    """
    data = request.json
    # Process payment result
    # Update loan status
    # Send SMS notification
    return jsonify({'ResultCode': 0, 'ResultDesc': 'Success'})