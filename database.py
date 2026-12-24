"""BEDAR // Quantum Autonomous Defense Matrix — local SQLite telemetry store.

The schema is a self-healing compatibility superset:
  * stock BEDAR columns the HUD uses, plus
  * common columns external/legacy modules expect (e.g. `scanned_at` on emails),
  * and init_db() scans the project's own modules for SQL column references
    and adds anything that is missing — so mixed module versions keep working.
"""
import os
import re
import glob
import random
import sqlite3
import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bedar_security.db")

# Columns legacy/external modules are known to expect (added if missing).
COMPAT_COLUMNS = {
    "emails": {
        "scanned_at": "TEXT", "created_at": "TEXT", "recipient": "TEXT",
        "threat_score": "REAL", "score": "REAL", "status": "TEXT",
        "verdict": "TEXT", "quarantine_reason": "TEXT", "restored_at": "TEXT",
        "raw_headers": "TEXT",
    },
    "approvals": {
        "requested_at": "TEXT", "decided_at": "TEXT", "decided_by": "TEXT",
        "priority": "TEXT", "reviewer_comment": "TEXT",
    },
    "accounts": {
        "role": "TEXT", "department": "TEXT", "last_login": "TEXT",
        "password_hash": "TEXT", "mfa_type": "TEXT",
    },
    "honeypot_alerts": {
        "created_at": "TEXT", "alert_time": "TEXT", "source_ip": "TEXT",
        "severity": "TEXT", "decoy_id": "TEXT",
    },
    "audit_logs": {
        "created_at": "TEXT", "source": "TEXT", "actor": "TEXT",
        "severity": "TEXT", "ip_address": "TEXT",
    },
    "whatsapp_outbox": {
        "created_at": "TEXT", "sent_time": "TEXT", "phone_number": "TEXT",
        "channel": "TEXT",
    },
    "telemetry_samples": {
        "created_at": "TEXT",
    },
}

_SQL_KEYWORDS = {
    "asc", "desc", "limit", "where", "group", "by", "order", "having", "set",
    "values", "and", "or", "not", "null", "as", "from", "into", "select",
    "update", "insert", "delete", "count", "sum", "max", "min", "avg",
    "distinct", "like", "is", "in", "on", "join", "left", "right", "inner",
    "outer", "datetime", "now", "localtime", "coalesce", "case", "when",
    "then", "else", "end", "between", "exists", "if", "date", "time",
}


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _now(offset_minutes=0):
    t = datetime.datetime.now() - datetime.timedelta(minutes=offset_minutes)
    return t.strftime("%Y-%m-%d %H:%M:%S")


def _scan_module_columns():
    """Parse sibling modules for SQL column references -> {table: {col, ...}}."""
    needed = {}
    here = os.path.dirname(os.path.abspath(__file__))

    def add(table, col):
        table, col = table.lower(), col.strip().strip("'\"` ").lower()
        if re.fullmatch(r"[a-z_]\w*", col) and col not in _SQL_KEYWORDS:
            needed.setdefault(table, set()).add(col)

    for path in glob.glob(os.path.join(here, "*.py")):
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                src = f.read()
        except OSError:
            continue
        # INSERT INTO t (a, b, c)
        for m in re.finditer(r"INSERT\s+INTO\s+(\w+)\s*\(([^)]*)\)", src, re.I):
            for col in m.group(2).split(","):
                add(m.group(1), col)
        # UPDATE t SET a = ..., b = ...
        for m in re.finditer(r"UPDATE\s+(\w+)\s+SET\s+([^;)]+)", src, re.I):
            for part in m.group(2).split(","):
                tok = part.strip().split()
                if tok:
                    add(m.group(1), tok[0])
        # SELECT a, b FROM t
        for m in re.finditer(r"SELECT\s+([^;]*?)\s+FROM\s+(\w+)", src, re.I):
            for col in m.group(1).split(","):
                col = re.sub(r"\(.*", "", col)          # drop COUNT(*), funcs
                col = re.sub(r"\s+AS\s+\w+", "", col, flags=re.I)
                add(m.group(2), col)
        # FROM t ... ORDER BY a, b
        for m in re.finditer(r"FROM\s+(\w+)[^;\"']*?ORDER\s+BY\s+([^;\"')]+)", src, re.I):
            for part in m.group(2).split(","):
                tok = part.strip().split()
                if tok:
                    add(m.group(1), tok[0])
        # FROM t ... WHERE col = / AND col ...
        for m in re.finditer(r"FROM\s+(\w+)[^;\"']*?(?:WHERE|AND|OR)\s+(\w+)\s*(?:=|<>|!=|<|>|LIKE)", src, re.I):
            add(m.group(1), m.group(2))
    return needed


