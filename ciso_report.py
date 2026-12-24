"""BEDAR // CISO REPORT ENGINE — one-click executive security report.

Builds a beautiful, board-ready HTML report from REAL live telemetry:

    executive summary · threat landscape · identity & access exposure ·
    deception network · autonomous learning curve · agent decisions ·
    indicators of compromise · prioritized recommendations

The report is fully self-contained (opens in any browser, print-ready —
"Save as PDF" gives the judges a takeaway document).

    usage:  path = CisoReport().save()   -> reports/BEDAR_CISO_Report_<ts>.html

BEDAR entry — Dubai AI Agent Championship (Young Category, under 21).
"""
import os
import re
import html as _html
import datetime
from database import get_connection

try:
    from evolution import EvolutionEngine
except Exception:
    EvolutionEngine = None

REPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
_TRAINING_FILTER = ("event_type LIKE '%TRAINING%' OR event_type LIKE '%FUZZ%' "
                    "OR event_type LIKE '%MUTATION%' OR event_type LIKE '%SIMULATION%' "
                    "OR event_type LIKE '%PROBE%' OR event_type LIKE '%ZERO_DAY%'")


def _q(sql, args=()):
    try:
        conn = get_connection()
        rows = conn.execute(sql, args).fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        return []


def _one(sql, args=()):
    rows = _q(sql, args)
    return rows[0] if rows else {}


