"""
Mini integration test: checks connectivity from localhost backend → main.go → TomTom API.
Run: python test_connections.py
"""

import json
import os
import urllib.request
import urllib.error
import sys

LOCALHOST_URL = "http://localhost:8081"
TOMTOM_URL = "https://api.tomtom.com/routing/1/calculateRoute/{coords}/json?key={key}&routeType=fastest&traffic=true"

# Test coordinates (Baku center -> Baku airport area)
TEST_ORIGIN = (40.4093, 49.8671)
TEST_DEST = (40.4747, 50.0466)


def test_localhost():
    """Check if localhost backend is reachable and returns valid Location JSON."""
    print("[1] Testing localhost connection ({})...".format(LOCALHOST_URL))
    try:
        req = urllib.request.Request(LOCALHOST_URL)
        resp = urllib.request.urlopen(req, timeout=5)
        data = json.loads(resp.read().decode())

        if not isinstance(data, list):
            print("  FAIL: expected JSON array, got {}".format(type(data).__name__))
            return False, []

        if len(data) < 2:
            print("  FAIL: need at least 2 locations, got {}".format(len(data)))
            return False, []

        # Validate structure
        for i, loc in enumerate(data[:2]):
            if "latitude" not in loc or "longitude" not in loc:
                print("  FAIL: location[{}] missing latitude/longitude fields".format(i))
                return False, []

        print("  PASS: got {} locations".format(len(data)))
        print("    loc[0]: lat={}, lon={}".format(data[0]["latitude"], data[0]["longitude"]))
        print("    loc[1]: lat={}, lon={}".format(data[1]["latitude"], data[1]["longitude"]))
        return True, data

    except urllib.error.URLError as e:
        print("  FAIL: cannot reach localhost - {}".format(e.reason))
        return False, []
    except Exception as e:
        print("  FAIL: {}".format(e))
        return False, []


def test_tomtom(api_key, origin=TEST_ORIGIN, dest=TEST_DEST):
    """Check if TomTom API is reachable and returns a valid route."""
    print("[2] Testing TomTom API...")
    if not api_key:
        print("  SKIP: TOMTOM_API_KEY not set")
        return False

    coords = "{},{}:{},{}".format(origin[0], origin[1], dest[0], dest[1])
    url = TOMTOM_URL.format(coords=coords, key=api_key)

    try:
        req = urllib.request.Request(url)
        resp = urllib.request.urlopen(req, timeout=10)
        data = json.loads(resp.read().decode())

        routes = data.get("routes", [])
        if not routes:
            print("  FAIL: no routes in response")
            return False

        summary = routes[0].get("summary", {})
        length = summary.get("lengthInMeters", 0)
        travel = summary.get("travelTimeInSeconds", 0)
        delay = summary.get("trafficDelayInSeconds", 0)

        if length <= 0:
            print("  FAIL: lengthInMeters = {}".format(length))
            return False

        print("  PASS: route found")
        print("    Length: {} m | Travel: {} s | Delay: {} s".format(length, travel, delay))
        return True

    except urllib.error.HTTPError as e:
        print("  FAIL: HTTP {} - {}".format(e.code, e.reason))
        return False
    except Exception as e:
        print("  FAIL: {}".format(e))
        return False


def test_end_to_end(api_key, locations):
    """Full chain: use locations from localhost to query TomTom."""
    print("[3] Testing end-to-end (localhost -> TomTom)...")
    if not locations or len(locations) < 2:
        print("  SKIP: no locations from localhost")
        return False
    if not api_key:
        print("  SKIP: TOMTOM_API_KEY not set")
        return False

    origin = (locations[0]["latitude"], locations[0]["longitude"])
    dest = (locations[1]["latitude"], locations[1]["longitude"])
    return test_tomtom(api_key, origin, dest)


if __name__ == "__main__":
    api_key = os.environ.get("TOMTOM_API_KEY", "")
    results = {}

    # Test 1: Localhost
    localhost_ok, locations = test_localhost()
    results["localhost"] = localhost_ok

    # Test 2: TomTom API (standalone with test coords)
    tomtom_ok = test_tomtom(api_key)
    results["tomtom"] = tomtom_ok

    # Test 3: End-to-end
    if localhost_ok:
        e2e_ok = test_end_to_end(api_key, locations)
        results["end_to_end"] = e2e_ok
    else:
        print("[3] SKIP: end-to-end (localhost not available)")
        results["end_to_end"] = False

    # Summary
    print("\n--- Summary ---")
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print("  {}: {}".format(name, status))

    passed = sum(1 for v in results.values() if v)
    total = len(results)
    print("\n{}/{} tests passed".format(passed, total))

    if passed < total:
        sys.exit(1)
