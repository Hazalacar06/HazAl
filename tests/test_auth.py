import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from app import create_app, get_db
from werkzeug.security import check_password_hash


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": str(Path(self.temp_dir.name) / "auth.db"),
                "SECRET_KEY": "test-key-not-used-outside-tests",
                "AUTH_LOGIN_MAX_ATTEMPTS": 3,
                "AUTH_LOGIN_WINDOW_SECONDS": 900,
                "SMTP_HOST": "",
                "SMTP_FROM": "",
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def csrf_token(self, response):
        match = re.search(
            r'name="csrf_token" value="([^"]+)"',
            response.get_data(as_text=True),
        )
        self.assertIsNotNone(match)
        return match.group(1)

    def register(self, email="ada@example.com", password="secure-passphrase-2026"):
        page = self.client.get("/kayit")
        return self.client.post(
            "/kayit",
            data={
                "csrf_token": self.csrf_token(page),
                "first_name": "Ada",
                "last_name": "Yılmaz",
                "email": email,
                "password": password,
                "password_confirmation": password,
            },
        )

    def login(self, email="ada@example.com", password="secure-passphrase-2026"):
        page = self.client.get("/giris")
        return self.client.post(
            "/giris",
            data={
                "csrf_token": self.csrf_token(page),
                "email": email,
                "password": password,
            },
        )

    def test_primary_and_auth_pages_render_with_shared_navigation(self):
        for path in (
            "/",
            "/icerikler",
            "/ekle",
            "/hakkinda",
            "/giris",
            "/kayit",
            "/sifremi-unuttum",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn("site-navigation", response.get_data(as_text=True))

        invalid_reset = self.client.get("/sifre-yenile")
        self.assertEqual(invalid_reset.status_code, 400)

    def test_registration_hashes_password_and_rejects_duplicate_email(self):
        response = self.register()
        self.assertEqual(response.status_code, 302)
        self.assertIn("/giris", response.headers["Location"])

        with self.app.app_context():
            user = get_db().execute(
                "SELECT email, password_hash FROM users"
            ).fetchone()
        self.assertEqual(user["email"], "ada@example.com")
        self.assertNotEqual(user["password_hash"], "secure-passphrase-2026")
        self.assertTrue(
            check_password_hash(user["password_hash"], "secure-passphrase-2026")
        )

        response = self.register(email="ADA@example.com")
        self.assertEqual(response.status_code, 400)
        self.assertIn("hesap oluşturulamıyor", response.get_data(as_text=True))

    def test_registration_requires_csrf_and_valid_password(self):
        response = self.client.post(
            "/kayit",
            data={
                "first_name": "Ada",
                "last_name": "Yılmaz",
                "email": "ada@example.com",
                "password": "short",
                "password_confirmation": "short",
            },
        )
        self.assertEqual(response.status_code, 400)

        page = self.client.get("/kayit")
        response = self.client.post(
            "/kayit",
            data={
                "csrf_token": self.csrf_token(page),
                "first_name": "Ada",
                "last_name": "Yılmaz",
                "email": "ada@example.com",
                "password": "short",
                "password_confirmation": "short",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("en az 12 karakter", response.get_data(as_text=True))

    def test_login_profile_update_logout_and_protected_routes(self):
        self.register()
        response = self.client.get("/profil")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/giris", response.headers["Location"])
        self.assertEqual(self.client.get("/hesap").status_code, 302)

        self.assertEqual(self.login().status_code, 302)
        profile = self.client.get("/profil")
        self.assertEqual(profile.status_code, 200)
        self.assertIn("Ada Yılmaz", profile.get_data(as_text=True))

        updated = self.client.post(
            "/hesap",
            data={
                "csrf_token": self.csrf_token(profile),
                "first_name": "Ada",
                "last_name": "Lovelace",
                "email": "ada.new@example.com",
            },
        )
        self.assertEqual(updated.status_code, 302)
        self.assertIn("/hesap", updated.headers["Location"])
        self.assertIn("Ada Lovelace", self.client.get("/profil").get_data(as_text=True))

        page = self.client.get("/profil")
        logged_out = self.client.post(
            "/cikis", data={"csrf_token": self.csrf_token(page)}
        )
        self.assertEqual(logged_out.status_code, 302)
        protected = self.client.get("/profil")
        self.assertEqual(protected.status_code, 302)
        self.assertIn("/giris", protected.headers["Location"])

    def test_wrong_password_is_generic_and_rate_limited(self):
        self.register()
        for _ in range(3):
            response = self.login(password="incorrect-password")
            self.assertEqual(response.status_code, 401)
            self.assertIn("E-posta veya şifre hatalı", response.get_data(as_text=True))

        response = self.login(password="incorrect-password")
        self.assertEqual(response.status_code, 429)

    def test_password_reset_requires_smtp_and_works_when_delivery_is_configured(self):
        page = self.client.get("/sifremi-unuttum")
        unavailable = self.client.post(
            "/sifremi-unuttum",
            data={
                "csrf_token": self.csrf_token(page),
                "email": "ada@example.com",
            },
        )
        self.assertEqual(unavailable.status_code, 503)
        self.assertIn("yapılandırılmamış", unavailable.get_data(as_text=True))

        self.register()
        self.app.config.update(
            SMTP_HOST="smtp.example.test",
            SMTP_PORT="587",
            SMTP_FROM="no-reply@example.test",
            SMTP_USERNAME="smtp-user",
            SMTP_PASSWORD="smtp-password",
            SMTP_USE_TLS=False,
        )
        page = self.client.get("/sifremi-unuttum")
        insecure = self.client.post(
            "/sifremi-unuttum",
            data={
                "csrf_token": self.csrf_token(page),
                "email": "ada@example.com",
            },
        )
        self.assertEqual(insecure.status_code, 503)

        self.app.config.update(
            SMTP_USE_TLS=True,
        )
        page = self.client.get("/sifremi-unuttum")
        with patch("app.send_password_reset_email") as send_email:
            requested = self.client.post(
                "/sifremi-unuttum",
                data={
                    "csrf_token": self.csrf_token(page),
                    "email": "ada@example.com",
                },
            )
        self.assertEqual(requested.status_code, 200)
        send_email.assert_called_once()

        reset_url = send_email.call_args.args[1]
        token = parse_qs(urlsplit(reset_url).query)["token"][0]
        reset_page = self.client.get(f"/sifre-yenile?token={token}")
        self.assertEqual(reset_page.status_code, 200)
        changed = self.client.post(
            f"/sifre-yenile?token={token}",
            data={
                "csrf_token": self.csrf_token(reset_page),
                "password": "another-secure-passphrase-2026",
                "password_confirmation": "another-secure-passphrase-2026",
            },
        )
        self.assertEqual(changed.status_code, 302)
        self.assertEqual(self.login(password="another-secure-passphrase-2026").status_code, 302)
        self.assertEqual(self.client.get(f"/sifre-yenile?token={token}").status_code, 400)


if __name__ == "__main__":
    unittest.main()
