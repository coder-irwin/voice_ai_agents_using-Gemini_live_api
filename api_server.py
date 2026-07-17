from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Force UTF-8 stdout/stderr for Windows consoles to support emoji prints
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Make the backend package importable when running from the project root
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from calendar_tool import book_meeting, check_availability
from backend.meeting_history import (
    save_meeting,
    get_all_meetings,
    get_meetings_today,
    get_meetings_tomorrow,
    get_meetings_this_week,
    search_meetings,
)

app = Flask(__name__)
CORS(app)


# ---------------------------------------------------------------------------
# Existing calendar endpoints (unchanged behaviour)
# ---------------------------------------------------------------------------

@app.route('/api/book_meeting', methods=['POST'])
def handle_booking():
    data = request.json
    print(f"\n🔔 [API REQUEST] Booking {data.get('title')} at {data.get('date_time')}")
    result = book_meeting(
        date_time_iso=data.get('date_time'),
        name=data.get('guest_email'),
        title=data.get('title', 'Meeting'),
    )
    print(f"✅ [API RESPONSE] {result}")
    return jsonify({"result": result.get("message", str(result)), "meta": result})


@app.route('/api/check_availability', methods=['POST'])
def handle_availability():
    data = request.json
    print(f"\n📅 [API REQUEST] Checking availability for {data.get('date')}")
    result = check_availability(date_iso=data.get('date'))
    print(f"✅ [API RESPONSE] {result}")
    return jsonify({"result": result})


# ---------------------------------------------------------------------------
# Feature 1: Meeting History endpoints
# ---------------------------------------------------------------------------

@app.route('/api/save_meeting', methods=['POST'])
def handle_save_meeting():
    """
    Persist a meeting record after a successful booking.
    Called by the frontend immediately after book_meeting succeeds.

    Expected JSON body keys: title, date, start_time, duration,
                             attendees, location, description
    """
    data = request.json or {}
    print(f"\n💾 [API REQUEST] Saving meeting: {data.get('title')}")
    try:
        record = save_meeting(data)
        print(f"✅ [MEETING SAVED] id={record['id']}")
        return jsonify({"success": True, "meeting": record})
    except Exception as e:
        print(f"❌ [SAVE ERROR] {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/get_meetings', methods=['GET', 'POST'])
def handle_get_meetings():
    """
    Retrieve stored meetings.

    Query params / JSON payload:
        range — today | tomorrow | week | all (default: all)
        q     — optional keyword search
    """
    if request.method == 'POST':
        payload = request.json or {}
        range_param = payload.get('range', 'all').lower()
        query_param = payload.get('q', '').strip()
    else:
        range_param = request.args.get('range', 'all').lower()
        query_param = request.args.get('q', '').strip()

    print(f"\n🗓️  [API REQUEST] Get meetings — range={range_param}, q='{query_param}'")

    try:
        if query_param:
            meetings = search_meetings(query_param)
        elif range_param == 'today':
            meetings = get_meetings_today()
        elif range_param == 'tomorrow':
            meetings = get_meetings_tomorrow()
        elif range_param == 'week':
            meetings = get_meetings_this_week()
        else:
            meetings = get_all_meetings()

        print(f"✅ [MEETINGS] Returning {len(meetings)} record(s)")
        return jsonify({"meetings": meetings, "count": len(meetings)})
    except Exception as e:
        print(f"❌ [FETCH ERROR] {e}")
        return jsonify({"meetings": [], "count": 0, "error": str(e)}), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    print("🚀 Local API Bridge running on http://127.0.0.1:5000")
    print("   Endpoints: /api/book_meeting, /api/check_availability")
    print("   New:       /api/save_meeting, /api/get_meetings")
    app.run(port=5000)