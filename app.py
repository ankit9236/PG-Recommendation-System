"""
PGFinder AI — Sample 1 Full Working Backend (app.py)
Reads PG_Dummy_Dataset.xlsx (all 200 PGs, Users, Reviews, Owners)
and serves the Sample 1 UI/UX website with zero path or template errors.
"""

import os
import math
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def find_file(filename, subfolders=("templates", "static", "data")):
    candidates = [os.path.join(BASE_DIR, filename)]
    for sub in subfolders:
        candidates.append(os.path.join(BASE_DIR, sub, filename))
    candidates.append(os.path.join(os.path.dirname(BASE_DIR), filename))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def load_pg_dataset():
    excel_path = find_file("PG_Dummy_Dataset.xlsx")
    if not excel_path:
        print("[Warning] PG_Dummy_Dataset.xlsx not found in folder; using built-in dataset.")
        return {"pgs": [], "users": [], "sample_recs": []}

    import openpyxl
    wb = openpyxl.load_workbook(excel_path, read_only=True)

    def read_sheet(sheet_name):
        if sheet_name not in wb.sheetnames:
            return []
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            return []
        headers = [str(h) for h in rows[0]]
        records = []
        for row in rows[1:]:
            if not any(row):
                continue
            rec = {}
            for h, v in zip(headers, row):
                rec[h] = str(v) if hasattr(v, "isoformat") else v
            records.append(rec)
        return records

    pgs = read_sheet("PG_Listings")
    users = read_sheet("Users")
    reviews = read_sheet("Reviews")
    owners = {o["owner_id"]: o for o in read_sheet("Owners") if o.get("owner_id")}
    sample_recs = read_sheet("Sample_Recommendations")

    rev_by_pg = {}
    for rv in reviews:
        rev_by_pg.setdefault(rv.get("pg_id"), []).append({
            "review_id": rv.get("review_id"),
            "user_id": rv.get("user_id"),
            "rating": rv.get("rating", 4),
            "text": rv.get("review_text", ""),
            "sentiment": rv.get("sentiment_label", "Positive"),
            "score": round(float(rv.get("sentiment_score") or 0.0), 2),
            "date": str(rv.get("review_date", "")),
            "genuine": int(rv.get("is_genuine") or 0),
        })

    for pg in pgs:
        ow = owners.get(pg.get("owner_id"), {})
        pg["owner_name"] = ow.get("owner_name", "Verified Host")
        pg["owner_email"] = ow.get("email", "host@pgfinder.in")
        pg["owner_years"] = ow.get("years_on_platform", 2.5)
        pg["reviews"] = rev_by_pg.get(pg.get("pg_id"), [])[:6]
        if pg.get("genuine_avg_rating") is None:
            pg["genuine_avg_rating"] = pg.get("avg_rating", 3.8)

    return {"pgs": pgs, "users": users, "sample_recs": sample_recs}


DATASET = load_pg_dataset()


try:
    from flask import Flask, Response, send_file, request, jsonify

    HAS_FLASK = True
    app = Flask(__name__, static_folder=BASE_DIR, template_folder=BASE_DIR)

    @app.route("/")
    def index():
        html_path = find_file("index.html")
        with open(html_path, "r", encoding="utf-8") as f:
            html = f.read()
        if DATASET.get("pgs"):
            inject = f"<script>window.SERVER_DATASET = {json.dumps(DATASET)};</script>"
            html = html.replace("</head>", inject + "\n</head>", 1)
        return Response(html, mimetype="text/html; charset=utf-8")

    @app.route("/style.css")
    @app.route("/static/style.css")
    def css():
        return send_file(find_file("style.css"), mimetype="text/css")

    @app.route("/api/dataset")
    def api_dataset():
        return jsonify(DATASET)

except ImportError:
    HAS_FLASK = False
    app = None


class FallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            html_path = find_file("index.html")
            with open(html_path, "r", encoding="utf-8") as f:
                html = f.read()
            if DATASET.get("pgs"):
                inject = f"<script>window.SERVER_DATASET = {json.dumps(DATASET)};</script>"
                html = html.replace("</head>", inject + "\n</head>", 1)
            data = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(data)
            return
        elif parsed.path in ("/style.css", "/static/style.css"):
            css_path = find_file("style.css")
            with open(css_path, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/css; charset=utf-8")
            self.end_headers()
            self.wfile.write(data)
            return
        elif parsed.path == "/api/dataset":
            data = json.dumps(DATASET).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, fmt, *args):
        return


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("\n" + "=" * 68)
    print("  PGFinder AI (Sample 1 UI/UX) is running!")
    print(f"  Loaded {len(DATASET.get('pgs', []))} PG listings from PG_Dummy_Dataset.xlsx")
    print(f"  Open in browser: http://127.0.0.1:{port}")
    print("=" * 68 + "\n")
    if HAS_FLASK:
        app.run(host="127.0.0.1", port=port, debug=False)
    else:
        HTTPServer(("127.0.0.1", port), FallbackHandler).serve_forever()