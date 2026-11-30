"""
Expense Tracker — Vercel live version (Flask + SQLite, Vercel Python serverless)
සිංහල UI. Gmail Onepay auto-detect (Gmail API OAuth2, gmail.readonly scope).
ඇත්ත data එකක් නැහැ — හිස්ව පටන් ගන්නවා. Keys/tokens code එකේ නැහැ, env vars වලින් විතරයි.

⚠️ අවංකව: Vercel serverless එකේ SQLite permanent නැහැ.
DB එක /tmp/expense.db එකේ තියෙන්නේ — warm instance එකක් ඇතුළේ විතරයි තියෙන්නේ,
cold start / redeploy වුණාම data නැති වෙන්න පුළුවන්. ඒ නිසා නිතර CSV backup ගන්න
(/export.csv) — ඒක restore කරන්න /import.csv එක තියෙනවා.
"""
import base64
import csv
import html
import io
import json
import os
import re
import sqlite3
from datetime import date, datetime

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   Response, session, url_for)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me-on-vercel")
# Vercel serverless: filesystem එක read-only, /tmp විතරයි ලියන්න පුළුවන්.
if os.environ.get("DATABASE_PATH"):
    DB_PATH = os.environ["DATABASE_PATH"]
elif os.environ.get("VERCEL"):
    DB_PATH = "/tmp/expense.db"
else:
    DB_PATH = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "expense.db")
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")
GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

CATEGORIES = [
    ("class", "🎓", "පන්ති ගාස්තු"),
    ("exam", "📝", "විභාග"),
    ("books", "📚", "පොත්"),
    ("bills", "📱", "ඩේටා/බිල්"),
    ("food", "🍔", "කෑම"),
    ("travel", "🚌", "ගමන්"),
    ("other", "📦", "වෙනත්"),
]
CAT = {k: (e, n) for k, e, n in CATEGORIES}
QUICK_PAYEES = ["dmedu", "AP.LK Website", "Echem"]


