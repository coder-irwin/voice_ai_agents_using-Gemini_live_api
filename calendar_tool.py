import os
import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()


def get_calendar_service():
    if not os.path.exists('token.json'):
        raise Exception("Calendar is not authenticated. Missing token.json.")
    creds = Credentials.from_authorized_user_file(
        'token.json',
        ['https://www.googleapis.com/auth/calendar.events']
    )
    return build('calendar', 'v3', credentials=creds)


def _parse_iso(date_str: str) -> datetime.datetime:
    """Cross-platform robust ISO datetime parser (handles Z suffix and offset variants)."""
    try:
        return datetime.datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except ValueError:
        clean = date_str.split('.')[0].split('+')[0]
        if len(clean) > 10:
            return datetime.datetime.strptime(clean[:19], "%Y-%m-%dT%H:%M:%S")
        return datetime.datetime.strptime(clean[:10], "%Y-%m-%d")


def check_availability(date_iso: str) -> str:
    """Checks Google Calendar for busy slots on a specific date."""
    try:
        service = get_calendar_service()
        dt = _parse_iso(date_iso)

        start_of_day = dt.replace(hour=0, minute=0, second=0).isoformat()
        end_of_day = dt.replace(hour=23, minute=59, second=59).isoformat()

        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")
        events_result = service.events().list(
            calendarId=calendar_id,
            timeMin=start_of_day,
            timeMax=end_of_day,
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        events = events_result.get('items', [])
        if not events:
            return f"The calendar is completely free on {dt.strftime('%Y-%m-%d')}."

        busy_times = []
        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            end = event['end'].get('dateTime', event['end'].get('date'))
            summary = event.get('summary', 'Busy')
            busy_times.append(f"- Blocked from {start} to {end} ({summary})")

        return f"Existing events on {dt.strftime('%Y-%m-%d')}:\n" + "\n".join(busy_times)

    except Exception as e:
        print(f"❌ CALENDAR ERROR: {e}")
        return f"Failed to check availability: {str(e)}"


def book_meeting(date_time_iso: str, name: str = "User", title: str = "Meeting") -> dict:
    """
    Creates a 30-minute Google Calendar event.

    Returns a dict with:
        message   (str)  — human-readable result for Gemini
        success   (bool) — whether the booking succeeded
        meta      (dict) — structured data for meeting_history.save_meeting()
    """
    try:
        service = get_calendar_service()
        start_time = _parse_iso(date_time_iso)
        end_time = start_time + datetime.timedelta(minutes=30)
        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")

        event_title = title if title != "Meeting" else f'NovaVoice Demo: {name}'

        event = {
            'summary': event_title,
            'description': 'Automated booking created via Gemini Live AI Calling Assistant.',
            'start': {'dateTime': start_time.isoformat()},
            'end': {'dateTime': end_time.isoformat()},
        }

        event_result = service.events().insert(calendarId=calendar_id, body=event).execute()
        print(f"✅ REAL CALENDAR BOOKING SUCCESS: {event_result.get('htmlLink')}")

        # Return structured metadata alongside the human-readable message
        return {
            "message": f"Success! Meeting booked on Google Calendar for {name}.",
            "success": True,
            "meta": {
                "title": event_title,
                "date": start_time.strftime("%Y-%m-%d"),
                "start_time": start_time.strftime("%H:%M"),
                "end_time": end_time.strftime("%H:%M"),
                "duration": 30,
                "attendees": [name] if name and name != "User" else [],
                "location": "",
                "description": "Automated booking created via Gemini Live AI Calling Assistant.",
            }
        }

    except Exception as e:
        print(f"❌ CALENDAR ERROR: {e}")
        return {
            "message": f"Failed to book meeting: {str(e)}",
            "success": False,
            "meta": {}
        }