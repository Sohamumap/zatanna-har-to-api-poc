import json
from har2api import build
har = json.load(open("data/session.har"))
inputs = {"94107": "from_zip", "10001": "to_zip", "12": "weight_lb", "PO-4410": "reference"}
for s in build(har, inputs):
    dep = f"  (needs step {', '.join(map(str, s['depends_on']))})" if s["depends_on"] else ""
    print(f"{s['step']}. {s['method']:4} {s['path']}{dep}")
    for p in s["params"]:
        print(f"      {p['field']:22} <- {p['from']}")
