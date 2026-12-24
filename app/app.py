"""Small Flask app deployed by the CI/CD pipeline.

Endpoints:
  /         - live page: pipeline run, health checks and rollback recording
  /play     - SAM-GP, a 3D racing game (one static HTML file)
  /health   - health check used by Docker, the deploy script and Nginx monitoring
  /api/info - JSON with version, commit and hostname (handy for verifying deploys)
"""

import os
import socket
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "dev")
GIT_SHA = os.getenv("GIT_SHA", "local")
REPO = os.getenv("GITHUB_REPO", "Samarth9299/cicd-docker-nginx")
STARTED_AT = datetime.now(timezone.utc).isoformat(timespec="seconds")


@app.get("/")
def index():
    return render_template(
        "index.html",
        commit=GIT_SHA,
        hostname=socket.gethostname(),
        started_at=STARTED_AT,
        repo=REPO,
    )


@app.get("/play", strict_slashes=False)
def play():
    # Copied from https://github.com/Samarth9299/SAM-GP
    return app.send_static_file("sam-gp.html")


@app.get("/health")
def health():
    return jsonify(status="ok"), 200


@app.get("/api/info")
def info():
    return jsonify(
        version=APP_VERSION,
        commit=GIT_SHA,
        hostname=socket.gethostname(),
        started_at=STARTED_AT,
    )


if __name__ == "__main__":
    # Local development only; production uses gunicorn (see Dockerfile)
    app.run(host="0.0.0.0", port=8000, debug=False)
