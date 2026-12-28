"""Run the unmodified display scripts against the emulated matrix."""
import json
import logging
import os
import runpy
import sys

import requests

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
FIXTURE_BY_ENDPOINT = {
    "/GetPrediction/": "trains.json",
    "/Incidents": "incidents.json",
    "/jLines": "lines.json",
    "/jStations": "stations.json",
}


class FixtureResponse:
    status_code = 200

    def __init__(self, path):
        self.path = path

    def json(self):
        with open(self.path) as f:
            return json.load(f)


def get_fixture(url, **kwargs):
    for endpoint, filename in FIXTURE_BY_ENDPOINT.items():
        if endpoint in url:
            return FixtureResponse(os.path.join(FIXTURES, filename))
    raise ValueError("No fixture for {}".format(url))


def run_script(script, *args):
    sys.argv = [script] + list(args)
    runpy.run_path(script, run_name="__main__")


if __name__ == "__main__":
    api_key = os.environ.get("WMATA_API_KEY")
    if not api_key:
        requests.get = get_fixture
        api_key = "fixtures"

    run_script("updateLinesInfo.py", api_key, "/tmp/lines.json")
    run_script("updateStationInfo.py", api_key, "/tmp/stations.json")

    logging.getLogger().addHandler(logging.StreamHandler())
    print("Emulated display: http://localhost:8080")
    run_script("rpi-metro-display.py", "/tmp/log.txt", api_key, "C01", "1",
               "/fonts/6x10.bdf", "/tmp/lines.json", "/tmp/stations.json",
               os.environ.get("THEME", "classic"))
