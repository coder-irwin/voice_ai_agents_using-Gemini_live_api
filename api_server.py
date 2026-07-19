from flask import Flask, request, jsonify
from flask_cors import CORS
from calendar_tool import book_meeting, check_availability, delete_meeting, update_meeting

app = Flask(__name__)
CORS(app)

@app.route('/api/book_meeting', methods=['POST'])
def handle_booking():
    data = request.json
    print(f"\n[API REQUEST] Booking {data.get('title')} at {data.get('date_time')}")
    result = book_meeting(
        date_time_iso=data.get('date_time'), 
        name=data.get('guest_email'), 
        title=data.get('title')
    )
    print(f"[API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/check_availability', methods=['POST'])
def handle_availability():
    data = request.json
    print(f"\n[API REQUEST] Checking availability for {data.get('date')}")
    result = check_availability(date_iso=data.get('date'))
    print(f"[API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/update_meeting', methods=['POST'])
def handle_update():
    data = request.json
    print(f"\n[API REQUEST] Updating meeting '{data.get('original_title')}' on {data.get('original_date_time')}")
    result = update_meeting(
        original_title=data.get('original_title'),
        original_date_time=data.get('original_date_time'),
        new_title=data.get('new_title'),
        new_date_time=data.get('new_date_time'),
        new_guest_email=data.get('new_guest_email')
    )
    print(f"[API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/delete_meeting', methods=['POST'])
def handle_delete():
    data = request.json
    print(f"\n[API REQUEST] Deleting meeting '{data.get('title')}' on {data.get('date_time')}")
    result = delete_meeting(
        title=data.get('title'),
        date_time_iso=data.get('date_time')
    )
    print(f"[API RESPONSE] {result}")
    return jsonify({"result": result})

if __name__ == '__main__':
    print("Local API Bridge running on http://127.0.0.1:5000")
    app.run(port=5000)