"""
VULNERABLE APP — SecureBank Demo
---------------------------------
This app is DELIBERATELY vulnerable to Clickjacking for a classroom
demonstration. It logs a user in with a session cookie, and exposes a
"Delete Account" action. The vulnerability is that the app never sends
an X-Frame-Options / Content-Security-Policy: frame-ancestors header,
so ANY external site can load this app inside an invisible <iframe>
and trick a logged-in user into clicking the real "Delete Account"
button without realizing it.

DO NOT deploy this code to a real server / real users. Demo only.
"""

from flask import Flask, request, session, redirect, url_for, render_template

app = Flask(__name__)
app.secret_key = "demo-secret-key-not-for-production"

# Fake in-memory "database" of users
USERS = {"alice": "password123"}


@app.route("/")
def index():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    if USERS.get(username) == password:
        session["user"] = username
        return redirect(url_for("dashboard"))
    return render_template("login.html", error="Invalid username or password")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("index"))
    return render_template("dashboard.html", user=session["user"])


@app.route("/delete_account", methods=["POST"])
def delete_account():
    """
    THE VULNERABLE ENDPOINT.

    This performs a real, state-changing, one-click action based purely
    on the session cookie. There is no re-authentication (e.g. password
    confirmation) and — critically — the response to /dashboard never
    sets X-Frame-Options or CSP frame-ancestors, so this whole page
    (button included) can be embedded in an invisible iframe on an
    attacker's site.
    """
    if "user" not in session:
        return "Not logged in", 401

    user = session["user"]
    USERS.pop(user, None)
    session.clear()
    return f"""
    <html><body style="font-family:sans-serif;text-align:center;margin-top:80px;">
    <h1>Account for '{user}' has been deleted.</h1>
    <p><a href="/">Back to login</a></p>
    </body></html>
    """


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# --- Intentionally NOT included (this is the vulnerability) ---
#
# @app.after_request
# def set_security_headers(response):
#     response.headers["X-Frame-Options"] = "DENY"
#     response.headers["Content-Security-Policy"] = "frame-ancestors 'none'"
#     return response
#
# Uncommenting the block above (the standard fix) would stop this app
# from being loaded inside anyone else's iframe.

if __name__ == "__main__":
    app.run(debug=True, port=5000)
