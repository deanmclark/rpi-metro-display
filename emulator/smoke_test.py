"""Check a freshly started emulator end to end: trains, API and service alerts."""
import json
import os
import sys
import time
import urllib.request

TRAINS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "trains.json")
# A pixel that only has this color while an alert is showing
ALERT_PIXEL = {"classic": ((0, 0), (200, 125, 0)), "modern": ((64, 22), (200, 200, 200))}


def get(url):
    with urllib.request.urlopen(url, timeout=5) as response:
        return response.read()


def frame():
    return get("http://127.0.0.1:8080/frame")


def api(path):
    return json.loads(get("http://127.0.0.1:5001" + path))


def wait_for(description, condition, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if condition():
                print("ok:", description, flush=True)
                return
        except OSError: # Not listening yet
            pass
        time.sleep(0.2)
    sys.exit("Timed out: " + description)


theme = sys.argv[1]
(x, y), alert_color = ALERT_PIXEL[theme]
offset = (y * 128 + x) * 3


def alert_showing():
    return tuple(frame()[offset:offset + 3]) == alert_color


wait_for("API reports the station", lambda: api("/state")["stationName"] == "metro center", 30)
wait_for("trains are shown", lambda: any(frame()[128 * 11 * 3:]), 30)

with open(TRAINS) as f:
    original = f.read()
try:
    if theme == "modern": # Alerts follow a departure
        with open(TRAINS, "w") as f:
            f.write(original.replace('"BRD"', '"15"'))
    wait_for("alert appears", alert_showing, 90)
    wait_for("trains return after the alert", lambda: not alert_showing(), 60)
finally:
    with open(TRAINS, "w") as f:
        f.write(original)

time.sleep(6) # Let the display settle on the restored trains
before = frame()
assert "ashburn" in api("/direction")["directions"]
wait_for("changing direction changes the trains", lambda: frame() != before and any(frame()[128 * 11 * 3:]), 15)
