# Clickjacking Demo — SecureBank

A minimal, deliberately vulnerable web app built to demonstrate **Clickjacking**
(UI Redress Attack) for the Web Application Vulnerability assignment.

📹 **Demo video:** [link to Google Drive video here]

---

## What's in this repo

```
clickjacking-demo/
├── vulnerable_app/        # The real, vulnerable "SecureBank" site (Flask)
│   ├── app.py
│   └── templates/
│       ├── login.html
│       └── dashboard.html
└── attacker_site/          # The malicious page that clickjacks it
    └── index.html
```

## The vulnerability

`SecureBank` lets a logged-in user delete their account with a single click
on a **"Delete My Account"** button (`POST /delete_account`), authenticated
purely by session cookie.

The app never sets:
```
X-Frame-Options: DENY
Content-Security-Policy: frame-ancestors 'none'
```

Because of that, **any external website can load `/dashboard` inside an
`<iframe>`**. The attacker's page (`attacker_site/index.html`) does exactly
that: it loads the real dashboard in an iframe with `opacity` set near-zero
(so it's invisible) and positions it precisely over a harmless-looking
"Claim My Prize" button. The iframe sits on top in stacking order, so the
click actually lands on the real, hidden "Delete My Account" button
underneath — not the decoy the victim can see.

The victim believes they clicked a prize button. They actually triggered a
real, state-changing action on a site they were already logged into.

## Running the demo locally

1. **Start the vulnerable app**
   ```bash
   cd vulnerable_app
   pip install flask
   python app.py
   ```
   Runs at `http://127.0.0.1:5000`

2. **Log in** at `http://127.0.0.1:5000` with the pre-filled demo credentials
   (`alice` / `password123`) so a session cookie is set in your browser.

3. **Open the attacker page** — `attacker_site/index.html` — in the **same
   browser** (so the session cookie is sent). You can open it directly as a
   file, or serve it with any static server, e.g.:
   ```bash
   cd attacker_site
   python -m http.server 8000
   ```
   then visit `http://127.0.0.1:8000`.

4. Use the on-screen alignment sliders to line the invisible iframe's real
   button up exactly over the green "Claim My Prize" decoy (this replaces
   what an attacker would normally just hardcode after testing).

5. Click **"Claim My Prize."** You'll actually be submitting the real
   `/delete_account` form on SecureBank — confirmed by the "Account has
   been deleted" response.

## The fix

Add a response header on the vulnerable app so browsers refuse to render it
inside anyone else's frame:

```python
@app.after_request
def set_security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "frame-ancestors 'none'"
    return response
```

This code is already written (commented out) at the bottom of `app.py` —
uncommenting it is enough to break the attack, since the browser will then
refuse to load `/dashboard` inside the attacker's iframe at all.

Other complementary defenses worth mentioning:
- **SameSite cookies** (`SameSite=Lax`/`Strict`) reduce related cross-site
  risks, though they don't fully stop clickjacking on their own.
- **Re-authentication for sensitive actions** (e.g. asking for a password
  before deleting an account) limits the blast radius even if framing
  succeeds.
- **JavaScript frame-busting** (`if (top !== self) top.location = self.location`)
  is an older, weaker mitigation — real header-based protection is preferred.

## Disclaimer

This app is intentionally insecure and built solely for a classroom
demonstration. It must never be deployed publicly or used against real
users or systems outside this controlled, local demo.
