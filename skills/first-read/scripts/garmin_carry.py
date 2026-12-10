#!/usr/bin/env python3
"""Carry recorded trainings from Garmin to the schedule, for the athlete's own assistant.

The assistant runs this where it can run a command: its own sandbox in a chat, or the
athlete's computer. It reads Garmin with the athlete's own Personal API key and posts each
original file to the schedule's import with the ticket of start_import. The schedule never
calls Garmin. No file content and no key is printed: the output is one JSON object with the
trainings as the schedule then holds them.

  python3 garmin_carry.py --send-to <send_to> --ticket <ticket>
      [--from YYYY-MM-DD --to YYYY-MM-DD | --ids 123,456] [--again] [--max 25]

The key comes from the schedule's key locker, fetched with the ticket and held in memory only.
--key-file names a file of the athlete's own instead. Standard library only.
"""
import argparse
import datetime
import io
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

GARMIN = os.environ.get("GARMIN_PERSONAL_API_BASE_URL", "").strip().rstrip("/") or "https://personal.connectapi.garmin.com"
TOKEN = "/personalapitoken-service/personal-api/personal-api-key/token"
SEARCH = "/activitylist-service/activities/search/activities"
DOWNLOAD = "/download-service/files/activity/"
SOURCE = "garmin"
PAGE = 100
PAGES_MAX = 30
RANGE_DAYS_MAX = 370
FIRST_DAYS = 365
FILE_MAX = 4000000
LINES_CHARS_MAX = 24000
WIDTH = 3
TIMEOUT_S = 40


class Blocked(Exception):
    """No route to a host: the place this runs may not reach it."""

    def __init__(self, host, why):
        Exception.__init__(self, why)
        self.host = host
        self.why = why


# CARRY_HTTP=curl makes every request with curl: the way out for a Python whose TLS is too old.
_use_curl = os.environ.get("CARRY_HTTP") == "curl"


