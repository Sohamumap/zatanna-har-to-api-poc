"""Writes a small mock HAR: login page -> csrf token -> search -> create shipment."""
import json
def entry(method, url, req_headers=(), body=None, resp_headers=(), resp_body=None):
    r = {"method": method, "url": url, "headers": [{"name": k, "value": v} for k, v in req_headers]}
    if body is not None:
        r["postData"] = {"mimeType": "application/json", "text": json.dumps(body)}
    return {"request": r, "response": {"status": 200, "headers": [{"name": k, "value": v} for k, v in resp_headers],
                                       "content": {"text": json.dumps(resp_body) if resp_body is not None else ""}}}
har = {"log": {"entries": [
  entry("GET", "https://portal.example-carrier.com/app.js"),
  entry("GET", "https://portal.example-carrier.com/api/session", resp_body={"csrf": "c9f1a7e2b4", "user": {"id": "u_5521"}}),
  entry("GET", "https://portal.example-carrier.com/api/accounts?owner=u_5521", resp_body={"accounts": [{"id": "acct_88213", "name": "Main"}]}),
  entry("POST", "https://portal.example-carrier.com/api/quotes", [("X-CSRF-Token", "c9f1a7e2b4")],
        {"account": "acct_88213", "from_zip": "94107", "to_zip": "10001", "weight_lb": 12}, resp_body={"quote_id": "q_77f2", "price": 18.4}),
  entry("POST", "https://portal.example-carrier.com/api/shipments", [("X-CSRF-Token", "c9f1a7e2b4")],
        {"quote": "q_77f2", "account": "acct_88213", "reference": "PO-4410"}, resp_body={"shipment_id": "s_19a", "label_url": "/labels/s_19a.pdf"}),
]}}
json.dump(har, open("data/session.har", "w"), indent=1)
