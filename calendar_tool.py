import os
import datetime
import smtplib
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

def get_calendar_service():
    if not os.path.exists('token.json'):
        raise Exception("Calendar is not authenticated. Missing token.json.")
    creds = Credentials.from_authorized_user_file('token.json', ['https://www.googleapis.com/auth/calendar.events'])
    return build('calendar', 'v3', credentials=creds)

def parse_iso_datetime(dt_str: str) -> datetime.datetime:
    """Parses ISO 8601 strings into datetime objects robustly, preserving/recovering timezone info."""
    try:
        return datetime.datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
    except ValueError:
        pass
    
    clean_str = dt_str
    tz_suffix = ""
    if '+' in clean_str:
        parts = clean_str.split('+', 1)
        clean_str = parts[0]
        tz_suffix = '+' + parts[1]
    elif '-' in clean_str and 'T' in clean_str:
        idx = clean_str.rfind('-')
        if idx > clean_str.find('T'):
            clean_str, tz_suffix = clean_str[:idx], clean_str[idx:]
        
    if '.' in clean_str:
        clean_str = clean_str.split('.', 1)[0]
        
    try:
        dt = datetime.datetime.strptime(clean_str, "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        try:
            dt = datetime.datetime.strptime(clean_str, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Could not parse datetime string: {dt_str}")
            
    if tz_suffix:
        try:
            dt = datetime.datetime.fromisoformat(f"{dt.isoformat()}{tz_suffix}")
        except ValueError:
            pass
            
    return dt

def check_availability(date_iso: str) -> str:
    """Checks Google Calendar for busy slots on a specific date."""
    try:
        service = get_calendar_service()
        
        dt = parse_iso_datetime(date_iso)
        
        # If naive, make timezone-aware using system local timezone
        if dt.tzinfo is None:
            dt = dt.astimezone()
            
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
        print(f"[CALENDAR ERROR] {e}")
        return f"Failed to check availability: {str(e)}"

def send_booking_email(guest_email: str, title: str, start_time: str, end_time: str) -> None:
    """Sends a notification email to the host after a meeting is booked."""
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    host_email = os.getenv("HOST_EMAIL")

    if not all([smtp_host, smtp_user, smtp_password, host_email]):
        print("[EMAIL] SMTP configuration missing; skipping email notification.")
        return

    msg = EmailMessage()
    msg['Subject'] = f"New meeting booked: {title}"
    msg['From'] = smtp_user
    msg['To'] = host_email
    msg.set_content(
        f"A new meeting was scheduled successfully.\n\n"
        f"Title: {title}\n"
        f"Guest Email: {guest_email}\n"
        f"Start: {start_time}\n"
        f"End: {end_time}\n"
    )

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)


def book_meeting(date_time_iso: str, name: str = "User", title: str = None) -> str:
    """Creates a 30-minute Google Calendar meeting and emails the host with the details."""
    try:
        service = get_calendar_service()
        
        start_time = parse_iso_datetime(date_time_iso)
        
        # If naive, make timezone-aware using system local timezone
        if start_time.tzinfo is None:
            start_time = start_time.astimezone()
            
        end_time = start_time + datetime.timedelta(minutes=30)
        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")

        event_title = title if title else f"NovaVoice Demo: {name}"

        event = {
            'summary': event_title,
            'description': f'Automated booking created via Gemini Live AI Calling Assistant for {name}.',
            'start': {'dateTime': start_time.isoformat()},
            'end': {'dateTime': end_time.isoformat()},
        }

        event_result = service.events().insert(calendarId=calendar_id, body=event).execute()
        print(f"[CALENDAR SUCCESS] Real calendar booking success: {event_result.get('htmlLink')}")

        send_booking_email(
            guest_email=name,
            title=event_title,
            start_time=start_time.isoformat(),
            end_time=end_time.isoformat()
        )
        return f"Success! Meeting booked on Google Calendar for {name}."
        
    except Exception as e:
        print(f"[CALENDAR ERROR] {e}")
        return f"Failed to book meeting: {str(e)}"

def update_meeting(original_title: str, original_date_time: str, new_title: str = None, new_date_time: str = None, new_guest_email: str = None) -> str:
    """Updates an existing Google Calendar meeting matching the original_title on the day of original_date_time."""
    try:
        service = get_calendar_service()
        
        # 1. Parse original date/time to find the day to search
        orig_dt = parse_iso_datetime(original_date_time)
        if orig_dt.tzinfo is None:
            orig_dt = orig_dt.astimezone()
            
        start_of_day = orig_dt.replace(hour=0, minute=0, second=0).isoformat()
        end_of_day = orig_dt.replace(hour=23, minute=59, second=59).isoformat()
        
        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")
        
        # 2. List events on that day
        events_result = service.events().list(
            calendarId=calendar_id, timeMin=start_of_day, timeMax=end_of_day, 
            singleEvents=True, orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        
        # 3. Find event by title (case-insensitive partial match)
        target_event = None
        orig_title_lower = original_title.lower().strip()
        
        for event in events:
            summary = event.get('summary', '').lower().strip()
            if orig_title_lower in summary:
                target_event = event
                break
                
        if not target_event:
            return f"Error: No meeting matching '{original_title}' was found on {orig_dt.strftime('%Y-%m-%d')}."
            
        # 4. Apply updates
        updated_fields = []
        if new_title:
            target_event['summary'] = new_title
            updated_fields.append(f"title to '{new_title}'")
            
        if new_date_time:
            new_start_time = parse_iso_datetime(new_date_time)
            if new_start_time.tzinfo is None:
                new_start_time = new_start_time.astimezone()
            new_end_time = new_start_time + datetime.timedelta(minutes=30)
            
            target_event['start'] = {'dateTime': new_start_time.isoformat()}
            target_event['end'] = {'dateTime': new_end_time.isoformat()}
            updated_fields.append(f"time to {new_start_time.strftime('%Y-%m-%d %H:%M')}")
            
        if new_guest_email:
            target_event['description'] = f"Automated booking created via Gemini Live AI Calling Assistant for {new_guest_email}."
            updated_fields.append(f"guest email to {new_guest_email}")
            
        if not updated_fields:
            return "No updates were specified."
            
        # 5. Call Google Calendar update
        updated_event = service.events().update(
            calendarId=calendar_id, 
            eventId=target_event['id'], 
            body=target_event
        ).execute()
        
        print(f"[CALENDAR SUCCESS] Real calendar update success: {updated_event.get('htmlLink')}")
        return "Success! Updated meeting " + ", ".join(updated_fields) + "."
        
    except Exception as e:
        print(f"[CALENDAR ERROR] {e}")
        return f"Failed to update meeting: {str(e)}"


def delete_meeting(title: str, date_time_iso: str) -> str:
    """Deletes an existing Google Calendar meeting matching the title on the day of date_time_iso."""
    try:
        service = get_calendar_service()

        target_dt = parse_iso_datetime(date_time_iso)
        if target_dt.tzinfo is None:
            target_dt = target_dt.astimezone()

        start_of_day = target_dt.replace(hour=0, minute=0, second=0).isoformat()
        end_of_day = target_dt.replace(hour=23, minute=59, second=59).isoformat()

        calendar_id = os.getenv("HOST_CALENDAR_ID", "primary")

        events_result = service.events().list(
            calendarId=calendar_id,
            timeMin=start_of_day,
            timeMax=end_of_day,
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        events = events_result.get('items', [])
        target_event = None
        title_lower = title.lower().strip()

        for event in events:
            summary = event.get('summary', '').lower().strip()
            if title_lower in summary:
                target_event = event
                break

        if not target_event:
            return f"Error: No meeting matching '{title}' was found on {target_dt.strftime('%Y-%m-%d')}."

        service.events().delete(
            calendarId=calendar_id,
            eventId=target_event['id']
        ).execute()

        print(f"[CALENDAR SUCCESS] Real calendar delete success for event: {target_event.get('id')}")
        return f"Success! Deleted meeting '{title}'."

    except Exception as e:
        print(f"[CALENDAR ERROR] {e}")
        return f"Failed to delete meeting: {str(e)}"