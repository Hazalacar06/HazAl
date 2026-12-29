# HazAI

HazAI is a Turkish-language AI learning guide built with Flask and SQLite.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m flask --app app run
```

The SQLite schema, including the user and password-reset tables, is initialized when the app starts. Generate and set a persistent secret before using accounts beyond local development:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
export HAZAI_SECRET_KEY="paste-the-generated-value-here"
```

For production, also set `HAZAI_COOKIE_SECURE=true` and serve the app over HTTPS. If no `HAZAI_SECRET_KEY` is set, the app generates a temporary key at startup, so sessions will expire when it restarts.

## Password reset email

Password reset emails are sent only when an SMTP service is configured. Set `HAZAI_SMTP_HOST`, `HAZAI_SMTP_PORT` (default `587`), and `HAZAI_SMTP_FROM`. If authentication is required, set `HAZAI_SMTP_USERNAME` and `HAZAI_SMTP_PASSWORD`; STARTTLS is enabled by default and can be controlled with `HAZAI_SMTP_USE_TLS`.

Without SMTP configuration, the reset page reports that email delivery is unavailable instead of claiming a message was sent.

## Tests

```bash
python -m unittest discover -s tests
```
