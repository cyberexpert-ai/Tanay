# OSINT WEB

A standalone, mobile-responsive public verification website converted from the supplied Telegram bot project.

## Included
- Public homepage; no visitor login or registration.
- Public IFSC branch lookup using the Razorpay IFSC endpoint.
- Separate password-protected administrator page.
- Flask backend, responsive frontend, health endpoint.
- Render deployment configuration.

## Intentionally excluded
The original bot contains phone-number, Aadhaar, PAN, family, vehicle-owner and Telegram-user lookup integrations. These can expose sensitive personal information, so they are not exposed in this public website. The original Telegram bot, its credentials, and its `.env` file are not copied into this project.

## Local run
```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY='use-a-long-random-secret'
export ADMIN_USERNAME='admin'
export ADMIN_PASSWORD_HASH="$(python -c \"from werkzeug.security import generate_password_hash; print(generate_password_hash('change-this-password'))\")"
python app.py
```
Open `http://localhost:10000`.

## Render deployment
1. Push this folder to a new GitHub repository.
2. Create a Render Web Service from that repository. `render.yaml` supplies build/start/health-check settings.
3. Set `ADMIN_USERNAME` and `ADMIN_PASSWORD_HASH` in Render Environment.
4. Generate the password hash locally or in a trusted Python environment:
   `python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_STRONG_PASSWORD'))"`
5. Keep `COOKIE_SECURE=true` on the HTTPS Render deployment.
6. Deploy. Public website: `/`; admin: `/admin/login`; health: `/health`.

## Notes
- No MongoDB connection is required for this public starter because visitor accounts and user-specific credits are deliberately omitted.
- No visitor searches are persisted by this application.
- The IFSC provider is an external dependency; provider availability and terms may change.
- Use HTTPS and rotate the admin password if it is ever exposed.
