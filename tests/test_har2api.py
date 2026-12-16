import json, subprocess, sys
from har2api import build, walk

def har():
    subprocess.run([sys.executable, "data/make_har.py"], check=True)
    return json.load(open("data/session.har"))

def test_static_assets_skipped():
    assert all(not s["path"].endswith(".js") for s in build(har(), {}))

def test_csrf_traced_to_session_response():
    steps = build(har(), {})
    quote = next(s for s in steps if s["path"] == "/api/quotes")
    assert {"field": "header.X-CSRF-Token", "from": "step1.$.csrf"} in quote["params"]

def test_user_inputs_parameterised():
    steps = build(har(), {"94107": "from_zip"})
    quote = next(s for s in steps if s["path"] == "/api/quotes")
    assert {"field": "body.from_zip", "from": "input.from_zip"} in quote["params"]

def test_dependency_chain():
    steps = build(har(), {})
    ship = next(s for s in steps if s["path"] == "/api/shipments")
    assert ship["depends_on"] == [1, 2, 3]

def test_walk_paths():
    assert dict(walk({"a": [{"b": 1}]})) == {"$.a[0].b": 1}
