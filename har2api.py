"""Turn a recorded browser session (HAR) into a replayable API workflow.

The hard part of reusing a website's internal API isn't the request, it's the values that
change every session: CSRF tokens, session ids, record ids returned by an earlier call.
This module finds every request value that first appeared in an earlier response, records
where it came from (JSON path or header), parameterises the values the user typed, and
outputs an ordered workflow with the dependency chain."""
import json
from urllib.parse import urlsplit, parse_qsl

SKIP_EXT = (".js", ".css", ".png", ".svg", ".woff2", ".ico")


def walk(obj, path="$"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, obj


def request_values(req):
    vals = {}
    for k, v in parse_qsl(urlsplit(req["url"]).query):
        vals[f"query.{k}"] = v
    for h in req.get("headers", []):
        if h["name"].lower() not in ("cookie", "user-agent", "accept", "content-type", "origin", "referer"):
            vals[f"header.{h['name']}"] = h["value"]
    body = req.get("postData", {}).get("text")
    if body:
        try:
            for p, v in walk(json.loads(body)):
                vals[f"body{p[1:]}"] = v
        except ValueError:
            pass
    return vals


def response_values(resp):
    out = {}
    for h in resp.get("headers", []):
        out[str(h["value"])] = f"header.{h['name']}"
    text = resp.get("content", {}).get("text")
    if text:
        try:
            for p, v in walk(json.loads(text)):
                out[str(v)] = p
        except ValueError:
            pass
    return out


def build(har, user_inputs):
    entries = [e for e in har["log"]["entries"] if not urlsplit(e["request"]["url"]).path.endswith(SKIP_EXT)]
    seen = {}  # value -> (step, source path)
    steps = []
    for i, e in enumerate(entries, 1):
        req = e["request"]
        params = []
        for where, val in request_values(req).items():
            sval = str(val)
            if sval in user_inputs:
                params.append({"field": where, "from": f"input.{user_inputs[sval]}"})
            elif sval in seen and len(sval) >= 4:
                step, src = seen[sval]
                params.append({"field": where, "from": f"step{step}.{src}"})
        parts = urlsplit(req["url"])
        steps.append({"step": i, "method": req["method"], "path": parts.path, "params": params,
                      "depends_on": sorted({int(p["from"].split(".")[0][4:]) for p in params if p["from"].startswith("step")})})
        for v, src in response_values(e["response"]).items():
            seen.setdefault(v, (i, src))
    return steps
