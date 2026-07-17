from flask import Flask, request, jsonify
from flask_cors import CORS
from biomarker_tool import analyze_audio_biomarkers
from calendar_tool import book_meeting, check_availability
from tasks_tool import add_task, list_tasks
from sql_tool import get_database_schema, execute_sql_query

app = Flask(__name__)
CORS(app)

@app.route('/api/book_meeting', methods=['POST'])
def handle_booking():
    data = request.json
    print(f"\n🔔 [API REQUEST] Booking {data.get('title')} at {data.get('date_time')}")
    result = book_meeting(date_time_iso=data.get('date_time'), name=data.get('guest_email'))
    print(f"✅ [API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/check_availability', methods=['POST'])
def handle_availability():
    data = request.json
    print(f"\n📅 [API REQUEST] Checking availability for {data.get('date')}")
    result = check_availability(date_iso=data.get('date'))
    print(f"✅ [API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/add_task', methods=['POST'])
def handle_add_task():
    data = request.json
    print(f"\n📝 [API REQUEST] Adding task: {data.get('title')}")
    result = add_task(title=data.get('title'), notes=data.get('notes', ''))
    print(f"✅ [API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/list_tasks', methods=['POST'])
def handle_list_tasks():
    print("\n📋 [API REQUEST] Listing tasks")
    result = list_tasks()
    print(f"✅ [API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/get_schema', methods=['POST'])
def handle_get_schema():
    print("\n📊 [API REQUEST] Fetching Database Schema")
    result = get_database_schema()
    print(f"✅ [API RESPONSE] {result}")
    return jsonify({"result": result})

@app.route('/api/execute_sql', methods=['POST'])
def handle_execute_sql():
    data = request.json
    print(f"\n🧠 [API REQUEST] Executing SQL: {data.get('query')}")
    result = execute_sql_query(query=data.get('query'))
    print(f"✅ [API RESPONSE] {result}")
    # Returning the raw JSON string result
    return jsonify({"result": result})

@app.route('/api/analyze_audio', methods=['POST'])
def handle_analyze_audio():
    data = request.json
    result = analyze_audio_biomarkers(base64_audio=data.get('audio_base64'))
    return jsonify(result)

if __name__ == '__main__':
    print("🚀 Local API Bridge running on http://127.0.0.1:5000")
    app.run(port=5000)