# auth_server.py - one-time OAuth helper for NovaVoice
import os
from flask import Flask, request, session
from google_auth_oauthlib.flow import Flow
from dotenv import load_dotenv

load_dotenv()

# Allow HTTP traffic for local localhost testing only
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

SCOPES = ['https://www.googleapis.com/auth/calendar.events']
REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/callback")

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")  # signs the session cookie

# Build the client config from your .env file
client_config = {
    "web": {
        "client_id": os.getenv("GOOGLE_CLIENT_ID"),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
    }
}


def make_flow(**kwargs):
    return Flow.from_client_config(
        client_config, scopes=SCOPES, redirect_uri=REDIRECT_URI, **kwargs
    )


@app.route('/')
def index():
    flow = make_flow()
    # access_type='offline' asks Google for a refresh token, so calendar
    # calls keep working after the 1-hour access token expires.
    auth_url, state = flow.authorization_url(prompt='consent', access_type='offline')
    # Remember what the callback (a brand-new request) will need
    session['oauth_state'] = state
    session['code_verifier'] = flow.code_verifier
    return f'<h2>NovaVoice</h2><a href="{auth_url}">Click here to Authorize Google Calendar</a>'


@app.route('/auth/callback')
def callback():
    if request.args.get('error'):
        return f"Google returned an error: {request.args['error']}", 400
    if request.args.get('state') != session.get('oauth_state'):
        return "State mismatch. Open http://localhost:8000 again and use the newest link.", 400

    flow = make_flow(
        state=session['oauth_state'],
        code_verifier=session['code_verifier'],  # same PKCE verifier as before
        autogenerate_code_verifier=False,
    )
    try:
        flow.fetch_token(authorization_response=request.url)
    except Exception as e:  # e.g. invalid_grant: code already used or expired
        return f"Token exchange failed: {e}. Open http://localhost:8000 and authorize again.", 400

    with open('token.json', 'w') as f:
        f.write(flow.credentials.to_json())
    session.clear()
    return "✅ Success! token.json has been saved. You can close this window and stop the terminal script."


if __name__ == '__main__':
    print("🚀 Starting local auth server...")
    print("👉 Open http://localhost:8000 in your browser to log in.")
    app.run(host='127.0.0.1', port=8000)