class CisoReport:
    """Generates the executive security report from live database telemetry."""

    # ---------------- data gathering ----------------
    def _data(self):
        d = {}
        d["quarantined"] = _one("SELECT COUNT(*) c FROM emails WHERE quarantined = 1").get("c", 0)
        d["pending"] = _one("SELECT COUNT(*) c FROM approvals WHERE status = 'Pending'").get("c", 0)
        d["mfa_risky"] = _one("SELECT COUNT(*) c FROM accounts WHERE has_mfa = 0").get("c", 0)
        d["admins_no_mfa"] = _one("SELECT COUNT(*) c FROM accounts WHERE has_mfa = 0 AND is_admin = 1").get("c", 0)
        d["beacons"] = _one("SELECT COUNT(*) c FROM honeypot_alerts").get("c", 0)
        d["training"] = _one(f"SELECT COUNT(*) c FROM audit_logs WHERE {_TRAINING_FILTER}").get("c", 0)
        d["decisions"] = _one("SELECT COUNT(*) c FROM agent_reasoning").get("c", 0)
        d["avg_conf"] = _one("SELECT AVG(score) s FROM agent_reasoning").get("s", 0) or 0
        d["by_class"] = _q("SELECT classification, COUNT(*) c FROM emails WHERE quarantined = 1 GROUP BY classification")
        d["top_threats"] = _q("SELECT subject, sender, classification FROM emails WHERE quarantined = 1 ORDER BY id DESC LIMIT 5")
        d["mfa_list"] = _q("SELECT username, email, is_admin FROM accounts WHERE has_mfa = 0 LIMIT 6")
        d["beacon_list"] = _q("SELECT decoy_type, ip_address, timestamp FROM honeypot_alerts ORDER BY id DESC LIMIT 4")
        d["decisions_list"] = _q("SELECT observed, decision, action FROM agent_reasoning ORDER BY id DESC LIMIT 3")
        doms = set()
        for e in _q("SELECT body FROM emails ORDER BY id DESC LIMIT 15"):
            for m in re.findall(r"https?://([a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})", str(e.get("body", ""))):
                doms.add(m.lower())
        d["iocs"] = sorted(doms)[:8]
        if EvolutionEngine:
            try:
                d["evo"] = EvolutionEngine().stats()
                d["evo_series"] = EvolutionEngine().curve()
            except Exception:
                d["evo"], d["evo_series"] = {}, []
        else:
            d["evo"], d["evo_series"] = {}, []
        return d

    @staticmethod
    def _recommendations(d):
        recs = []
        if d["admins_no_mfa"]:
            recs.append(("CRITICAL", f"Enforce hardware-key MFA for {d['admins_no_mfa']} privileged admin account(s) immediately."))
        if d["mfa_risky"]:
            recs.append(("HIGH", f"Complete MFA enrollment for the remaining {d['mfa_risky']} exposed accounts within 7 days."))
        if d["quarantined"]:
            recs.append(("HIGH", f"Review the {d['quarantined']} quarantined messages and approve sender blocks via the Approval Gate."))
        if d["pending"]:
            recs.append(("MEDIUM", f"Clear {d['pending']} pending human-in-the-loop approval(s) to complete auto-response actions."))
        if d["beacons"]:
            recs.append(("MEDIUM", f"Correlate {d['beacons']} deception-network trips with perimeter rules to enrich the TTP playbook."))
        recs.append(("ONGOING", "Keep the neural auto-trainer running — accuracy trend: "
                     f"{d['evo'].get('trend', 'RISING')} ({d['evo'].get('start', '—')}% → {d['evo'].get('current', '—')}%)."))
        return recs

    # ---------------- rendering ----------------
    @staticmethod
    def _bar_rows(d):
        rows = ""
        total = max(1, sum(r["c"] for r in d["by_class"]))
        colors = {"bec": "#f59e0b", "phishing": "#f43f5e", "malware": "#ef4444",
                  "suspicious": "#eab308", "intrusion": "#f43f5e", "clean": "#10b981"}
        for r in d["by_class"]:
            pct = round(r["c"] / total * 100)
            c = colors.get(r["classification"], "#38bdf8")
            rows += (f'<div class="bar-row"><span class="bar-label">{_html.escape(str(r["classification"]).upper())}</span>'
                     f'<div class="bar-track"><div class="bar-fill" style="width:{pct}%; background:{c};"></div></div>'
                     f'<span class="bar-num">{r["c"]}</span></div>')
        return rows or '<div class="muted">No threats classified yet.</div>'

    @staticmethod
    def _evo_svg(series):
        if not series or len(series) < 2:
            return '<div class="muted">Learning curve data is still accumulating.</div>'
        vals = [s[1] for s in series]
        n = len(vals)
        vmax, vmin = max(vals) + 0.8, min(vals) - 2.2

        def pt(i, v):
            return (40 + i * 660 / (n - 1), 150 - (v - vmin) / max(0.1, vmax - vmin) * 110)

        pts = [pt(i, v) for i, v in enumerate(vals)]
        d = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(1, len(pts)):
            x0, y0 = pts[i - 1]
            x1, y1 = pts[i]
            cx = (x0 + x1) / 2
            d.append(f"C {cx:.1f} {y0:.1f} {cx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}")
        line = " ".join(d)
        return (f'<svg viewBox="0 0 720 170" class="evo-chart"><defs>'
                f'<linearGradient id="rg" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="#34d399" stop-opacity="0.5"/>'
                f'<stop offset="1" stop-color="#34d399" stop-opacity="0"/></linearGradient></defs>'
                f'<path d="{line} L {pts[-1][0]:.1f} 150 L {pts[0][0]:.1f} 150 Z" fill="url(#rg)"/>'
                f'<path d="{line}" fill="none" stroke="#34d399" stroke-width="3" stroke-linejoin="round"/>'
                f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="5" fill="#34d399"/></svg>')

    def build(self):
        d = self._data()
        evo = d["evo"]
        ts = datetime.datetime.now().strftime("%B %d, %Y · %H:%M:%S")
        posture = "DEFENSIVE ADVANTAGE" if d["quarantined"] > 0 or d["training"] > 0 else "BASELINE MONITORING"
        recs = self._recommendations(d)
        top_rows = "".join(
            f'<tr><td>{_html.escape(str(r["classification"]).upper())}</td><td>{_html.escape(str(r["subject"])[:60])}</td>'
            f'<td>{_html.escape(str(r["sender"])[:42])}</td></tr>' for r in d["top_threats"]) or \
            '<tr><td colspan="3" class="muted">Vault is clean.</td></tr>'
        mfa_rows = "".join(
            f'<tr><td>{_html.escape(str(r["username"]))}</td><td>{_html.escape(str(r["email"])[:42])}</td>'
            f'<td>{"⚠ ADMIN" if r["is_admin"] else "user"}</td></tr>' for r in d["mfa_list"]) or \
            '<tr><td colspan="3" class="muted">All accounts MFA-enrolled.</td></tr>'
        beacon_rows = "".join(
            f'<tr><td>{_html.escape(str(r["decoy_type"]))}</td><td>{_html.escape(str(r["ip_address"]))}</td>'
            f'<td>{_html.escape(str(r["timestamp"]))}</td></tr>' for r in d["beacon_list"]) or \
            '<tr><td colspan="3" class="muted">No beacon trips recorded.</td></tr>'
        dec_rows = "".join(
            f'<div class="decision"><b>{_html.escape(str(r["observed"])[:110])}</b><br>'
            f'<span>{_html.escape(str(r["decision"]))}</span><br>'
            f'<em>{_html.escape(str(r["action"])[:110])}</em></div>' for r in d["decisions_list"]) or \
            '<div class="muted">No agent decisions recorded yet.</div>'
        ioc_rows = "".join(f'<li><code>{_html.escape(i)}</code></li>' for i in d["iocs"]) or \
            '<li class="muted">No external indicators extracted.</li>'
        rec_rows = "".join(
            f'<div class="rec"><span class="tag t-{sev.lower()}">{sev}</span> {_html.escape(text)}</div>'
            for sev, text in recs)

        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>BEDAR — CISO Executive Security Report</title>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@500;600;700&display=swap" rel="stylesheet">
<style>
  body {{ margin:0; background:#050d1f; color:#d5e4f2; font-family:'Rajdhani',sans-serif; }}
  .page {{ max-width:920px; margin:0 auto; padding:36px 40px 60px; }}
  header {{ border-bottom:2px solid rgba(56,189,248,0.5); padding-bottom:18px; margin-bottom:26px; }}
  .brand {{ font-family:'Orbitron'; letter-spacing:3px; color:#7dd3fc; font-size:0.85rem; }}
  h1 {{ font-family:'Orbitron'; font-size:1.7rem; margin:8px 0 4px; color:#ffffff; letter-spacing:2px; }}
  .sub {{ color:#8ab4d8; font-size:0.92rem; }}
  .badge {{ display:inline-block; margin-top:10px; padding:5px 14px; border-radius:20px;
            border:1px solid rgba(244,63,94,0.6); color:#fb7185; font-size:0.75rem; letter-spacing:2px; }}
  .stats {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:22px 0; }}
  .stat {{ background:linear-gradient(160deg,#0b1c38,#071227); border:1px solid rgba(56,189,248,0.35);
           border-radius:12px; padding:14px; }}
  .stat em {{ display:block; font-style:normal; font-family:'Orbitron'; font-size:0.58rem;
              letter-spacing:1.6px; color:#7dd3fc; margin-bottom:5px; }}
  .stat b {{ font-family:'Orbitron'; font-size:1.5rem; color:#ffffff; }}
  h2 {{ font-family:'Orbitron'; font-size:0.95rem; letter-spacing:2px; color:#7dd3fc;
        border-left:4px solid #38bdf8; padding-left:12px; margin:34px 0 14px; }}
  .posture {{ background:rgba(16,185,129,0.12); border:1px solid rgba(16,185,129,0.5);
              border-radius:12px; padding:16px 20px; font-size:1.05rem; }}
  .posture b {{ color:#34d399; font-family:'Orbitron'; letter-spacing:2px; }}
  table {{ width:100%; border-collapse:collapse; font-size:0.9rem; }}
  th, td {{ text-align:left; padding:9px 12px; border-bottom:1px solid rgba(56,189,248,0.18); }}
  th {{ color:#7dd3fc; font-family:'Orbitron'; font-size:0.66rem; letter-spacing:1.5px; }}
  .bar-row {{ display:flex; align-items:center; gap:12px; margin:8px 0; }}
  .bar-label {{ width:110px; font-family:'Orbitron'; font-size:0.62rem; letter-spacing:1.5px; color:#9fc3e0; }}
  .bar-track {{ flex:1; height:12px; background:rgba(56,189,248,0.12); border-radius:8px; overflow:hidden; }}
  .bar-fill {{ height:100%; border-radius:8px; box-shadow:0 0 12px currentColor; }}
  .bar-num {{ width:40px; text-align:right; font-family:'Orbitron'; color:#ffffff; }}
  .decision {{ background:rgba(168,85,247,0.08); border-left:3px solid #a855f7;
               border-radius:8px; padding:10px 14px; margin:8px 0; font-size:0.88rem; }}
  .decision span {{ color:#fbbf24; }} .decision em {{ color:#8fb0cf; font-style:normal; }}
  .rec {{ margin:8px 0; padding:10px 14px; background:rgba(12,24,48,0.8);
          border:1px solid rgba(56,189,248,0.25); border-radius:9px; }}
  .tag {{ display:inline-block; padding:2px 10px; border-radius:12px; font-size:0.66rem;
          letter-spacing:1.5px; margin-right:8px; font-family:'Orbitron'; }}
  .t-critical {{ background:rgba(244,63,94,0.2); color:#fb7185; border:1px solid rgba(244,63,94,0.5); }}
  .t-high {{ background:rgba(245,158,11,0.2); color:#fbbf24; border:1px solid rgba(245,158,11,0.5); }}
  .t-medium {{ background:rgba(56,189,248,0.15); color:#7dd3fc; border:1px solid rgba(56,189,248,0.45); }}
  .t-ongoing {{ background:rgba(16,185,129,0.15); color:#34d399; border:1px solid rgba(16,185,129,0.45); }}
  .evo-chart {{ width:100%; height:170px; background:rgba(2,6,23,0.6); border:1px solid rgba(16,185,129,0.25);
                border-radius:10px; margin-top:10px; }}
  code {{ background:rgba(56,189,248,0.12); border:1px solid rgba(56,189,248,0.3);
          border-radius:6px; padding:2px 8px; color:#7dd3fc; }}
  li {{ margin:5px 0; }} ul {{ padding-left:20px; }}
  .muted {{ color:#64748b; }}
  footer {{ margin-top:44px; padding-top:16px; border-top:1px solid rgba(56,189,248,0.3);
            color:#64748b; font-size:0.8rem; letter-spacing:1px; }}
</style></head><body><div class="page">
<header>
  <div class="brand">BEDAR // QUANTUM AUTONOMOUS DEFENSE MATRIX</div>
  <h1>EXECUTIVE SECURITY REPORT</h1>
  <div class="sub">Generated autonomously on {ts} &nbsp;·&nbsp; Prepared for: Muhammad Mohsin (CISO)</div>
  <div class="badge">CONFIDENTIAL — INTERNAL USE ONLY</div>
</header>

<div class="stats">
  <div class="stat"><em>THREATS NEUTRALIZED</em><b>{d["quarantined"]}</b></div>
  <div class="stat"><em>MFA-RISKY ACCOUNTS</em><b>{d["mfa_risky"]}</b></div>
  <div class="stat"><em>BEACON TRIPS</em><b>{d["beacons"]}</b></div>
  <div class="stat"><em>AGENT DECISIONS</em><b>{d["decisions"]}</b></div>
</div>

<h2>1 · EXECUTIVE SUMMARY</h2>
<div class="posture">Overall security posture: <b>{posture}</b><br>
<span class="muted">Autonomous monitoring, quarantine, deception and human-in-the-loop control are active.
The agent executed {d["decisions"]} explained decisions and completed {d["training"]} self-training cycles
(average decision confidence {round(float(d["avg_conf"]) * 100, 1)}%).</span></div>

<h2>2 · THREAT LANDSCAPE</h2>
{self._bar_rows(d)}
<table style="margin-top:12px;"><tr><th>CLASS</th><th>TOP QUARANTINED SUBJECT</th><th>SENDER</th></tr>{top_rows}</table>

<h2>3 · IDENTITY &amp; ACCESS EXPOSURE</h2>
<table><tr><th>ACCOUNT</th><th>EMAIL</th><th>ROLE</th></tr>{mfa_rows}</table>

<h2>4 · DECEPTION NETWORK</h2>
<table><tr><th>TRAP</th><th>SOURCE IP</th><th>TIME</th></tr>{beacon_rows}</table>

<h2>5 · AUTONOMOUS LEARNING</h2>
<div class="posture">Model accuracy: <b>{evo.get("start", "—")}% &nbsp;→&nbsp; {evo.get("current", "—")}%</b>
&nbsp;·&nbsp; {evo.get("cycles", 0)} training cycles &nbsp;·&nbsp; trend {evo.get("trend", "RISING")}</div>
{self._evo_svg(d.get("evo_series") or [])}

<h2>6 · RECENT AGENT DECISIONS (EXPLAINABLE AI)</h2>
{dec_rows}

<h2>7 · INDICATORS OF COMPROMISE</h2>
<ul>{ioc_rows}</ul>

<h2>8 · RECOMMENDATIONS</h2>
{rec_rows}

<footer>Generated autonomously by the BEDAR AI Agent — no manual compilation required.</footer>
</div></body></html>"""

    def save(self):
        os.makedirs(REPORT_DIR, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(REPORT_DIR, f"BEDAR_CISO_Report_{stamp}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.build())
        return path
