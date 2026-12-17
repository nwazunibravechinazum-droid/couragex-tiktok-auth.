
import os
import secrets
import requests

from flask import Flask, redirect, request, session

app = Flask(__name__)

app.secret_key = os.environ["FLASK_SECRET_KEY"]

CLIENT_KEY = os.environ["TIKTOK_CLIENT_KEY"]
CLIENT_SECRET = os.environ["TIKTOK_CLIENT_SECRET"]
REDIRECT_URI = os.environ["TIKTOK_REDIRECT_URI"]


@app.route("/")
def home():
    return "CourageX TikTok server is online! 🚀"


@app.route("/login")
def login():
    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state

    from urllib.parse import urlencode

    params = {
        "client_key": CLIENT_KEY,
        "scope": "user.info.basic,video.upload",
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "state": state
    }

    url = (
        "https://www.tiktok.com/v2/auth/authorize/"
        + "?" + urlencode(params)
    )

    return redirect(url)


@app.route("/callback")
def callback():
    code = request.args.get("code")
    state = request.args.get("state")

    if not code or state != session.pop("oauth_state", None):
        return "Authorization failed. Please try again.", 400

    response = requests.post(
        "https://open.tiktokapis.com/v2/oauth/token/",
        data={
            "client_key": CLIENT_KEY,
            "client_secret": CLIENT_SECRET,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": REDIRECT_URI
        },
        headers={
            "Content-Type": "application/x-www-form-urlencoded"
        },
        timeout=30
    )

    result = response.json()

    if response.status_code != 200 or "access_token" not in result:
        return "TikTok token exchange failed.", 400

    return "CourageX: TikTok authorization successful! Token storage is not configured yet."


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
  
