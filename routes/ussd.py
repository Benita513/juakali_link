from flask import Blueprint, request
import logging

ussd_bp = Blueprint('juakali_ussd', __name__)


@ussd_bp.route('', methods=['POST'])
def ussd_callback():
    """
    Africa's Talking USSD Callback
    Handles USSD menu flow
    """

    session_id = request.values.get("sessionId")
    service_code = request.values.get("serviceCode")
    phone_number = request.values.get("phoneNumber")
    text = request.values.get("text", "")

    user_input = text.split('*')
    current_level = len(user_input)

    if text == "":
        response = (
            "CON Welcome to JuaKali Link!\n"
            "1. Borrow Tool\n"
            "2. List My Tool\n"
            "3. Return Tool\n"
            "4. My Loans\n"
            "5. Emergency Help\n"
            "0. Exit"
        )

    elif user_input[0] == "1":
        if current_level == 1:
            response = "CON Enter Tool ID to borrow:"
        elif current_level == 2:
            response = "CON Enter borrowing period (days):"
        else:
            response = "END Borrow request received."

    elif user_input[0] == "2":
        if current_level == 1:
            response = "CON Enter tool name:"
        elif current_level == 2:
            response = "CON Enter daily rental rate (KES):"
        elif current_level == 3:
            response = "CON Enter deposit amount (KES):"
        else:
            response = "END Tool listing received."

    elif user_input[0] == "3":
        if current_level == 1:
            response = "CON Enter Loan ID to return:"
        else:
            response = "END Return request received."

    elif user_input[0] == "4":
        response = f"END Fetching loans for {phone_number}..."

    elif user_input[0] == "5":
        response = "END Emergency help request received."

    elif user_input[0] == "0":
        response = "END Thank you for using JuaKali Link."

    else:
        response = "END Invalid option."

    return response

@ussd_bp.route('/test', methods=['GET'])
def test_ussd():
    """Test USSD flow in browser"""
    html = """
    <h1>USSD Test</h1>
    <form method="POST" action="/ussd/test-simulate">
        <label>Phone: <input name="phone" value="0712345678"></label><br>
        <label>Input: <input name="text" placeholder="Enter USSD input"></label><br>
        <button type="submit">Send</button>
    </form>
    """
    return html

@ussd_bp.route('/test-simulate', methods=['POST'])
def test_simulate():
    """Simulate USSD request"""
    phone = request.form.get('phone', '0712345678')
    text = request.form.get('text', '')
    
    # Simulate USSD request
    from flask import Request
    with app.test_request_context('/ussd/callback', method='POST'):
        # Create mock request
        mock_req = {
            'sessionId': 'test_session',
            'serviceCode': '*384*12345#',
            'phoneNumber': phone,
            'text': text
        }
        
        # Call USSD handler
        response = ussd_callback()
        return response