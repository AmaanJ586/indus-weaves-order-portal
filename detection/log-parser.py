"""
Shared helper: parses Flask/Werkzeug access log lines into structured events.

Log line format:
<ip> - - [<day>/<Mon>/<year> <HH:MM:SS>] "<METHOD> <PATH> <PROTO>" <STATUS> -

Example:
192.168.56.1 - - [08/Dec/2026 13:10:29] "GET /orders/8 HTTP/1.1" 403 -
"""
import re
from datetime import datetime
from urllib.parse import urlparse, unquote

LOG_LINE_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>.*) (?P<proto>HTTP/\d\.\d)" '
    r'(?P<status>\d+)'
)
TS_FORMAT = "%d/%b/%Y %H:%M:%S"


def parse_log(path):
    """Yields dicts: ip, timestamp (datetime), method, path, query, status (int), raw."""
    with open(path) as f:
        for line in f:
            m = LOG_LINE_RE.match(line.strip())
            if not m:
                continue
            raw_path = m.group("path")
            parsed = urlparse(raw_path)
            yield {
                "ip": m.group("ip"),
                "timestamp": datetime.strptime(m.group("ts"), TS_FORMAT),
                "method": m.group("method"),
                "path": parsed.path,
                "query": unquote(parsed.query),
                "status": int(m.group("status")),
                "raw": line.strip(),
            }