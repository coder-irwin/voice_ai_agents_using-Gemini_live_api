from flask import Flask, request, jsonify
from flask_cors import CORS
from biomarker_tool import analyze_audio_biomarkers
from calendar_tool import book_meeting, check_availability
from tasks_tool import add_task, list_tasks
from sql_tool import get_database_schema, execute_sql_query
from firebase_tool import save_mental_state, get_mental_state_history, get_mental_state_context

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

# ── Mental State Firebase Endpoints ──

@app.route('/api/save_mental_state', methods=['POST'])
def handle_save_mental_state():
    """Save a confirmed or rejected mental state record to Firestore."""
    data = request.json
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "user_id is required."}), 400
    
    state_data = {
        "predicted_state": data.get("predicted_state", "unknown"),
        "user_confirmed": data.get("user_confirmed", False),
        "mean_zcr": data.get("mean_zcr", 0.0),
        "rms_variance": data.get("rms_variance", 0.0),
        "voice_energy_level": data.get("voice_energy_level", "medium"),
        "suggestions": data.get("suggestions", []),
    }
    
    print(f"\n🧠 [API REQUEST] Saving mental state for user '{user_id}': {state_data['predicted_state']} "
          f"(confirmed: {state_data['user_confirmed']})")
    result = save_mental_state(user_id=user_id, state_data=state_data)
    print(f"✅ [API RESPONSE] {result}")
    return jsonify(result)

@app.route('/api/get_mental_state_history', methods=['POST'])
def handle_get_mental_state_history():
    """Fetch recent mental state history for a user."""
    data = request.json
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({"success": False, "history": [], "message": "user_id is required."}), 400
    
    limit = data.get("limit", 10)
    print(f"\n📋 [API REQUEST] Fetching mental state history for user '{user_id}' (limit: {limit})")
    history = get_mental_state_history(user_id=user_id, limit=limit)
    print(f"✅ [API RESPONSE] Found {len(history)} records")
    return jsonify({"success": True, "history": history})

@app.route('/api/get_mental_state_context', methods=['POST'])
def handle_get_mental_state_context():
    """Get a context summary string for LLM prompt injection."""
    data = request.json
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({"success": False, "context": ""}), 400
    
    print(f"\n🧠 [API REQUEST] Building mental state context for user '{user_id}'")
    context = get_mental_state_context(user_id=user_id)
    print(f"✅ [API RESPONSE] Context built ({len(context)} chars)")
    return jsonify({"success": True, "context": context})

if __name__ == '__main__':
    print("🚀 Local API Bridge running on http://127.0.0.1:5000")
    app.run(port=5000)