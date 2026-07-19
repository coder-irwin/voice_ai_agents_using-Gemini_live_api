import os
import unittest
from unittest.mock import MagicMock, patch

import calendar_tool


class BookingEmailTests(unittest.TestCase):
    def test_book_meeting_sends_email_with_details(self):
        fake_service = MagicMock()
        fake_insert = fake_service.events().insert
        fake_insert.return_value.execute.return_value = {"htmlLink": "https://calendar.example/123"}

        with patch.object(calendar_tool, "get_calendar_service", return_value=fake_service), \
             patch.object(calendar_tool, "send_booking_email") as mock_send_email:
            result = calendar_tool.book_meeting(
                date_time_iso="2026-07-18T10:00:00+05:30",
                name="alex@example.com",
                title="Product Review"
            )

        self.assertIn("Success", result)
        mock_send_email.assert_called_once()
        args, kwargs = mock_send_email.call_args
        self.assertEqual(kwargs["guest_email"], "alex@example.com")
        self.assertEqual(kwargs["title"], "Product Review")
        self.assertEqual(kwargs["start_time"], "2026-07-18T10:00:00+05:30")
        self.assertEqual(kwargs["end_time"], "2026-07-18T10:30:00+05:30")

    def test_delete_meeting_finds_matching_event_and_deletes_it(self):
        fake_service = MagicMock()
        fake_service.events().list.return_value.execute.return_value = {
            "items": [{"id": "evt-123", "summary": "Product Review", "start": {"dateTime": "2026-07-18T10:00:00+05:30"}}]
        }
        fake_service.events().delete.return_value.execute.return_value = None

        with patch.object(calendar_tool, "get_calendar_service", return_value=fake_service):
            result = calendar_tool.delete_meeting(
                title="Product Review",
                date_time_iso="2026-07-18T10:00:00+05:30"
            )

        self.assertIn("Success", result)
        fake_service.events().delete.assert_called_once_with(
            calendarId=os.getenv("HOST_CALENDAR_ID", "primary"),
            eventId="evt-123"
        )


if __name__ == "__main__":
    unittest.main()
