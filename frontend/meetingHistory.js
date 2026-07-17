/**
 * frontend/meetingHistory.js
 * --------------------------
 * Client-side helpers for querying, formatting, and detecting
 * meeting-history voice requests.
 *
 * All network calls hit the local Python API bridge (port 5000).
 */

const MEETING_API_BASE = 'http://127.0.0.1:5000';

// ---------------------------------------------------------------------------
// Schedule-query intent detection
// ---------------------------------------------------------------------------

/**
 * Keyword patterns that signal the user is asking about their schedule.
 * Returns { range: 'today'|'tomorrow'|'week'|'all' } or null.
 *
 * @param {string} text — raw transcript text from Gemini inputTranscription
 * @returns {{ range: string } | null}
 */
function detectScheduleIntent(text) {
    if (!text || typeof text !== 'string') return null;
    const t = text.toLowerCase().trim();

    // Order matters: more-specific patterns first
    const patterns = [
        { re: /\btoday\b|\bright now\b|\bcurrent(ly)?\b.*meeting/,            range: 'today'    },
        { re: /\btomorrow\b/,                                                  range: 'tomorrow' },
        { re: /\bthis week\b|\bweek\b|\bcoming days\b/,                       range: 'week'     },
        { re: /\bmy schedule\b|\ball meetings\b|\bupcoming meetings?\b/,       range: 'all'      },
        { re: /\bdo i have (any|a) meeting|\bany(thing)? (on|scheduled|planned)/, range: 'week' },
        { re: /\bwhat('?s| is) (on |my )?(friday|monday|tuesday|wednesday|thursday|saturday|sunday)/, range: 'week' },
    ];

    // Only trigger when the utterance is clearly a schedule query, not a booking
    const bookingSignals = /\bbook\b|\bschedule\b|\bset up\b|\bcreate\b|\badd\b|\bnew meeting\b/;
    if (bookingSignals.test(t)) return null;

    for (const { re, range } of patterns) {
        if (re.test(t)) return { range };
    }
    return null;
}


// ---------------------------------------------------------------------------
// Network queries
// ---------------------------------------------------------------------------

/**
 * Fetch meetings from the local API bridge.
 *
 * @param {'today'|'tomorrow'|'week'|'all'} range
 * @returns {Promise<Array>} Array of meeting objects
 */
async function queryMeetings(range = 'all') {
    try {
        const res = await fetch(`${MEETING_API_BASE}/api/get_meetings?range=${range}`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        return data.meetings || [];
    } catch (err) {
        console.error('[meetingHistory] queryMeetings error:', err);
        return [];
    }
}

/**
 * POST new meeting metadata to the local API bridge for persistence.
 *
 * @param {Object} meetingData
 * @returns {Promise<Object|null>} Stored meeting record or null on error
 */
async function saveMeeting(meetingData) {
    try {
        const res = await fetch(`${MEETING_API_BASE}/api/save_meeting`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(meetingData),
        });
        const data = await res.json();
        return data.success ? data.meeting : null;
    } catch (err) {
        console.error('[meetingHistory] saveMeeting error:', err);
        return null;
    }
}


// ---------------------------------------------------------------------------
// Natural-language formatter
// ---------------------------------------------------------------------------

/**
 * Converts an array of meeting objects into a concise spoken summary.
 *
 * @param {Array}  meetings
 * @param {string} range    — 'today' | 'tomorrow' | 'week' | 'all'
 * @returns {string}        — human-friendly speech text
 */
function formatMeetingsForSpeech(meetings, range) {
    const label = {
        today:    'today',
        tomorrow: 'tomorrow',
        week:     'this week',
        all:      'on your calendar',
    }[range] || 'scheduled';

    if (!meetings || meetings.length === 0) {
        return `You don't have any meetings scheduled ${label}.`;
    }

    if (meetings.length === 1) {
        const m = meetings[0];
        const time = _formatTime(m.start_time);
        const attendees = _formatAttendees(m.attendees);
        return `You have one meeting ${label}: ${m.title}${attendees ? ` with ${attendees}` : ''} at ${time}.`;
    }

    // Group by date for multi-day ranges
    const grouped = {};
    for (const m of meetings) {
        const key = m.date || 'Unknown date';
        if (!grouped[key]) grouped[key] = [];
        grouped[key].push(m);
    }

    const dateKeys = Object.keys(grouped).sort();
    const count = meetings.length;
    let speech = `You have ${count} meeting${count !== 1 ? 's' : ''} ${label}. `;

    for (const dateKey of dateKeys) {
        const dayMeetings = grouped[dateKey];
        const dayLabel = _friendlyDate(dateKey);
        speech += `${dayLabel}: `;
        speech += dayMeetings.map(m => {
            const time = _formatTime(m.start_time);
            const attendees = _formatAttendees(m.attendees);
            return `${m.title}${attendees ? ` with ${attendees}` : ''} at ${time}`;
        }).join(', ');
        speech += '. ';
    }

    return speech.trim();
}

/**
 * Build a structured summary card text shown after a successful booking.
 * This is sent back to Gemini so it can speak the summary naturally.
 *
 * @param {Object} meta — the `meta` field returned by /api/book_meeting
 * @returns {string}
 */
function buildBookingSummaryPrompt(meta) {
    const { title, date, start_time, end_time, duration, attendees } = meta;
    const time = _formatTime(start_time);
    const endTime = _formatTime(end_time);
    const attendeeStr = attendees && attendees.length
        ? attendees.join(', ')
        : 'No external attendees';
    const friendlyDate = _friendlyDate(date);

    return (
        `I've successfully scheduled your meeting. Here's a quick summary: ` +
        `Title: ${title}. ` +
        `Date: ${friendlyDate}. ` +
        `Time: ${time} to ${endTime}. ` +
        `Duration: ${duration} minutes. ` +
        `Attendee: ${attendeeStr}.`
    );
}


// ---------------------------------------------------------------------------
// Private date/time helpers
// ---------------------------------------------------------------------------

function _formatTime(timeStr) {
    if (!timeStr) return 'an unspecified time';
    try {
        const [h, m] = timeStr.split(':').map(Number);
        const period = h >= 12 ? 'PM' : 'AM';
        const h12 = h % 12 || 12;
        return m === 0 ? `${h12} ${period}` : `${h12}:${String(m).padStart(2, '0')} ${period}`;
    } catch {
        return timeStr;
    }
}

function _formatAttendees(attendees) {
    if (!attendees || attendees.length === 0) return '';
    return attendees.join(' and ');
}

function _friendlyDate(isoDate) {
    if (!isoDate) return 'an unspecified date';
    try {
        const today     = _localDateStr(new Date());
        const tomorrow  = _localDateStr(new Date(Date.now() + 86400000));

        if (isoDate === today)    return 'Today';
        if (isoDate === tomorrow) return 'Tomorrow';

        const d = new Date(isoDate + 'T00:00:00');
        return d.toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' });
    } catch {
        return isoDate;
    }
}

function _localDateStr(d) {
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${y}-${m}-${day}`;
}


// ---------------------------------------------------------------------------
// Window-scoped exports
// ---------------------------------------------------------------------------

window.MeetingHistory = {
    detectScheduleIntent,
    queryMeetings,
    saveMeeting,
    formatMeetingsForSpeech,
    buildBookingSummaryPrompt,
};
