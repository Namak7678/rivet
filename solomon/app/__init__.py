"""Solomon v4.1 Commercial Edition - Flask application factory."""
import os
from flask import Flask, jsonify, send_from_directory, abort

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEBSITE_DIR = os.path.join(BASE_DIR, "website")


def create_app(config=None):
    app = Flask(__name__, static_folder=None)
    app.config.update(
        ADMIN_TOKEN=os.environ.get("ADMIN_TOKEN", "change-me-admin-token"),
        LICENSE_SECRET=os.environ.get("LICENSE_SECRET", "dev-secret-change-me"),
    )
    if config:
        app.config.update(config)

    from app.api.licensing import bp as licensing_bp
    from app.api.mobile_app import bp as mobile_bp

    app.register_blueprint(licensing_bp)
    app.register_blueprint(mobile_bp)

    @app.get("/")
    def index():
        return send_from_directory(WEBSITE_DIR, "mobile.html")

    @app.get("/health")
    def health():
        return jsonify(status="ok", product="Solomon v4.1 Commercial Edition")

    @app.get("/<path:filename>")
    def pages(filename):
        if "/" in filename or not filename.endswith(".html"):
            abort(404)
        return send_from_directory(WEBSITE_DIR, filename)

    return app
