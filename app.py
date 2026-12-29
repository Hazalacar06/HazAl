import hashlib
import hmac
import os
import re
import secrets
import smtplib
import sqlite3
import ssl
import time
from datetime import timedelta
from email.message import EmailMessage
from functools import wraps
from pathlib import Path
from urllib.parse import urlsplit

from flask import (
    Flask,
    current_app,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


PROJECT_ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = PROJECT_ROOT / "schema.sql"
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "data" / "hazal.db"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def create_app(test_config=None):
    app = Flask(__name__)
    environment_secret = os.environ.get("HAZAI_SECRET_KEY")
    app.config.from_mapping(
        DATABASE=str(DEFAULT_DATABASE_PATH),
        SECRET_KEY=environment_secret or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get(
            "HAZAI_COOKIE_SECURE", "false"
        ).casefold() == "true",
        PERMANENT_SESSION_LIFETIME=timedelta(days=14),
        AUTH_LOGIN_MAX_ATTEMPTS=10,
        AUTH_LOGIN_WINDOW_SECONDS=900,
        SMTP_HOST=os.environ.get("HAZAI_SMTP_HOST", ""),
        SMTP_PORT=os.environ.get("HAZAI_SMTP_PORT", "587"),
        SMTP_USERNAME=os.environ.get("HAZAI_SMTP_USERNAME", ""),
        SMTP_PASSWORD=os.environ.get("HAZAI_SMTP_PASSWORD", ""),
        SMTP_FROM=os.environ.get("HAZAI_SMTP_FROM", ""),
        SMTP_USE_TLS=os.environ.get("HAZAI_SMTP_USE_TLS", "true").casefold() == "true",
    )

    if test_config is not None:
        app.config.update(test_config)

    if not environment_secret and test_config is None:
        app.logger.warning(
            "HAZAI_SECRET_KEY is unset; sessions will expire when the app restarts."
        )

    @app.teardown_appcontext
    def close_db(_error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.before_request
    def load_logged_in_user():
        user_id = session.get("user_id")
        g.user = None
        if user_id is not None:
            g.user = get_db().execute(
                "SELECT id, first_name, last_name, email, created_at "
                "FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            if g.user is None:
                session.clear()

    @app.context_processor
    def inject_csrf_token():
        return {"csrf_token": csrf_token}

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        print("SQLite veritabanı şeması hazır.")

    with app.app_context():
        init_db()

    @app.get("/")
    def home():
        db = get_db()
        total_contents = db.execute(
            "SELECT COUNT(*) FROM icerikler"
        ).fetchone()[0]
        content_titles = db.execute(
            "SELECT title FROM icerikler"
        ).fetchall()
        total_categories = len({
            categorize_content_title(content["title"])
            for content in content_titles
        })
        featured_contents = db.execute(
            "SELECT id, title, description, info, created_at "
            "FROM icerikler ORDER BY id DESC LIMIT 3"
        ).fetchall()
        featured_contents = [
            {
                **dict(content),
                "category": categorize_content_title(content["title"]),
            }
            for content in featured_contents
        ]
        return render_template(
            "index.html",
            total_contents=total_contents,
            total_categories=total_categories,
            featured_contents=featured_contents,
        )

    @app.get("/icerikler")
    def contents_page():
        rows = get_db().execute(
            "SELECT id, title, description, info, created_at "
            "FROM icerikler ORDER BY id"
        ).fetchall()
        contents = [
            {
                **dict(content),
                "category": categorize_content_title(content["title"]),
            }
            for content in rows
        ]
        categories = list(dict.fromkeys(
            content["category"] for content in contents
        ))
        return render_template(
            "icerikler.html",
            contents=contents,
            categories=categories,
        )

    @app.route("/ekle", methods=["GET", "POST"])
    def add_content_page():
        if request.method == "POST":
            content, error = validate_content(request.form)
            if error:
                return render_template("ekle.html", error=error), 400

            insert_content(content)
            return redirect(url_for("add_content_page", success="1"))

        return render_template(
            "ekle.html",
            success=request.args.get("success") == "1",
        )

    @app.get("/hakkinda")
    def about_page():
        return render_template("hakkinda.html")

    @app.route("/kayit", methods=["GET", "POST"])
    def register_page():
        if g.user is not None:
            return redirect(url_for("profile_page"))

        if request.method == "POST":
            if not valid_csrf_token():
                return render_template(
                    "kayit.html",
                    error="Form doğrulanamadı. Sayfayı yenileyip tekrar deneyin.",
                    form_data=request.form,
                ), 400

            first_name = request.form.get("first_name", "").strip()
            last_name = request.form.get("last_name", "").strip()
            email = normalize_email(request.form.get("email", ""))
            password = request.form.get("password", "")
            password_confirmation = request.form.get("password_confirmation", "")

            error = validate_name(first_name, "Ad") or validate_name(last_name, "Soyad")
            if error is None and not is_valid_email(email):
                error = "Geçerli bir e-posta adresi girin."
            if error is None:
                error = validate_password(password)
            if error is None and password != password_confirmation:
                error = "Şifreler eşleşmiyor."
            if error is not None:
                return render_template(
                    "kayit.html", error=error, form_data=request.form
                ), 400

            db = get_db()
            try:
                db.execute(
                    "INSERT INTO users (first_name, last_name, email, password_hash) "
                    "VALUES (?, ?, ?, ?)",
                    (
                        first_name,
                        last_name,
                        email,
                        generate_password_hash(password, method="scrypt"),
                    ),
                )
                db.commit()
            except sqlite3.IntegrityError:
                db.rollback()
                return render_template(
                    "kayit.html",
                    error="Bu e-posta adresiyle hesap oluşturulamıyor. "
                    "Farklı bir adres deneyin veya giriş yapın.",
                    form_data=request.form,
                ), 400

            return redirect(url_for("login_page", registered="1"))

        return render_template("kayit.html", form_data=None)

    @app.route("/giris", methods=["GET", "POST"])
    def login_page():
        next_url = safe_next_url(request.values.get("next", ""))
        if g.user is not None:
            return redirect(next_url or url_for("profile_page"))

        if request.method == "POST":
            if not valid_csrf_token():
                return render_template(
                    "giris.html",
                    error="Form doğrulanamadı. Sayfayı yenileyip tekrar deneyin.",
                    next_url=next_url,
                ), 400

            ip_hash = request_ip_hash()
            if login_rate_limited(ip_hash):
                return render_template(
                    "giris.html",
                    error="Çok fazla başarısız deneme yapıldı. 15 dakika sonra tekrar deneyin.",
                    next_url=next_url,
                ), 429

            email = normalize_email(request.form.get("email", ""))
            password = request.form.get("password", "")
            user = None
            if is_valid_email(email) and password:
                user = get_db().execute(
                    "SELECT id, password_hash FROM users WHERE email = ?",
                    (email,),
                ).fetchone()

            if user is not None and check_password_hash(user["password_hash"], password):
                db = get_db()
                db.execute(
                    "DELETE FROM auth_login_attempts WHERE ip_hash = ?", (ip_hash,)
                )
                db.commit()
                session.clear()
                session["user_id"] = user["id"]
                session.permanent = request.form.get("remember") == "1"
                session["_csrf_token"] = secrets.token_urlsafe(32)
                return redirect(next_url or url_for("profile_page"))

            record_failed_login(ip_hash)
            return render_template(
                "giris.html",
                error="E-posta veya şifre hatalı.",
                next_url=next_url,
                email=request.form.get("email", "").strip(),
            ), 401

        return render_template(
            "giris.html",
            next_url=next_url,
            registered=request.args.get("registered") == "1",
            reset=request.args.get("reset") == "1",
        )

    @app.post("/cikis")
    @login_required
    def logout_page():
        if not valid_csrf_token():
            return "Form doğrulanamadı. Lütfen sayfayı yenileyin.", 400
        session.clear()
        return redirect(url_for("home"))

    @app.route("/sifremi-unuttum", methods=["GET", "POST"])
    def forgot_password_page():
        error = None
        success = None
        status = 200

        if request.method == "POST":
            if not valid_csrf_token():
                error = "Form doğrulanamadı. Sayfayı yenileyip tekrar deneyin."
                status = 400
            else:
                email = normalize_email(request.form.get("email", ""))
                if not is_valid_email(email):
                    error = "Geçerli bir e-posta adresi girin."
                    status = 400
                elif not smtp_is_configured():
                    error = (
                        "Şifre sıfırlama e-postası gönderilemiyor: e-posta gönderimi "
                        "yapılandırılmamış. Lütfen site yöneticisiyle iletişime geçin."
                    )
                    status = 503
                else:
                    user = get_db().execute(
                        "SELECT id, email FROM users WHERE email = ?", (email,)
                    ).fetchone()
                    if user is not None:
                        reset_token = secrets.token_urlsafe(32)
                        token_hash = hashlib.sha256(
                            reset_token.encode("utf-8")
                        ).hexdigest()
                        expires_at = int(time.time()) + 3600
                        db = get_db()
                        db.execute(
                            "INSERT INTO password_reset_tokens "
                            "(user_id, token_hash, expires_at) VALUES (?, ?, ?) "
                            "ON CONFLICT(user_id) DO UPDATE SET "
                            "token_hash = excluded.token_hash, "
                            "expires_at = excluded.expires_at",
                            (user["id"], token_hash, expires_at),
                        )
                        db.commit()

                        reset_url = url_for(
                            "reset_password_page",
                            token=reset_token,
                            _external=True,
                        )
                        try:
                            send_password_reset_email(user["email"], reset_url)
                        except (OSError, smtplib.SMTPException):
                            current_app.logger.exception(
                                "Password reset email delivery failed."
                            )
                            db.execute(
                                "DELETE FROM password_reset_tokens WHERE user_id = ?",
                                (user["id"],),
                            )
                            db.commit()

                    success = (
                        "Talebiniz alındı. E-posta adresiniz kayıtlıysa ve e-posta "
                        "gönderimi çalışıyorsa sıfırlama bağlantısı gönderilecektir."
                    )

        return render_template(
            "sifremi_unuttum.html",
            error=error,
            success=success,
            email=request.form.get("email", "").strip(),
        ), status

    @app.route("/sifre-yenile", methods=["GET", "POST"])
    def reset_password_page():
        token = request.values.get("token", "")
        user = find_reset_user(token)
        if user is None:
            return render_template(
                "sifre_yenile.html",
                token=token,
                error="Bu sıfırlama bağlantısı geçersiz veya süresi dolmuş.",
                valid_token=False,
            ), 400

        if request.method == "POST":
            if not valid_csrf_token():
                return render_template(
                    "sifre_yenile.html",
                    token=token,
                    valid_token=True,
                    error="Form doğrulanamadı. Sayfayı yenileyip tekrar deneyin.",
                ), 400

            password = request.form.get("password", "")
            confirmation = request.form.get("password_confirmation", "")
            error = validate_password(password)
            if error is None and password != confirmation:
                error = "Şifreler eşleşmiyor."
            if error is not None:
                return render_template(
                    "sifre_yenile.html",
                    token=token,
                    valid_token=True,
                    error=error,
                ), 400

            db = get_db()
            db.execute(
                "UPDATE users SET password_hash = ?, updated_at = CURRENT_TIMESTAMP "
                "WHERE id = ?",
                (generate_password_hash(password, method="scrypt"), user["id"]),
            )
            db.execute(
                "DELETE FROM password_reset_tokens WHERE user_id = ?", (user["id"],)
            )
            db.commit()
            return redirect(url_for("login_page", reset="1"))

        return render_template(
            "sifre_yenile.html", token=token, valid_token=True, error=None
        )

    @app.route("/profil", methods=["GET", "POST"])
    @login_required
    def profile_page():
        return render_profile_page(settings_page=False)

    @app.route("/hesap", methods=["GET", "POST"])
    @login_required
    def account_settings_page():
        return render_profile_page(settings_page=True)

    @app.get("/api/icerikler")
    def get_contents():
        contents = get_db().execute(
            "SELECT id, title, description, info, created_at "
            "FROM icerikler ORDER BY id"
        ).fetchall()
        return jsonify([dict(content) for content in contents])

    @app.post("/api/icerikler")
    def post_content():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="Geçerli bir JSON nesnesi gönderilmelidir."), 400

        content, error = validate_content(payload)
        if error:
            return jsonify(error=error), 400

        saved_content = insert_content(content)
        return jsonify(saved_content), 201

    return app


def validate_content(payload):
    fields = {
        "title": "Başlık",
        "description": "Açıklama",
        "info": "Bilgi",
    }
    content = {}

    for field, label in fields.items():
        value = payload.get(field)
        if not isinstance(value, str) or not value.strip():
            return None, f"{label} alanı boş bırakılamaz."
        content[field] = value.strip()

    return content, None


def categorize_content_title(title):
    normalized_title = title.casefold()

    if "prompt" in normalized_title or "istem" in normalized_title:
        return "Prompt Mühendisliği"
    if "üretken" in normalized_title or "generative" in normalized_title:
        return "Üretken Yapay Zekâ"
    if "makine öğren" in normalized_title or "machine learning" in normalized_title:
        return "Makine Öğrenmesi"
    if any(
        keyword in normalized_title
        for keyword in ("etik", "güvenli", "sorumlu", "önyargı", "gizlilik")
    ):
        return "Sorumlu Yapay Zekâ"
    if any(
        keyword in normalized_title
        for keyword in ("araç", "tool", "uygulama", "platform")
    ):
        return "Yapay Zekâ Araçları"
    if any(
        keyword in normalized_title
        for keyword in ("yapay zekâ", "yapay zeka", "artificial intelligence")
    ):
        return "Yapay Zekâ Temelleri"
    return "Diğer Yapay Zekâ Konuları"


def insert_content(content):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO icerikler (title, description, info) VALUES (?, ?, ?)",
        (content["title"], content["description"], content["info"]),
    )
    db.commit()
    saved_content = db.execute(
        "SELECT id, title, description, info, created_at "
        "FROM icerikler WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return dict(saved_content)


def get_db():
    if "db" not in g:
        database_path = Path(current_app.config["DATABASE"])
        database_path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(database_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def init_db():
    db = get_db()
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    db.executescript(schema)
    db.commit()


def csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def valid_csrf_token():
    expected = session.get("_csrf_token")
    submitted = request.form.get("csrf_token", "")
    return bool(
        expected
        and submitted
        and hmac.compare_digest(str(expected), submitted)
    )


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if getattr(g, "user", None) is None:
            return redirect(url_for("login_page", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view


def normalize_email(value):
    return value.strip().casefold() if isinstance(value, str) else ""


def is_valid_email(value):
    return len(value) <= 254 and EMAIL_PATTERN.fullmatch(value) is not None


def validate_name(value, label):
    if not value:
        return f"{label} alanı zorunludur."
    if len(value) > 80:
        return f"{label} 80 karakterden uzun olamaz."
    return None


def validate_password(password):
    if len(password) < 12:
        return "Şifre en az 12 karakter olmalıdır."
    if len(password) > 128:
        return "Şifre 128 karakterden uzun olamaz."
    return None


def safe_next_url(candidate):
    if not candidate or "\\" in candidate:
        return None
    parsed = urlsplit(candidate)
    if parsed.scheme or parsed.netloc or not parsed.path.startswith("/"):
        return None
    if parsed.path.startswith("//"):
        return None
    return candidate


def request_ip_hash():
    secret = current_app.secret_key
    secret_bytes = secret.encode("utf-8") if isinstance(secret, str) else secret
    remote_address = request.remote_addr or "unknown"
    return hmac.new(
        secret_bytes,
        remote_address.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def login_rate_limited(ip_hash):
    now = int(time.time())
    window = int(current_app.config["AUTH_LOGIN_WINDOW_SECONDS"])
    db = get_db()
    db.execute(
        "DELETE FROM auth_login_attempts WHERE attempted_at < ?",
        (now - window,),
    )
    attempts = db.execute(
        "SELECT COUNT(*) FROM auth_login_attempts WHERE ip_hash = ?",
        (ip_hash,),
    ).fetchone()[0]
    db.commit()
    return attempts >= int(current_app.config["AUTH_LOGIN_MAX_ATTEMPTS"])


def record_failed_login(ip_hash):
    db = get_db()
    db.execute(
        "INSERT INTO auth_login_attempts (ip_hash, attempted_at) VALUES (?, ?)",
        (ip_hash, int(time.time())),
    )
    db.commit()


def smtp_is_configured():
    if not current_app.config["SMTP_HOST"] or not current_app.config["SMTP_FROM"]:
        return False
    username = current_app.config["SMTP_USERNAME"]
    password = current_app.config["SMTP_PASSWORD"]
    if bool(username) != bool(password):
        return False
    if username and not current_app.config["SMTP_USE_TLS"]:
        return False
    try:
        port = int(current_app.config["SMTP_PORT"])
    except (TypeError, ValueError):
        return False
    return 1 <= port <= 65535


def send_password_reset_email(recipient, reset_url):
    message = EmailMessage()
    message["Subject"] = "HazAI şifre sıfırlama"
    message["From"] = current_app.config["SMTP_FROM"]
    message["To"] = recipient
    message.set_content(
        "HazAI hesabınız için şifre sıfırlama isteği alındı.\n\n"
        f"Yeni şifre belirlemek için bu bağlantıyı bir saat içinde açın:\n{reset_url}\n\n"
        "Bu isteği siz yapmadıysanız bu e-postayı yok sayabilirsiniz."
    )

    with smtplib.SMTP(
        current_app.config["SMTP_HOST"],
        int(current_app.config["SMTP_PORT"]),
        timeout=10,
    ) as smtp:
        if current_app.config["SMTP_USE_TLS"]:
            smtp.starttls(context=ssl.create_default_context())
        if current_app.config["SMTP_USERNAME"]:
            smtp.login(
                current_app.config["SMTP_USERNAME"],
                current_app.config["SMTP_PASSWORD"],
            )
        smtp.send_message(message)


def find_reset_user(token):
    if not token or len(token) > 200:
        return None
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    return get_db().execute(
        "SELECT users.id, users.email FROM users "
        "JOIN password_reset_tokens ON password_reset_tokens.user_id = users.id "
        "WHERE password_reset_tokens.token_hash = ? "
        "AND password_reset_tokens.expires_at >= ?",
        (token_hash, int(time.time())),
    ).fetchone()


def render_profile_page(settings_page):
    error = None
    form_data = None
    if request.method == "POST":
        form_data = request.form
        if not valid_csrf_token():
            error = "Form doğrulanamadı. Sayfayı yenileyip tekrar deneyin."
        else:
            first_name = request.form.get("first_name", "").strip()
            last_name = request.form.get("last_name", "").strip()
            email = normalize_email(request.form.get("email", ""))
            error = validate_name(first_name, "Ad") or validate_name(last_name, "Soyad")
            if error is None and not is_valid_email(email):
                error = "Geçerli bir e-posta adresi girin."

            if error is None:
                db = get_db()
                try:
                    db.execute(
                        "UPDATE users SET first_name = ?, last_name = ?, email = ?, "
                        "updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (first_name, last_name, email, g.user["id"]),
                    )
                    db.commit()
                except sqlite3.IntegrityError:
                    db.rollback()
                    error = "Bu e-posta adresi başka bir hesap tarafından kullanılıyor."

                if error is None:
                    g.user = db.execute(
                        "SELECT id, first_name, last_name, email, created_at "
                        "FROM users WHERE id = ?",
                        (g.user["id"],),
                    ).fetchone()
                    return redirect(
                        url_for(request.endpoint, updated="1")
                    )

    return render_template(
        "profil.html",
        settings_page=settings_page,
        form_data=form_data,
        error=error,
        updated=request.args.get("updated") == "1",
    )


app = create_app()
