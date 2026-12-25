"""Runs the inspector against a fake server, through the real SDK."""

import sys
import json
import threading
import tempfile
import os

sys.path[:0] = ["ch36"]
from http.server import BaseHTTPRequestHandler, HTTPServer

seen = {}
stop = ["end_turn"]
ANSWER = {
    "usable": True,
    "crop": "tomato",
    "summary": "Two plants need a look. The rest is fine.",
    "findings": [
        {
            "where": "older leaves, plant 2",
            "seen": "yellow between green veins",
            "could_be": ["magnesium shortage", "a virus", "age"],
            "check": "New leaves clean? Then check EC and pH of the drain.",
            "urgency": "watch",
        },
        {
            "where": "stem at the lowest truss, plant 3",
            "seen": "grey fuzzy patch, 3 cm",
            "could_be": ["Botrytis"],
            "check": "Touch it: a dust cloud means spores.",
            "urgency": "today",
        },
    ],
}


class H(BaseHTTPRequestHandler):
    def do_POST(s):
        seen.update(json.loads(s.rfile.read(int(s.headers["content-length"]))))
        b = json.dumps(
            {
                "id": "msg_1",
                "type": "message",
                "role": "assistant",
                "model": seen["model"],
                "content": [{"type": "text", "text": json.dumps(ANSWER)}],
                "stop_reason": stop[0],
                "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1},
            }
        ).encode()
        s.send_response(200)
        s.send_header("content-type", "application/json")
        s.send_header("content-length", str(len(b)))
        s.end_headers()
        s.wfile.write(b)

    def log_message(s, *a):
        pass


srv = HTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
import anthropic
import inspector

c = anthropic.Anthropic(
    api_key="test",
    base_url=f"http://127.0.0.1:{srv.server_port}",
    max_retries=0,
)
p = tempfile.mktemp(suffix=".jpg")
open(p, "wb").write(b"\xff\xd8fake")
r, u = inspector.inspect(c, [p, p], "tomato", 40, "18 to 27 C")
assert (
    seen["output_config"]["format"]["type"] == "json_schema"
    and seen["output_config"]["effort"] == "medium"
)
assert [x["type"] for x in seen["messages"][0]["content"]] == [
    "image",
    "image",
    "text",
]
print(inspector.to_text(r))
stop[0] = "refusal"
try:
    inspector.inspect(c, [p], "tomato", 40, "")
    assert False
except RuntimeError as e:
    assert "refusal" in str(e)