def _ensure_columns(conn):
    """Add any missing columns (compat + scanned) and backfill timestamps."""
    c = conn.cursor()
    existing_tables = {r[0] for r in c.execute(
        "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}

    wanted = {t: dict(cols) for t, cols in COMPAT_COLUMNS.items()}
    for table, cols in _scan_module_columns().items():
        if table in existing_tables:
            wanted.setdefault(table, {}).update({col: "TEXT" for col in cols})

    for table, cols in wanted.items():
        if table not in existing_tables:
            continue
        have = {r[1] for r in c.execute(f"PRAGMA table_info({table})").fetchall()}
        for col, ddl in cols.items():
            if col not in have:
                c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")

    now = "datetime('now','localtime')"
    if "emails" in existing_tables:
        c.execute(f"UPDATE emails SET scanned_at = COALESCE(scanned_at, {now}), "
                  f"created_at = COALESCE(created_at, scanned_at, {now}), "
                  f"threat_score = COALESCE(threat_score, 0.0)")
    if "audit_logs" in existing_tables:
        c.execute(f"UPDATE audit_logs SET created_at = COALESCE(created_at, timestamp, {now})")
    if "honeypot_alerts" in existing_tables:
        c.execute(f"UPDATE honeypot_alerts SET created_at = COALESCE(created_at, timestamp, {now}), "
                  f"alert_time = COALESCE(alert_time, timestamp), "
                  f"source_ip = COALESCE(source_ip, ip_address)")
    if "approvals" in existing_tables:
        c.execute(f"UPDATE approvals SET requested_at = COALESCE(requested_at, {now})")
    if "whatsapp_outbox" in existing_tables:
        c.execute(f"UPDATE whatsapp_outbox SET created_at = COALESCE(created_at, sent_at, {now}), "
                  f"sent_time = COALESCE(sent_time, sent_at)")
    conn.commit()


_INIT_DONE = False


def init_db():
    """Create schema + heal columns + seed once per process.

    Streamlit re-runs the whole script on every interaction — without this
    guard each click would re-scan every module file and re-run backfills.
    """
    global _INIT_DONE
    if _INIT_DONE:
        return
    conn = get_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS emails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT, sender TEXT, body TEXT,
        classification TEXT DEFAULT 'clean',
        quarantined INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS approvals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        action_type TEXT, target_entity TEXT, description TEXT,
        status TEXT DEFAULT 'Pending'
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT, email TEXT,
        is_admin INTEGER DEFAULT 0,
        has_mfa INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS honeypot_alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT, decoy_type TEXT, ip_address TEXT, details TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT, event_type TEXT, details TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS whatsapp_outbox (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sent_at TEXT, phone TEXT, message TEXT, status TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS telemetry_samples (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT, value REAL, value2 REAL
    )""")

    _ensure_columns(conn)

    # ---- Seed demo telemetry once ----
    if c.execute("SELECT COUNT(*) FROM emails").fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO emails (subject, sender, body, classification, quarantined,"
            " scanned_at, created_at, recipient, threat_score) VALUES (?,?,?,?,?,?,?,?,?)", [
            ("URGENT: Wire Transfer Authorization Required", "cfo-requests@finsecure-portal.net",
             "Please review the attached SWIFT transfer of $48,200 to beneficiary account ending 7712. "
             "Access the secure document here: https://finsecure-portal.net/auth/login and confirm within 2 hours.",
             "bec", 1, _now(30), _now(30), "finance@bedar.local", 0.97),
            ("Your Mailbox Storage Is Full — Verify Now", "it-support@micr0soft-alerts.com",
             "Your mailbox quota has been exceeded. Click https://micr0soft-alerts.com/owa/verify and re-enter "
             "your credentials to avoid permanent data loss within 24 hours.",
             "phishing", 1, _now(95), _now(95), "soc@bedar.local", 0.94),
            ("Invoice_2841_Final.zip — Download Link", "billing@apex-supplychain.co",
             "Attached invoice archive contains executable payload (Trojan.Generic.KD.44821). "
             "Payload hash: 9f2c8a1e...  Do not open. Isolated by Neural Engine.",
             "malware", 1, _now(160), _now(160), "ap@bedar.local", 0.99),
            ("Team Lunch This Friday", "sara.hassan@bedar.local",
             "Hey team, lunch is at 1 PM on Friday at the rooftop cafe. RSVP please!",
             "clean", 0, _now(240), _now(240), "all@bedar.local", 0.02),
        ])

    if c.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO approvals (action_type, target_entity, description, status,"
            " requested_at, priority) VALUES (?,?,?,?,?,?)", [
            ("BLOCK_SENDER", "cfo-requests@finsecure-portal.net",
             "Permanently block sender domain finsecure-portal.net across all gateways after BEC attempt detected.",
             "Pending", _now(45), "CRITICAL"),
            ("FORCE_MFA_RESET", "admin.mohsin@bedar.local",
             "Rotate admin credentials and enforce hardware-key MFA after anomalous login geo-velocity.",
             "Pending", _now(80), "HIGH"),
            ("RELEASE_EMAIL", "sara.hassan@bedar.local",
             "Restore legitimate internal mail flagged by heuristic filter.",
             "Approved", _now(300), "LOW"),
        ])

    if c.execute("SELECT COUNT(*) FROM accounts").fetchone()[0] == 0:
        c.executemany("INSERT INTO accounts (username, email, is_admin, has_mfa) VALUES (?,?,?,?)", [
            ("mohsin.ciso", "admin.mohsin@bedar.local", 1, 0),
            ("faisal.ops", "faisal.ops@bedar.local", 1, 0),
            ("sara.hassan", "sara.hassan@bedar.local", 0, 0),
            ("bilal.dev", "bilal.dev@bedar.local", 0, 0),
            ("ali.soc", "ali.soc@bedar.local", 0, 1),
            ("zainab.sec", "zainab.sec@bedar.local", 0, 1),
        ])

    if c.execute("SELECT COUNT(*) FROM honeypot_alerts").fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO honeypot_alerts (timestamp, decoy_type, ip_address, details,"
            " created_at, alert_time, source_ip) VALUES (?,?,?,?,?,?,?)", [
            (_now(18), "CANARY_DOC", "192.168.1.101",
             "Decoy 'Quantum_Matrix_Manifest_2026.pdf' opened from untrusted subnet. Session fingerprint captured.",
             _now(18), _now(18), "192.168.1.101"),
            (_now(96), "HONEYTOKEN_CRED", "10.0.44.7",
             "Honeytoken credentials used against internal VPN gateway. Attacker lateral-movement attempt flagged.",
             _now(96), _now(96), "10.0.44.7"),
            (_now(214), "CANARY_SMB", "172.16.9.31",
             "SMB share trap '\\share\\payroll_2026' enumerated. SMBv1 fingerprint logged for attribution.",
             _now(214), _now(214), "172.16.9.31"),
        ])

    if c.execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0] == 0:
        training = [
            (_now(12), "NEURAL_TRAINING", "Adversarial self-play epoch #214 completed — phishing evasion detection +2.4% accuracy."),
            (_now(55), "NEURAL_TRAINING", "GAN red-team generator produced 512 synthetic BEC variants for classifier hardening."),
            (_now(128), "NEURAL_TRAINING", "Model weights rebalanced after drift analysis on Q4 threat corpus."),
            (_now(190), "NEURAL_TRAINING", "Reinforcement loop closed: quarantine policy reward +0.18 over baseline."),
            (_now(260), "NEURAL_TRAINING", "Adversarial self-play epoch #213 completed — URL obfuscation recall +1.9%."),
            (_now(330), "NEURAL_TRAINING", "Neural engine ingested 1,204 new IOC signatures from threat feeds."),
            (_now(420), "NEURAL_TRAINING", "Behavior-analysis head fine-tuned on lateral-movement telemetry."),
            (_now(510), "NEURAL_TRAINING", "Self-play tournament round 47 — defender ELO improved to 1872."),
            (_now(620), "NEURAL_TRAINING", "Nightly autonomous retraining cycle completed successfully."),
        ]
        c.executemany("INSERT INTO audit_logs (timestamp, event_type, details) VALUES (?,?,?)", training)
        c.executemany("INSERT INTO audit_logs (timestamp, event_type, details) VALUES (?,?,?)", [
            (_now(6), "THREAT_BLOCKED", "Suspicious IP blocked (192.168.1.101) — behavioral anomaly score 0.94."),
            (_now(22), "MALWARE_NEUTRALIZED", "Malware attempt neutralized (Trojan.Generic) in Invoice_2841_Final.zip."),
            (_now(41), "POLICY_UPDATED", "Policy updated (Behavior Analysis) — auto-quarantine threshold raised to 0.82."),
            (_now(63), "AGENT_RESPONSE", "Agent response successful — BEC sender isolated and CISO notified."),
        ])

    if c.execute("SELECT COUNT(*) FROM whatsapp_outbox").fetchone()[0] == 0:
        c.executemany("INSERT INTO whatsapp_outbox (sent_at, phone, message, status) VALUES (?,?,?,?)", [
            (_now(22), "+92-300-XXXXXXX",
             "[BEDAR ALERT] Malware attempt neutralized (Trojan.Generic). Invoice_2841_Final.zip moved to Quarantine Vault.", "Delivered"),
            (_now(63), "+92-300-XXXXXXX",
             "[BEDAR ALERT] BEC phishing attempt against finance team blocked. Approval Gate awaiting your decision.", "Delivered"),
        ])

    if c.execute("SELECT COUNT(*) FROM telemetry_samples").fetchone()[0] == 0:
        v, v2 = 540.0, 320.0
        seed_rows = []
        for i in range(36):
            v = max(180.0, min(920.0, v + random.uniform(-70, 85)))
            v2 = max(120.0, min(700.0, v2 + random.uniform(-45, 52)))
            seed_rows.append((_now((35 - i) * 5), round(v, 1), round(v2, 1)))
        c.executemany("INSERT INTO telemetry_samples (ts, value, value2) VALUES (?,?,?)", seed_rows)

    conn.commit()
    conn.close()
    _INIT_DONE = True
_EVENT_POOL = [
    ("THREAT_BLOCKED", "Suspicious IP blocked ({ip}) — behavioral anomaly score 0.{n}."),
    ("MALWARE_NEUTRALIZED", "Payload Trojan.Generic.KD.{n} neutralized at mail gateway layer."),
    ("POLICY_UPDATED", "Policy updated (Behavior Analysis) — heuristic threshold recalibrated to 0.{n}."),
    ("AGENT_RESPONSE", "Agent response successful — endpoint isolated, forensic snapshot #{n} captured."),
    ("NEURAL_TRAINING", "Adversarial self-play epoch #{epoch} completed — detection accuracy +0.{n}%."),
    ("BEACON_TRIP", "Canary beacon tripped from {ip} — decoy asset access attempt logged."),
    ("THREAT_BLOCKED", "Port-scan sweep from {ip} blocked at perimeter firewall."),
]

_QUARANTINE_POOL = [
    ("Password Reset Required Immediately", "it-helpdesk@secure-maiI-alerts.net",
     "Verify your account within 12 hours: https://secure-maiI-alerts.net/owa — credential harvest attempt.", "phishing"),
    ("Shipment 88412 Held At Customs", "docs@global-freight-notice.com",
     "Download release form: https://global-freight-notice.com/dl/88412.js — dropper payload detected.", "malware"),
    ("Updated Bank Details For Payment", "ap@vendor-billing-secure.co",
     "Please remit outstanding invoices to the new account attached. BEC pattern match 0.93.", "bec"),
]


def push_live_tick():
    """Simulate the autonomous defense engine's continuous telemetry stream."""
    conn = get_connection()
    c = conn.cursor()

    last = c.execute("SELECT value, value2 FROM telemetry_samples ORDER BY id DESC LIMIT 1").fetchone()
    v = (last["value"] if last else 540.0) + random.uniform(-75, 88)
    v2 = (last["value2"] if last else 320.0) + random.uniform(-48, 55)
    now = _now()
    c.execute(
        "INSERT INTO telemetry_samples (ts, value, value2, created_at) VALUES (?,?,?,?)",
        (now, round(max(180.0, min(920.0, v)), 1), round(max(120.0, min(700.0, v2)), 1), now),
    )
    c.execute("DELETE FROM telemetry_samples WHERE id NOT IN (SELECT id FROM telemetry_samples ORDER BY id DESC LIMIT 60)")

    if random.random() < 0.38:
        et, tpl = random.choice(_EVENT_POOL)
        detail = tpl.format(
            ip=f"10.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}",
            n=random.randint(10, 99),
            epoch=random.randint(215, 999),
        )
        c.execute("INSERT INTO audit_logs (timestamp, event_type, details, created_at) VALUES (?,?,?,?)",
                  (now, et, detail, now))

    if random.random() < 0.05:
        subject, sender, body, cls = random.choice(_QUARANTINE_POOL)
        c.execute(
            "INSERT INTO emails (subject, sender, body, classification, quarantined,"
            " scanned_at, created_at, recipient, threat_score) VALUES (?,?,?,?,1,?,?,?,?)",
            (subject, sender, body, cls, now, now, "soc@bedar.local", round(random.uniform(0.88, 0.99), 2)),
        )

    if random.random() < 0.04:
        ip = f"192.168.{random.randint(0, 255)}.{random.randint(2, 254)}"
        c.execute(
            "INSERT INTO honeypot_alerts (timestamp, decoy_type, ip_address, details,"
            " created_at, alert_time, source_ip) VALUES (?,?,?,?,?,?,?)",
            (now, random.choice(["CANARY_DOC", "HONEYTOKEN_CRED", "CANARY_SMB"]), ip,
             "Live beacon trip — decoy interaction fingerprint captured and geo-attributed.", now, now, ip),
        )

    conn.commit()
    conn.close()


def get_recent_samples(n=36):
    conn = get_connection()
    rows = conn.execute("SELECT ts, value, value2 FROM telemetry_samples ORDER BY id DESC LIMIT ?", (n,)).fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]
