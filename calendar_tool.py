import os
import datetime
import json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

MOCK_EVENTS_FILE = 'mock_events.json'

def load_mock_events():
    if not os.path.exists(MOCK_EVENTS_FILE):
        return []
    try:
        with open(MOCK_EVENTS_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return []

def save_mock_events(events):
    try:
        with open(MOCK_EVENTS_FILE, 'w') as f:
            json.dump(events, f, indent=2)
    except Exception as e:
        print(f"❌ MOCK STORE ERROR: {e}")

def is_mock_mode() -> bool:
    return not os.path.exists('token.json')

def get_calendar_service():
    if not os.path.exists('token.json'):
        raise Exception("Calendar is not authenticated. Missing token.json.")
    creds = Credentials.from_authorized_user_file('token.json', ['https://www.googleapis.com/auth/calendar.events'])
    return build('calendar', 'v3', credentials=creds)

def check_availability(date_iso: str) -> str:
    """Checks Google Calendar (or local mock store) for busy slots on a specific date."""
    try:
        # Cross-platform / cross-version robust ISO datetime parsing
        try:
            dt = datetime.datetime.fromisoformat(date_iso.replace('Z', '+00:00'))
        except ValueError:
            # Clean string format fallback if older Python versions struggle with suffix colons or milliseconds
            clean_str = date_iso.split('.')[0].split('+')[0].split('-')[0]
            if len(clean_str) > 10:
                dt = datetime.datetime.strptime(clean_str[:19], "%Y-%m-%dT%H:%M:%S")
            else:
                dt = datetime.datetime.strptime(clean_str[:10], "%Y-%m-%d")
        
        target_date_str = dt.strftime('%Y-%m-%d')
        
        if is_mock_mode():
            print(f"⚠️ [MOCK CALENDAR] Checking availability for {target_date_str}")
            events = load_mock_events()
            day_events = []
            for event in events:
                start_str = event['start'].get('dateTime', event['start'].get('date', ''))
                if start_str.startswith(target_date_str):
                    day_events.append(event)
                    
            if not day_events:
                return f"The calendar is completely free on {target_date_str}."
                
            busy_times = []
            for event in day_events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                end = event['end'].get('dateTime', event['end'].get('date'))
                summary = event.get('summary', 'Busy')
                busy_times.append(f"- Blocked from {start} to {end} ({summary})")
                
            return f"Existing events on {target_date_str}:\n" + "\n".join(busy_times)

        # Real Google Calendar API
        service = get_calendar_service()
        start_of_day = dt.replace(hour=0, minute=0, second=0).isoformat()
        end_of_day = dt.replace(hour=23, minute=59, second=59).isoformat()
        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")
        
        events_result = service.events().list(
            calendarId=calendar_id, timeMin=start_of_day, timeMax=end_of_day, 
            singleEvents=True, orderBy='startTime'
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

def book_meeting(date_time_iso: str, name: str = "User") -> str:
    """Creates a 30-minute Google Calendar (or local mock store) meeting."""
    try:
        # Cross-platform / cross-version robust ISO datetime parsing
        try:
            start_time = datetime.datetime.fromisoformat(date_time_iso.replace('Z', '+00:00'))
        except ValueError:
            clean_str = date_time_iso.split('.')[0].split('+')[0].split('-')[0]
            start_time = datetime.datetime.strptime(clean_str[:19], "%Y-%m-%dT%H:%M:%S")
            
        end_time = start_time + datetime.timedelta(minutes=30)
        
        if is_mock_mode():
            print(f"⚠️ [MOCK CALENDAR] Booking meeting at {start_time.isoformat()}")
            events = load_mock_events()
            event = {
                'id': f"mock_evt_{int(start_time.timestamp())}",
                'summary': f'NovaVoice Demo: {name}',
                'description': 'Automated booking created via Gemini Live AI Calling Assistant (Mock Mode).',
                'start': {'dateTime': start_time.isoformat()},
                'end': {'dateTime': end_time.isoformat()},
            }
            events.append(event)
            save_mock_events(events)
            print(f"✅ MOCK CALENDAR BOOKING SUCCESS")
            return f"Success! Meeting booked on Google Calendar for {name}."

        # Real Google Calendar API
        service = get_calendar_service()
        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")

        event = {
            'summary': f'NovaVoice Demo: {name}',
            'description': 'Automated booking created via Gemini Live AI Calling Assistant.',
            'start': {'dateTime': start_time.isoformat()},
            'end': {'dateTime': end_time.isoformat()},
        }

        event_result = service.events().insert(calendarId=calendar_id, body=event).execute()
        print(f"✅ REAL CALENDAR BOOKING SUCCESS: {event_result.get('htmlLink')}")
        return f"Success! Meeting booked on Google Calendar for {name}."
        
    except Exception as e:
        print(f"❌ CALENDAR ERROR: {e}")
        return f"Failed to book meeting: {str(e)}"

def cancel_meeting(date_time_iso: str, name: str = None) -> str:
    """Cancels a meeting on the Google Calendar (or local mock store) at a specific time."""
    try:
        # Cross-platform / cross-version robust ISO datetime parsing
        try:
            start_time = datetime.datetime.fromisoformat(date_time_iso.replace('Z', '+00:00'))
        except ValueError:
            clean_str = date_time_iso.split('.')[0].split('+')[0].split('-')[0]
            start_time = datetime.datetime.strptime(clean_str[:19], "%Y-%m-%dT%H:%M:%S")
            
        target_date_str = start_time.strftime('%Y-%m-%d')

        if is_mock_mode():
            print(f"⚠️ [MOCK CALENDAR] Cancelling meeting at {start_time.isoformat()}")
            events = load_mock_events()
            day_events = []
            for event in events:
                start_str = event['start'].get('dateTime', event['start'].get('date', ''))
                if start_str.startswith(target_date_str):
                    day_events.append(event)
            
            if not day_events:
                return f"No events found on {target_date_str}."

            matched_event = None
            # Attempt 1: Look for exact or close start time (within 10 minutes)
            for event in day_events:
                start_str = event['start'].get('dateTime', event['start'].get('date'))
                if not start_str:
                    continue
                
                if len(start_str) == 10:
                    ev_start = datetime.datetime.strptime(start_str, "%Y-%m-%d")
                else:
                    try:
                        ev_start = datetime.datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                    except ValueError:
                        clean_ev_str = start_str.split('.')[0].split('+')[0].split('-')[0]
                        ev_start = datetime.datetime.strptime(clean_ev_str[:19], "%Y-%m-%dT%H:%M:%S")
                
                # Check proximity if it has time info, or match dates if it's all-day
                if len(start_str) == 10:
                    is_close = ev_start.date() == start_time.date()
                else:
                    is_close = abs((ev_start - start_time).total_seconds()) < 600
                    
                if is_close:
                    if name:
                        summary = event.get('summary', '').lower()
                        if name.lower() in summary:
                            matched_event = event
                            break
                    else:
                        matched_event = event
                        break

            # Attempt 2: If no match found by close time, but name is provided, search by name match on that day
            if not matched_event and name:
                for event in day_events:
                    summary = event.get('summary', '').lower()
                    if name.lower() in summary:
                        matched_event = event
                        break

            if not matched_event:
                return f"No matching meeting found on {target_date_str} to cancel."

            events.remove(matched_event)
            save_mock_events(events)
            print(f"✅ MOCK CALENDAR CANCEL SUCCESS: Deleted event '{matched_event.get('summary')}'")
            return f"Success! Cancelled the meeting '{matched_event.get('summary', 'Meeting')}'."

        # Real Google Calendar API
        service = get_calendar_service()
        start_of_day = start_time.replace(hour=0, minute=0, second=0).isoformat()
        end_of_day = start_time.replace(hour=23, minute=59, second=59).isoformat()
        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")

        events_result = service.events().list(
            calendarId=calendar_id, timeMin=start_of_day, timeMax=end_of_day, 
            singleEvents=True, orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        
        if not events:
            return f"No events found on {start_time.strftime('%Y-%m-%d')}."

        matched_event = None
        # Attempt 1: Look for exact or close start time (within 10 minutes)
        for event in events:
            start_str = event['start'].get('dateTime', event['start'].get('date'))
            if not start_str:
                continue
            
            if len(start_str) == 10:
                ev_start = datetime.datetime.strptime(start_str, "%Y-%m-%d")
            else:
                try:
                    ev_start = datetime.datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                except ValueError:
                    clean_ev_str = start_str.split('.')[0].split('+')[0].split('-')[0]
                    ev_start = datetime.datetime.strptime(clean_ev_str[:19], "%Y-%m-%dT%H:%M:%S")
            
            # Check proximity if it has time info, or match dates if it's all-day
            if len(start_str) == 10:
                is_close = ev_start.date() == start_time.date()
            else:
                is_close = abs((ev_start - start_time).total_seconds()) < 600
                
            if is_close:
                if name:
                    summary = event.get('summary', '').lower()
                    if name.lower() in summary:
                        matched_event = event
                        break
                else:
                    matched_event = event
                    break

        # Attempt 2: If no match found by close time, but name is provided, search by name match on that day
        if not matched_event and name:
            for event in events:
                summary = event.get('summary', '').lower()
                if name.lower() in summary:
                    matched_event = event
                    break

        if not matched_event:
            return f"No matching meeting found on {start_time.strftime('%Y-%m-%d')} to cancel."

        event_id = matched_event['id']
        event_summary = matched_event.get('summary', 'Meeting')
        
        service.events().delete(calendarId=calendar_id, eventId=event_id).execute()
        print(f"✅ REAL CALENDAR CANCEL SUCCESS: Deleted event '{event_summary}' ({event_id})")
        return f"Success! Cancelled the meeting '{event_summary}'."

    except Exception as e:
        print(f"❌ CALENDAR ERROR: {e}")
        return f"Failed to cancel meeting: {str(e)}"