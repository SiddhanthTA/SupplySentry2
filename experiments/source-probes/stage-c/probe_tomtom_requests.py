"""One-request TomTom Orbis v2 diagnostic using the requests library.

Reads TOMTOM_API_KEY from the process environment. Never prints or persists it.
This is a diagnostic only; it does not replace the Stage C bounded probe.
"""
from __future__ import annotations

import os
import sys

try:
    import requests
except ImportError:
    print("BLOCKED: requests is not installed.")
    print("Install it with: py -3.12 -m pip install requests")
    raise SystemExit(2)

API_KEY = os.environ.get("TOMTOM_API_KEY", "").strip()
if not API_KEY:
    print("BLOCKED: TOMTOM_API_KEY is not loaded in this PowerShell session.")
    raise SystemExit(2)

URL = "https://api.tomtom.com/maps/orbis/traffic/incidents/details"
PARAMS = {
    "apiVersion": "2",
    "bbox": "80.245,13.045,80.405,13.325",
    "timeValidity": "present",
}
HEADERS = {
    "TomTom-Api-Key": API_KEY,
    "TomTom-Api-Version": "2",
    "Accept": "application/json",
}

print("Sending exactly one GET request to TomTom Orbis v2 Incident Details.")
print("API key: loaded (value hidden)")
print(f"Bounding box: {PARAMS['bbox']}")
try:
    response = requests.get(
        URL,
        params=PARAMS,
        headers=HEADERS,
        timeout=(5, 20),
        allow_redirects=False,
    )
except requests.RequestException as exc:
    # Exception strings can contain request details; do not print them.
    print(f"REQUEST FAILED: {type(exc).__name__}")
    raise SystemExit(1)

print(f"HTTP status: {response.status_code}")
print(f"Content-Type: {response.headers.get('Content-Type', 'not supplied')}")
for header_name in ("Tracking-ID", "Request-Id", "X-Request-Id"):
    value = response.headers.get(header_name)
    if value:
        print(f"{header_name}: {value}")

body = response.text.replace(API_KEY, "[REDACTED_API_KEY]")
print("Response body (maximum 1500 characters):")
print(body[:1500] if body else "[empty response body]")
if len(body) > 1500:
    print("[response truncated]")

if response.status_code == 200:
    print("RESULT: request succeeded. This confirms the requests-based call works.")
elif response.status_code in (401, 403):
    print("RESULT: authorization was rejected. Changing HTTP libraries did not resolve access.")
elif response.status_code == 429:
    print("RESULT: rate limit response. Do not retry this diagnostic now.")
else:
    print("RESULT: inspect the status and response body; no retry was attempted.")