# ---------- DB ----------
def get_db():
    if "db" not in g:
        # /tmp නොතිබුණොත් හදනවා (Vercel serverless එකේ /tmp තියෙනවා)
        parent = os.path.dirname(DB_PATH)
        if parent:
            os.makedirs(parent, exist_ok=True)
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    parent = os.path.dirname(DB_PATH)
    if parent:
        os.makedirs(parent, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            payee TEXT NOT NULL,
            title TEXT NOT NULL DEFAULT '',
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'class',
            note TEXT NOT NULL DEFAULT '',
            source TEXT NOT NULL DEFAULT 'manual',
            txn_id TEXT,
            order_id TEXT,
            status TEXT NOT NULL DEFAULT 'confirmed',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE UNIQUE INDEX IF NOT EXISTS idx_payments_txn
            ON payments(txn_id) WHERE txn_id IS NOT NULL;
    """)
    db.commit()
    db.close()


init_db()


def get_setting(key):
    db = get_db()
    row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else None


def set_setting(key, value):
    db = get_db()
    db.execute("INSERT INTO settings(key, value) VALUES(?, ?) "
               "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
               (key, value))
    db.commit()


# ---------- Onepay parser (unit-testable) ----------
def parse_onepay_text(body):
    """Onepay receipt body එකෙන් merchant / amount / date / txn_id අරගන්නවා.
    හරි receipt එකක් නොවේ නම් None දෙනවා."""
    if not body or "Receipt from" not in body or "Success" not in body:
        return None
    # Merchant: "Receipt from dmedu" — HTML strip කළාම newline නැතිව
    # space විතරක් තියෙන නිසා "Success" එකට කලින් තියෙන ටික ගන්නවා.
    m = re.search(r"Receipt from\s+(.+?)\s+Success\b", body)
    if not m:
        m = re.search(r"Receipt from\s+([^\n\r]+)", body)
    merchant = m.group(1).strip() if m else ""
    a = re.search(r"LKR\s*([\d,]+\.\d{2})", body)
    if not a:
        return None
    amount = float(a.group(1).replace(",", ""))
    d = re.search(r"(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2})", body)
    txn = re.search(r"Transaction ID\s+([A-Za-z0-9]+)", body)
    order = re.search(r"Order ID\s+([A-Za-z0-9\-]+)", body)
    return {
        "payee": merchant,
        "amount": amount,
        "date": d.group(1) if d else date.today().isoformat(),
        "txn_id": txn.group(1) if txn else None,
        "order_id": order.group(1) if order else None,
    }


def gmail_configured():
    return bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)


def _gmail_credentials():
    """Stored OAuth token එකෙන් Credentials හදනවා (refresh වෙනවා නම් auto)."""
    raw = get_setting("gmail_token")
    if not raw:
        return None
    from google.oauth2.credentials import Credentials
    creds = Credentials.from_authorized_user_info(json.loads(raw), GMAIL_SCOPES)
    if creds.expired and creds.refresh_token:
        from google.auth.transport.requests import Request
        creds.refresh(Request())
        set_setting("gmail_token", creds.to_json())
    return creds if creds.valid else None


def scan_gmail():
    """Gmail එකේ Onepay receipts හොයලා අලුත් ඒවා pending විදිහට දානවා.
    Returns (imported, skipped, error)."""
    creds = _gmail_credentials()
    if creds is None:
        return 0, 0, "Gmail connect වෙලා නැහැ — මුලින්ම /auth/google එකෙන් login වෙන්න."
    from googleapiclient.discovery import build
    service = build("gmail", "v1", credentials=creds)
    result = service.users().messages().list(
        userId="me", q="from:noreply@onepay.lk", maxResults=50).execute()
    imported = skipped = 0
    db = get_db()
    for msg in result.get("messages", []):
        full = service.users().messages().get(userId="me", id=msg["id"],
                                              format="full").execute()
        body = _extract_body(full.get("payload", {}))
        if not body.strip():
            body = full.get("snippet", "") or ""
        parsed = parse_onepay_text(body)
        if not parsed:
            continue
        if parsed["txn_id"]:
            exists = db.execute("SELECT id FROM payments WHERE txn_id=?",
                                (parsed["txn_id"],)).fetchone()
            if exists:
                skipped += 1
                continue
        db.execute(
            "INSERT INTO payments(payee,title,amount,date,category,note,source,"
            "txn_id,order_id,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (parsed["payee"], "Onepay ගෙවීම", parsed["amount"], parsed["date"],
             "class", "", "onepay-gmail", parsed["txn_id"], parsed["order_id"],
             "pending", datetime.now().isoformat()))
        imported += 1
    db.commit()
    return imported, skipped, None


def _extract_body(payload):
    """Gmail payload එකෙන් readable text එක ගන්නවා.

    Onepay receipts වල තියෙන්නේ text/html විතරයි — text/plain part එකක්
    නැහැ. ඒ නිසා text/plain තිබ්බොත් ඒක ගන්නවා, නැත්නම් text/html එකේ
    tags අයින් කරලා text එක ගන්නවා. නැත්නම් scan එක 0ක් හොයනවා.
    """
    plain, html_parts = [], []

    def collect(part):
        if not isinstance(part, dict):
            return
        mime = part.get("mimeType", "")
        data = (part.get("body") or {}).get("data")
        if data:
            if mime == "text/plain":
                plain.append(data)
            elif mime == "text/html":
                html_parts.append(data)
        for sub in part.get("parts", []) or []:
            collect(sub)

    collect(payload)
    text = ""
    for data in plain:
        try:
            text += base64.urlsafe_b64decode(data + "==").decode("utf-8", "ignore")
        except Exception:
            pass
    if text.strip():
        return text
    for data in html_parts:
        try:
            raw = base64.urlsafe_b64decode(data + "==").decode("utf-8", "ignore")
        except Exception:
            continue
        # Tags අයින් කරලා, entities decode කරලා, whitespace එකතු කරනවා
        raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
        raw = re.sub(r"<[^>]+>", " ", raw)
        raw = html.unescape(raw)
        text += re.sub(r"\s+", " ", raw) + "\n"
    return text


# ---------- Auth (optional password) ----------
@app.before_request
def require_login():
    if not APP_PASSWORD:
        return None
    if request.endpoint in ("login", "static"):
        return None
    if session.get("logged_in"):
        return None
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("password") == APP_PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("index"))
        flash("Password එක වැරදියි.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- Google OAuth ----------
@app.route("/auth/google")
def auth_google():
    if not gmail_configured():
        flash("GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET Vercel env vars වල දාලා නැහැ.",
              "error")
        return redirect(url_for("index"))
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_config(
        {"web": {"client_id": GOOGLE_CLIENT_ID,
                 "client_secret": GOOGLE_CLIENT_SECRET,
                 "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                 "token_uri": "https://oauth2.googleapis.com/token"}},
        scopes=GMAIL_SCOPES)
    flow.redirect_uri = url_for("auth_callback", _external=True)
    auth_url, state = flow.authorization_url(
        access_type="offline", include_granted_scopes="true", prompt="consent")
    session["oauth_state"] = state
    return redirect(auth_url)


@app.route("/auth/callback")
def auth_callback():
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_config(
        {"web": {"client_id": GOOGLE_CLIENT_ID,
                 "client_secret": GOOGLE_CLIENT_SECRET,
                 "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                 "token_uri": "https://oauth2.googleapis.com/token"}},
        scopes=GMAIL_SCOPES, state=session.get("oauth_state"))
    flow.redirect_uri = url_for("auth_callback", _external=True)
    flow.fetch_token(authorization_response=request.url)
    set_setting("gmail_token", flow.credentials.to_json())
    flash("Gmail connect වුණා! දැන් Scan කරන්න පුළුවන්.", "ok")
    return redirect(url_for("index"))


@app.route("/auth/disconnect", methods=["POST"])
def auth_disconnect():
    db = get_db()
    db.execute("DELETE FROM settings WHERE key='gmail_token'")
    db.commit()
    flash("Gmail disconnect කළා.", "ok")
    return redirect(url_for("index"))


# ---------- Main ----------
@app.route("/")
def index():
    db = get_db()
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    q = (request.args.get("q") or "").strip()
    edit_id = request.args.get("edit")
    edit_row = None
    if edit_id:
        edit_row = db.execute("SELECT * FROM payments WHERE id=?",
                              (edit_id,)).fetchone()

    rows = db.execute(
        "SELECT * FROM payments WHERE status='confirmed' AND substr(date,1,7)=? "
        "ORDER BY date DESC, id DESC", (month,)).fetchall()
    if q:
        rows = [r for r in rows if q.lower() in (r["payee"] + " " + r["title"]
                                                 + " " + r["note"]).lower()]
    pending = db.execute(
        "SELECT * FROM payments WHERE status='pending' ORDER BY date DESC").fetchall()
    total = sum(r["amount"] for r in rows)
    today = date.today().isoformat()
    today_total = sum(r["amount"] for r in rows if r["date"] == today)
    by_cat = {}
    for r in rows:
        by_cat[r["category"]] = by_cat.get(r["category"], 0) + r["amount"]
    top_cat = max(by_cat, key=by_cat.get) if by_cat else None
    # Donut segments (SVG stroke-dasharray)
    donut = []
    offset = 25.0
    for cat, amt in sorted(by_cat.items(), key=lambda x: -x[1]):
        frac = amt / total if total else 0
        donut.append({"cat": cat, "amt": amt, "pct": round(frac * 100),
                      "dash": f"{frac * 100:.1f} {100 - frac * 100:.1f}",
                      "offset": f"{-offset:.1f}"})
        offset += frac * 100
    y, m = int(month[:4]), int(month[5:7])
    prev_m = f"{y - 1}-12" if m == 1 else f"{y}-{m - 1:02d}"
    next_m = f"{y + 1}-01" if m == 12 else f"{y}-{m + 1:02d}"
    months_si = ["ජනවාරි", "පෙබරවාරි", "මාර්තු", "අප්‍රේල්", "මැයි", "ජූනි",
                 "ජූලි", "අගෝස්තු", "සැප්තැම්බර්", "ඔක්තෝබර්", "නොවැම්බර්",
                 "දෙසැම්බර්"]
    month_label = f"{y} {months_si[m - 1]}"
    return render_template(
        "index.html", rows=rows, pending=pending, total=total,
        today_total=today_total, count=len(rows), by_cat=by_cat,
        top_cat=top_cat, donut=donut, month=month, month_label=month_label,
        prev_m=prev_m, next_m=next_m, q=q, edit_row=edit_row, cat=CAT,
        categories=CATEGORIES, quick=QUICK_PAYEES,
        gmail_connected=bool(get_setting("gmail_token")),
        gmail_configured=gmail_configured(),
        today=today)


@app.route("/add", methods=["POST"])
def add():
    db = get_db()
    payee = request.form.get("payee", "").strip()
    amount = request.form.get("amount", "").strip()
    if not payee or not amount:
        flash("කාටද / මුදල අනිවාර්යයි.", "error")
        return redirect(url_for("index"))
    try:
        amt = float(amount)
    except ValueError:
        flash("මුදල අංකයක් වෙන්න ඕන.", "error")
        return redirect(url_for("index"))
    db.execute(
        "INSERT INTO payments(payee,title,amount,date,category,note,source,"
        "status,created_at) VALUES(?,?,?,?,?,?, 'manual','confirmed',?)",
        (payee, request.form.get("title", "").strip() or "ගෙවීම", amt,
         request.form.get("date") or date.today().isoformat(),
         request.form.get("category", "class"),
         request.form.get("note", "").strip(), datetime.now().isoformat()))
    db.commit()
    flash("ගෙවීම එකතු කළා. ✅", "ok")
    return redirect(url_for("index", month=request.form.get("date", "")[:7]))


@app.route("/edit/<int:pid>", methods=["POST"])
def edit(pid):
    db = get_db()
    db.execute("UPDATE payments SET payee=?, title=?, amount=?, date=?, "
               "category=?, note=? WHERE id=?",
               (request.form.get("payee", "").strip(),
                request.form.get("title", "").strip(),
                float(request.form.get("amount", 0)),
                request.form.get("date"), request.form.get("category", "class"),
                request.form.get("note", "").strip(), pid))
    db.commit()
    flash("වෙනස් කළා. ✅", "ok")
    return redirect(url_for("index"))


@app.route("/delete/<int:pid>", methods=["POST"])
def delete(pid):
    db = get_db()
    db.execute("DELETE FROM payments WHERE id=?", (pid,))
    db.commit()
    flash("අයින් කළා.", "ok")
    return redirect(url_for("index"))


@app.route("/confirm/<int:pid>", methods=["POST"])
def confirm(pid):
    db = get_db()
    db.execute("UPDATE payments SET status='confirmed' WHERE id=?", (pid,))
    db.commit()
    flash("තහවුරු කළා. ✅", "ok")
    return redirect(url_for("index"))


@app.route("/scan", methods=["POST"])
def scan():
    try:
        imported, skipped, err = scan_gmail()
    except Exception as e:
        flash(f"Scan එකේ අවුලක්: {e}", "error")
        return redirect(url_for("index"))
    if err:
        flash(err, "error")
    else:
        flash(f"Scan ඉවරයි — අලුත් {imported}ක් pending ලැයිස්තුවට ආවා, "
              f"{skipped}ක් කලින් තිබුණා.", "ok")
    return redirect(url_for("index"))


@app.route("/export.csv")
def export_csv():
    db = get_db()
    rows = db.execute("SELECT * FROM payments WHERE status='confirmed' "
                      "ORDER BY date DESC").fetchall()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["date", "payee", "title", "amount", "category", "note",
                "source", "txn_id"])
    for r in rows:
        w.writerow([r["date"], r["payee"], r["title"], r["amount"],
                    r["category"], r["note"], r["source"], r["txn_id"] or ""])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition":
                             "attachment; filename=expense-tracker.csv"})


@app.route("/import.csv", methods=["POST"])
def import_csv():
    """Export කරපු CSV එක ආයෙත් දාන්න — Vercel එකේ data නැති වුණොත් restore කරන්න.
    txn_id තියෙනවා නම් ඒකෙන් dedupe කරනවා, නැත්නම් payee+date+amount+title එකෙන්."""
    f = request.files.get("file")
    if not f or not f.filename:
        flash("CSV file එකක් select කරන්න.", "error")
        return redirect(url_for("index"))
    try:
        text = f.read().decode("utf-8-sig")
    except Exception as e:
        flash(f"CSV එක කියවන්න බැරි වුණා: {e}", "error")
        return redirect(url_for("index"))
    reader = csv.DictReader(io.StringIO(text))
    db = get_db()
    added = skipped = 0
    for row in reader:
        try:
            amt = float(row.get("amount") or 0)
            payee = (row.get("payee") or "").strip()
            pdate = (row.get("date") or date.today().isoformat()).strip()
            title = (row.get("title") or "ගෙවීම").strip()
            txn = (row.get("txn_id") or "").strip() or None
            if not payee or amt <= 0:
                continue
            if txn:
                exists = db.execute("SELECT id FROM payments WHERE txn_id=?",
                                    (txn,)).fetchone()
            else:
                exists = db.execute(
                    "SELECT id FROM payments WHERE payee=? AND date=? "
                    "AND amount=? AND title=?",
                    (payee, pdate, amt, title)).fetchone()
            if exists:
                skipped += 1
                continue
            db.execute(
                "INSERT INTO payments(payee,title,amount,date,category,note,"
                "source,txn_id,status,created_at) VALUES(?,?,?,?,?,?,?,?,'confirmed',?)",
                (payee, title, amt, pdate,
                 (row.get("category") or "class").strip() or "class",
                 (row.get("note") or "").strip(),
                 (row.get("source") or "manual").strip() or "manual",
                 txn, datetime.now().isoformat()))
            added += 1
        except Exception:
            continue
    db.commit()
    flash(f"CSV restore ඉවරයි — {added}ක් දැම්මා, {skipped}ක් කලින් තිබුණා.", "ok")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"ok": True}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
