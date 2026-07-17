"""
backend/meeting_history.py
--------------------------
Handles all persistence and retrieval logic for meeting summaries.
Stores data in data/meeting_history.json as a lightweight local store.

Public API
----------
save_meeting(data)        -> dict   Save a meeting and return stored record
get_meetings_today()      -> list
get_meetings_tomorrow()   -> list
get_meetings_this_week()  -> list
search_meetings(query)    -> list
get_all_meetings()        -> list
"""

import json
import os
import uuid
from datetime import datetime, date, timedelta


# ---------------------------------------------------------------------------
# Storage path (relative to project root — always resolved at runtime)
# ---------------------------------------------------------------------------
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATA_DIR = os.path.join(_BASE_DIR, "data")
_HISTORY_FILE = os.path.join(_DATA_DIR, "meeting_history.json")


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _ensure_store() -> None:
    """Create the data directory and history file if they don't exist."""
    os.makedirs(_DATA_DIR, exist_ok=True)
    if not os.path.exists(_HISTORY_FILE):
        with open(_HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)


def _load() -> list:
    """Load and return all meeting records from disk."""
    _ensure_store()
    try:
        with open(_HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def _save(records: list) -> None:
    """Persist the full list of meeting records to disk."""
    _ensure_store()
    with open(_HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)


def _parse_date(date_str: str) -> date | None:
    """Safely parse an ISO date string (YYYY-MM-DD) into a date object."""
    try:
        return datetime.strptime(date_str[:10], "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def _week_range() -> tuple[date, date]:
    """Return (monday, sunday) for the current ISO week."""
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)
    return monday, sunday


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def save_meeting(data: dict) -> dict:
    """
    Save a meeting summary to local history.

    Expected keys in `data`:
        title       (str)  — meeting title
        date        (str)  — ISO date YYYY-MM-DD
        start_time  (str)  — HH:MM
        end_time    (str)  — HH:MM  (optional, inferred if missing)
        duration    (int)  — minutes (default 30)
        attendees   (list) — list of attendee names/emails
        location    (str)  — optional
        description (str)  — optional

    Returns the stored record with its generated id and created_at fields.
    """
    records = _load()

    # Infer end_time from start_time + duration when not provided
    start_time = data.get("start_time", "")
    duration = int(data.get("duration", 30))
    end_time = data.get("end_time", "")
    if start_time and not end_time:
        try:
            start_dt = datetime.strptime(start_time, "%H:%M")
            end_dt = start_dt + timedelta(minutes=duration)
            end_time = end_dt.strftime("%H:%M")
        except ValueError:
            end_time = ""

    record = {
        "id": str(uuid.uuid4()),
        "title": data.get("title", "Meeting"),
        "date": data.get("date", date.today().isoformat()),
        "start_time": start_time,
        "end_time": end_time,
        "duration": duration,
        "attendees": data.get("attendees", []),
        "location": data.get("location", ""),
        "description": data.get("description", ""),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    records.append(record)
    _save(records)
    return record


def get_all_meetings() -> list:
    """Return every stored meeting, ordered by date then start_time."""
    records = _load()
    return sorted(records, key=lambda r: (r.get("date", ""), r.get("start_time", "")))


def get_meetings_today() -> list:
    """Return meetings scheduled for today."""
    today_str = date.today().isoformat()
    return [r for r in _load() if r.get("date", "") == today_str]


def get_meetings_tomorrow() -> list:
    """Return meetings scheduled for tomorrow."""
    tomorrow_str = (date.today() + timedelta(days=1)).isoformat()
    return [r for r in _load() if r.get("date", "") == tomorrow_str]


def get_meetings_this_week() -> list:
    """Return meetings falling within the current Mon–Sun week."""
    monday, sunday = _week_range()
    results = []
    for r in _load():
        meeting_date = _parse_date(r.get("date", ""))
        if meeting_date and monday <= meeting_date <= sunday:
            results.append(r)
    return sorted(results, key=lambda r: (r.get("date", ""), r.get("start_time", "")))


def search_meetings(query: str) -> list:
    """
    Simple full-text search over title, attendees, location, and description.
    Case-insensitive substring match.
    """
    q = query.lower().strip()
    results = []
    for r in _load():
        haystack = " ".join([
            r.get("title", ""),
            " ".join(r.get("attendees", [])),
            r.get("location", ""),
            r.get("description", ""),
        ]).lower()
        if q in haystack:
            results.append(r)
    return results