def _curl(method, url, headers, body):
    out = tempfile.NamedTemporaryFile(delete=False)
    out.close()
    sent = None
    head = None
    try:
        head = tempfile.NamedTemporaryFile(delete=False)
        head.close()
        args = ["curl", "-sS", "--max-time", str(TIMEOUT_S), "-X", method, "-o", out.name, "-D", head.name, "-K", "-"]
        if body is not None:
            sent = tempfile.NamedTemporaryFile(delete=False)
            sent.write(body)
            sent.close()
            args += ["--data-binary", "@" + sent.name]
        # Headers go in on standard input, so a key or a ticket is in no command line.
        config = "".join('header = "%s: %s"\n' % (k, v.replace("\\", "\\\\").replace('"', '\\"')) for k, v in headers.items())
        config += 'url = "%s"\n' % url.replace("\\", "\\\\").replace('"', '\\"')
        done = subprocess.run(args, input=config.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if done.returncode != 0:
            raise Blocked(urllib.parse.urlsplit(url).hostname, done.stderr.decode("utf-8", "replace").strip()[:200])
        # The status is on the last status line of the answer's head (a proxy may add one before it).
        with open(head.name, "r", encoding="latin-1") as f:
            lines = [ln.split() for ln in f.read().splitlines() if ln.startswith("HTTP/")]
        status = int(lines[-1][1]) if lines and len(lines[-1]) > 1 and lines[-1][1].isdigit() else 0
        with open(out.name, "rb") as f:
            return status, f.read()
    finally:
        os.unlink(out.name)
        if head is not None:
            os.unlink(head.name)
        if sent is not None:
            os.unlink(sent.name)


def http(method, url, headers, body=None):
    """One request: (status, body). Raises Blocked when the host cannot be reached at all."""
    global _use_curl
    if not _use_curl:
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
        except Exception as e:
            reason = getattr(e, "reason", e)
            # An old Python cannot speak the TLS a host asks for; curl on the same machine can.
            if isinstance(reason, ssl.SSLError) and shutil.which("curl"):
                _use_curl = True
            else:
                raise Blocked(urllib.parse.urlsplit(url).hostname, ("%s: %s" % (type(reason).__name__, reason))[:200])
    return _curl(method, url, headers, body)


def finish(report, code=0):
    print(json.dumps(report, separators=(",", ":")))
    sys.exit(code)


def stop(state, **more):
    report = {"source": SOURCE, "state": state, "sent": [], "already_held": 0, "not_sent": [], "left": 0}
    report.update(more)
    finish(report, 1)


def refusal_of(status, body):
    try:
        refused = json.loads(body.decode("utf-8", "replace")).get("refused")
    except Exception:
        refused = None
    return refused if isinstance(refused, str) else "schedule_refused_%d" % status


def schedule(send_to, ticket, path, payload):
    status, body = http(
        "POST", send_to + path, {"Authorization": "Bearer " + ticket, "Content-Type": "application/json"}, json.dumps(payload).encode("utf-8")
    )
    if status != 200:
        return None, refusal_of(status, body)
    return json.loads(body.decode("utf-8", "replace")), None


def fit_of(download):
    """The watch file inside Garmin's download: the download itself, or the .fit in its archive."""
    if download[:2] != b"PK":
        return download
    with zipfile.ZipFile(io.BytesIO(download)) as z:
        for info in z.infolist():
            if info.filename.lower().endswith(".fit") and info.file_size <= FILE_MAX:
                return z.read(info)
    return None


def main():
    p = argparse.ArgumentParser(add_help=True)
    p.add_argument("--send-to", required=True)
    p.add_argument("--ticket", required=True)
    p.add_argument("--from", dest="start")
    p.add_argument("--to", dest="end")
    p.add_argument("--ids")
    p.add_argument("--again", action="store_true")
    p.add_argument("--max", type=int, default=25)
    p.add_argument("--key-file")
    a = p.parse_args()

    send_to = a.send_to.rstrip("/")
    if not re.match(r"^https?://", send_to) or not (re.match(r"^imp_[0-9a-f]+$", a.ticket) and len(a.ticket) == 68):
        stop("invalid", problem="send_to and ticket are the ones start_import answered")
    ids = None
    if a.ids:
        ids = [i for i in a.ids.split(",") if i]
        if a.start or a.end or not ids or len(ids) > 2000 or not all(i.isdigit() and len(i) <= 20 for i in ids):
            stop("invalid", problem="give ids as digits separated by commas, or a range, not both")
    else:
        today = datetime.date.today()
        try:
            end = datetime.date.fromisoformat(a.end) if a.end else today
            start = datetime.date.fromisoformat(a.start) if a.start else end - datetime.timedelta(days=FIRST_DAYS)
        except ValueError:
            stop("invalid", problem="dates are YYYY-MM-DD")
        if start > end or (end - start).days > RANGE_DAYS_MAX:
            stop("invalid", problem="a range runs forward and spans at most %d days" % RANGE_DAYS_MAX)
    limit = max(1, min(a.max, 50))

    try:
        # 1. The key: the athlete's own file, or the schedule's key locker, with the ticket.
        if a.key_file:
            with open(a.key_file, "r", encoding="utf-8") as f:
                key = f.read().strip()
        else:
            got, refused = schedule(send_to, a.ticket, "/key", {"source": SOURCE})
            if got is None:
                stop("no_key" if refused == "no_key" else refused)
            key = got.get("key", "")

        # 2. The key buys a token at Garmin. A key Garmin refuses is reported to the locker.
        status, body = http("POST", GARMIN + TOKEN, {"Accept": "*/*", "Authorization": "ApiKey " + key})
        key = None
        if status in (401, 403):
            if not a.key_file:
                schedule(send_to, a.ticket, "/key", {"source": SOURCE, "refused": True})
            stop("key_refused")
        token = body.decode("utf-8", "replace").strip()
        if status != 200 or not token:
            stop("garmin_error", status=status)
        auth = {"Authorization": "Bearer " + token}

        # 3. What to bring: the ids given, or Garmin's list for the range, oldest first.
        if ids is None:
            rows = []
            for page in range(PAGES_MAX):
                q = urllib.parse.urlencode({"start": page * PAGE, "limit": PAGE, "startDate": str(start), "endDate": str(end)})
                status, body = http("GET", GARMIN + SEARCH + "?" + q, dict(auth, Accept="application/json"))
                if status == 429:
                    stop("garmin_slow_down")
                if status != 200:
                    stop("key_refused" if status in (401, 403) else "garmin_error", status=status)
                data = json.loads(body.decode("utf-8", "replace"))
                got = data if isinstance(data, list) else data.get("activities", []) if isinstance(data, dict) else []
                rows += [r for r in got if isinstance(r, dict)]
                if len(got) < PAGE:
                    break
            rows.sort(key=lambda r: str(r.get("startTimeGMT") or r.get("startTimeLocal") or ""))
            ids = [str(r.get("activityId") or r.get("id")) for r in rows]
            ids = [i for i in ids if i.isdigit() and len(i) <= 20]
        ids = list(dict.fromkeys(ids))

        # 4. Leave out what the schedule already holds.
        wanted, already = ids, 0
        if not a.again and ids:
            got, refused = schedule(send_to, a.ticket, "/known", {"source": SOURCE, "ids": ids})
            if got is None:
                stop(refused)
            held = set(got.get("known", []))
            wanted = [i for i in ids if i not in held]
            already = len(ids) - len(wanted)

        # 5. Download each file from Garmin and post it, unopened, to the import.
        now = wanted[:limit]
        lock = threading.Lock()
        state = {"stop": None, "chars": 0, "owed": None}

        def one(run_id):
            with lock:
                if state["stop"] or state["chars"] >= LINES_CHARS_MAX:
                    return ("left", run_id, None)
            status, body = http("GET", GARMIN + DOWNLOAD + run_id, dict(auth, Accept="application/zip, application/x-zip-compressed, application/octet-stream"))
            if status == 429 or status in (401, 403):
                with lock:
                    state["stop"] = "garmin_slow_down" if status == 429 else "key_refused"
                return ("left", run_id, None)
            if status == 404:
                return ("not_sent", run_id, "no_file")
            if status != 200:
                return ("not_sent", run_id, "garmin_error_%d" % status)
            try:
                fit = fit_of(body)
            except Exception:
                fit = None
            if not fit:
                return ("not_sent", run_id, "no_file")
            if len(fit) > FILE_MAX:
                return ("not_sent", run_id, "too_large")
            status, body = http(
                "POST",
                send_to,
                {"Authorization": "Bearer " + a.ticket, "Content-Type": "application/octet-stream", "x-recorded-source": SOURCE, "x-recorded-id": run_id},
                fit,
            )
            if status != 200:
                refused = refusal_of(status, body)
                if refused in ("ticket", "locked", "too_many"):
                    with lock:
                        state["stop"] = refused
                return ("not_sent", run_id, refused)
            answer = json.loads(body.decode("utf-8", "replace"))
            line = answer.get("line") if isinstance(answer.get("line"), dict) else {"sport": answer.get("sport"), "date": answer.get("date")}
            with lock:
                state["chars"] += len(json.dumps(line))
                state["owed"] = answer.get("owed", state["owed"])
            return ("sent", run_id, {"id": run_id, "stored": answer.get("stored"), "line": line})

        with ThreadPoolExecutor(max_workers=WIDTH) as pool:
            results = list(pool.map(one, now))
    except Blocked as e:
        where = "garmin_blocked" if e.host == urllib.parse.urlsplit(GARMIN).hostname else "schedule_blocked"
        stop(where, host=e.host, why=e.why)

    report = {"source": SOURCE, "state": "ready", "sent": [], "already_held": already, "not_sent": [], "left": len(wanted) - len(now)}
    for kind, run_id, value in results:
        if kind == "sent":
            report["sent"].append(value)
        elif kind == "left":
            report["left"] += 1
        else:
            report["not_sent"].append({"id": run_id, "reason": value})
    if state["stop"] and not report["sent"]:
        report["state"] = state["stop"]
    elif state["stop"]:
        report["stopped_by"] = state["stop"]
    if state["owed"] is not None:
        report["owed"] = state["owed"]
    finish(report)


if __name__ == "__main__":
    main()
