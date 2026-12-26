import os

import requests
from flask import Flask

app = Flask(__name__)


def get_availability_zone():
    """Read the task's Availability Zone from the ECS task metadata endpoint (Fargate)."""
    metadata_uri = os.environ.get("ECS_CONTAINER_METADATA_URI_V4")
    if not metadata_uri:
        return "unknown (not running on ECS)"
    try:
        response = requests.get(f"{metadata_uri}/task", timeout=2)
        response.raise_for_status()
        return response.json().get("AvailabilityZone", "unknown")
    except requests.RequestException:
        return "unknown"


@app.route("/")
def index():
    zone = get_availability_zone()
    return f"""
    <h1>Hello from ECS Demo App!</h1>
    <p><b>Current Availability Zone:</b> {zone}</p>
    <p>Refresh the page to see if the Load Balancer switches you to another zone!</p>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
