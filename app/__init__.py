"""
Flask Application — Authentication, CRUD, S3 Storage, CloudWatch Logging
Author: Praveena Ayyappan
"""

import os
import logging
import boto3
from datetime import datetime
from functools import wraps

from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, jsonify, abort)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import watchtower   # pip install watchtower

# ─── App Factory ─────────────────────────────────────────────────────────────
def create_app(config: dict = None) -> Flask:
    app = Flask(__name__)
    app.config.update({
        "SECRET_KEY":          os.getenv("SECRET_KEY", "dev-secret-change-in-prod"),
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL", "sqlite:///data/app.db"),
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "AWS_BUCKET_NAME":     os.getenv("AWS_BUCKET_NAME", ""),
        "AWS_REGION":          os.getenv("AWS_REGION", "us-east-1"),
        "MAX_CONTENT_LENGTH":  16 * 1024 * 1024,   # 16 MB upload limit
    })
    if config:
        app.config.update(config)

    _setup_logging(app)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    # Register blueprints
    from .routes.auth  import auth_bp
    from .routes.items import items_bp
    from .routes.files import files_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(items_bp, url_prefix="/items")
    app.register_blueprint(files_bp, url_prefix="/files")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()}), 200

    return app


def _setup_logging(app: Flask) -> None:
    """Configure CloudWatch + local logging."""
    log_level = logging.INFO
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s: %(message)s")

    # Console handler
    ch = logging.StreamHandler()
    ch.setFormatter(formatter)
    app.logger.addHandler(ch)
    app.logger.setLevel(log_level)

    # CloudWatch handler (only in prod)
    if os.getenv("AWS_BUCKET_NAME"):
        try:
            cw_handler = watchtower.CloudWatchLogHandler(
                log_group="flask-app-logs",
                stream_name=f"app-{datetime.utcnow().strftime('%Y-%m-%d')}"
            )
            cw_handler.setFormatter(formatter)
            app.logger.addHandler(cw_handler)
            app.logger.info("CloudWatch logging enabled")
        except Exception as e:
            app.logger.warning(f"CloudWatch setup failed: {e}")


# ─── Database ────────────────────────────────────────────────────────────────
db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    items         = db.relationship("Item", backref="owner", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Item(db.Model):
    __tablename__ = "items"
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    s3_key      = db.Column(db.String(500))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)


# ─── S3 Helper ───────────────────────────────────────────────────────────────
class S3Service:
    def __init__(self, bucket: str, region: str = "us-east-1"):
        self.bucket = bucket
        self.client = boto3.client("s3", region_name=region)

    def upload(self, file_obj, key: str, content_type: str = "application/octet-stream") -> str:
        self.client.upload_fileobj(
            file_obj, self.bucket, key,
            ExtraArgs={"ContentType": content_type, "ACL": "private"}
        )
        return key

    def get_presigned_url(self, key: str, expires: int = 3600) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires
        )

    def delete(self, key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=key)


# ─── Auth Decorator ──────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated
