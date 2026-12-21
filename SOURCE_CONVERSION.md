# Source conversion notes

Inspected the supplied archive: `main.py`, `tracker.py`, `README.md`, `requirements.txt`, and `.env` key names. The source is a Kurigram/Pyrogram Telegram bot backed by MongoDB. It implements phone, Aadhaar, PAN, family, vehicle, Telegram-ID and IFSC lookups, Telegram channel gating, user credits, referrals and premium controls.

This web conversion deliberately does not expose private-person lookup endpoints. Only public IFSC branch metadata is enabled. Telegram-specific membership, broadcasts, user registration, credits and referral features are omitted because the requested website has no visitor account system. The source `.env` values and Telegram credentials were not copied.
