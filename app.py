import os
import re
import html
import base64
import inspect
import datetime
from functools import lru_cache
import streamlit as st
import streamlit.components.v1 as components
from database import init_db, get_connection
from quarantine import QuarantineManager
from approvals import ApprovalManager
from logger_alerts import AuditAndAlertManager
from honeypot import HoneypotManager
from account_audit import AccountSecurityAuditor
from threat_intel import ThreatIntelligence
from i18n import t, tchain, tr, prefetch, UI_LANGS, RTL_LANGS
# --- Modular engines (separate files) with graceful fallbacks ---
try:
    from agent_brain import AgentBrain
    _BRAIN_OK = True
except Exception:
    _BRAIN_OK = False

    class AgentBrain:   # graceful stub — panel shows a fix hint instead of crashing
        def think(self, *a, **k): return []
        def stream(self, *a, **k): return []
        def stats(self): return {"decisions": 0, "avg_confidence": 0.0}

try:
    from ask_bedar import AskBedar
    _ASK_OK = True
except Exception:
    _ASK_OK = False

    class AskBedar:   # graceful stub
        def clear(self): pass
        def history(self, *a, **k): return []
        def ask(self, q): return {"intent": "fallback", "reply": "⚠ ask_bedar.py missing or broken — copy it next to app.py"}

try:
    from evolution import EvolutionEngine
    _EVO_OK = True
except Exception:
    _EVO_OK = False

    class EvolutionEngine:   # graceful stub
        def render_panel(self):
            return '<div class="panel-wrap"><div class="panel"><div class="ptitle">🧬 EVOLUTION ENGINE OFFLINE</div></div></div>'
        def stats(self):
            return {"start": 0, "current": 0, "cycles": 0, "best_gain": 0, "growth": 0, "trend": "STABLE"}

try:
    from ciso_report import CisoReport
    _RPT_OK = True
except Exception:
    _RPT_OK = False

    class CisoReport:   # graceful stub
        def build(self): return "<html><body>report engine offline</body></html>"
        def save(self): return ""

try:
    from attack_drill import AttackDrill
    _DRILL_OK = True
except Exception:
    _DRILL_OK = False

    class AttackDrill:   # graceful stub
        def launch(self): return None


ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


@lru_cache(maxsize=32)
def img_uri(name):
    for ext, mime in ((".jpg", "image/jpeg"), (".jpeg", "image/jpeg"), (".png", "image/png")):
        path = os.path.join(ASSET_DIR, name + ext)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                return f"data:{mime};base64," + base64.b64encode(f.read()).decode()
    return ""


init_db()
st.set_page_config(page_title="BEDAR // Quantum Autonomous Defense Matrix", page_icon="🛡️", layout="wide")

HUD_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700;800;900&family=Rajdhani:wght@500;600;700&family=Share+Tech+Mono&display=swap');

    .stApp {
        background: radial-gradient(circle at 50% -8%, #0d2350 0%, #08152f 34%, #040b1c 66%, #01040c 100%) !important;
        color: #cfe3f5;
        font-family: 'Rajdhani', 'Share Tech Mono', sans-serif;
    }

    #MainMenu, header[data-testid="stHeader"], footer { visibility: hidden; }
    div.block-container { padding: 0.9rem 1.5rem 1.2rem 1.5rem; max-width: 100%; }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(4, 11, 26, 0.99) 0%, rgba(2, 7, 18, 1) 100%) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.3) !important;
    }

    h1, h2, h3, h4, h5 {
        font-family: 'Orbitron', sans-serif !important;
        letter-spacing: 1.2px;
        color: #e6f1fb;
    }

    /* ---------- SIDEBAR : LOGO STAGE (techy framed emblem) ---------- */
    .logo-stage {
        position: relative;
        padding: 18px 12px 13px 12px;
        text-align: center;
        background: linear-gradient(160deg, rgba(17, 40, 78, 0.85) 0%, rgba(8, 18, 40, 0.95) 60%, rgba(10, 24, 52, 0.9) 100%);
        border: 1px solid rgba(56, 189, 248, 0.5);
        border-radius: 18px;
        box-shadow: 0 0 28px rgba(56, 189, 248, 0.25), inset 0 0 26px rgba(56, 189, 248, 0.08);
        overflow: hidden;
        margin-bottom: 16px;
    }
    .logo-stage::before {
        content:""; position:absolute; inset:0; pointer-events:none; opacity:0.55;
        background:
            repeating-linear-gradient(90deg, rgba(56,189,248,0.07) 0 1px, transparent 1px 24px),
            repeating-linear-gradient(0deg, rgba(56,189,248,0.05) 0 1px, transparent 1px 24px),
            radial-gradient(circle at 50% 34%, rgba(56,189,248,0.18) 0%, transparent 62%);
    }
    .logo-stage .corner { position:absolute; width:17px; height:17px; border:2px solid rgba(56,189,248,0.8); pointer-events:none; }
    .logo-stage .c1 { top:6px; left:6px; border-right:0; border-bottom:0; border-radius:7px 0 0 0; }
    .logo-stage .c2 { top:6px; right:6px; border-left:0; border-bottom:0; border-radius:0 7px 0 0; }
    .logo-stage .c3 { bottom:6px; left:6px; border-right:0; border-top:0; border-radius:0 0 0 7px; }
    .logo-stage .c4 { bottom:6px; right:6px; border-left:0; border-top:0; border-radius:0 0 7px 0; }
    .logo-stage svg.emblem { position:relative; z-index:1; filter: drop-shadow(0 0 16px rgba(56,189,248,0.55)); }
    .logo-stage .brand {
        position:relative; z-index:1;
        font-family:'Orbitron',sans-serif; font-weight:800; color:#7dd3fc;
        font-size:0.82rem; letter-spacing:3px; margin-top:6px;
        text-shadow:0 0 12px rgba(56,189,248,0.6);
    }
    .logo-stage .brand-sub { position:relative; z-index:1; color:#5b7192; font-size:0.68rem; letter-spacing:1px; margin-top:2px; }

    /* ---------- SIDEBAR : NAV PILLS (HUD banner style) ---------- */
    [data-testid="stSidebar"] .stButton > button {
        background: transparent !important;
        border: 1px solid transparent !important;
        color: #a3bcd8 !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-size: 1.02rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.8px;
        border-radius: 12px !important;
        text-align: left !important;
        padding: 10px 16px !important;
        margin: 5px 0;
        transition: all 0.18s ease;
    }
    [data-testid="stSidebar"] .stButton > button {
        display:flex; align-items:center; justify-content:flex-start; text-align:left; gap:11px;
    }
    [data-testid="stSidebar"] .stButton > button > *:not(svg),
    [data-testid="stSidebar"] .stButton > button > * > *:not(svg),
    [data-testid="stSidebar"] .stButton > button > * > * > *:not(svg),
    [data-testid="stSidebar"] .stButton > button p,
    [data-testid="stSidebar"] .stButton > button span {
        display:flex; align-items:center; justify-content:flex-start;
        text-align:left; margin:0; gap:11px;
    }
    [data-testid="stSidebar"] .stButton > button svg,
    [data-testid="stSidebar"] .stButton > button .material-icons {
        width:22px; height:22px; flex:none; margin:0;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        color: #d3ecff !important;
        background: rgba(56, 189, 248, 0.08) !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(95deg, rgba(23, 68, 158, 0.95) 0%, rgba(32, 118, 216, 0.92) 55%, rgba(34, 211, 238, 0.8) 100%) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        clip-path: polygon(0 0, calc(100% - 15px) 0, 100% 50%, calc(100% - 15px) 100%, 0 100%);
        filter: drop-shadow(0 0 15px rgba(56, 189, 248, 0.55));
    }

    .side-deco { display:block; margin: 16px auto 2px; opacity:0.65; }

    /* ---------- TOP BAR : brand + premium language switcher ---------- */
    .topbar-title {
        font-family:'Orbitron',sans-serif; font-size:0.92rem; font-weight:800; letter-spacing:2.2px;
        background:linear-gradient(90deg, #ffffff, #7dd3fc 55%, #c084fc);
        -webkit-background-clip:text; background-clip:text; color:transparent;
        filter:drop-shadow(0 0 12px rgba(56,189,248,0.5));
        padding:10px 0 8px 6px;
        border-bottom:1px solid rgba(56,189,248,0.28);
    }
    .topbar-title span { color:#c084fc; }
    [data-testid="stRadio"] { padding:6px 0 4px 0; border-bottom:1px solid rgba(56,189,248,0.28); }
    [data-testid="stRadio"] label {
        background: rgba(10, 22, 46, 0.75) !important;
        border: 1px solid rgba(56, 189, 248, 0.28) !important;
        border-radius: 18px !important;
        padding: 7px 17px !important;
        margin: 0 4px !important;
        color: #8fa8c8 !important;
        font-family: 'Rajdhani', sans-serif !important;
        font-weight: 700 !important; font-size: 0.88rem !important; letter-spacing:0.5px;
        transition: all 0.2s ease;
    }
    [data-testid="stRadio"] label:hover {
        border-color: rgba(56, 189, 248, 0.7) !important;
        color: #e0f2fe !important;
        box-shadow: 0 0 14px rgba(56, 189, 248, 0.35);
        transform: translateY(-2px);
    }
    [data-testid="stRadio"] label:has(input:checked) {
        background: linear-gradient(95deg, rgba(23, 68, 158, 0.98), rgba(34, 211, 238, 0.9)) !important;
        border-color: rgba(125, 211, 252, 0.95) !important;
        color: #ffffff !important;
        box-shadow: 0 0 22px rgba(56, 189, 248, 0.6), 0 4px 14px rgba(0,0,0,0.35) !important;
        transform: translateY(-2px);
    }
    [data-testid="stRadio"] label:has(input:checked)::after {
        content:"✦"; margin-left:7px; color:#e0f2fe; animation: twinkle 1.8s ease-in-out infinite;
    }
    [data-testid="stRadio"] input[type="radio"] { opacity:0; width:2px; height:2px; margin:0; }

    .stButton > button {
        background: rgba(8, 16, 36, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.32) !important;
        color: #cbd5e1 !important;
        font-family: 'Orbitron', sans-serif !important;
        font-size: 0.72rem !important;
        font-weight: 600 !important;
        border-radius: 10px !important;
        padding: 10px 14px !important;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        border-color: #38bdf8 !important;
        color: #38bdf8 !important;
        box-shadow: 0 0 18px rgba(56, 189, 248, 0.4);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, rgba(2, 132, 199, 0.9) 0%, rgba(6, 182, 212, 0.95) 100%) !important;
        border: 1px solid #7dd3fc !important;
        color: #ffffff !important;
        box-shadow: 0 0 25px rgba(56, 189, 248, 0.7) !important;
    }

    .hero {
        position: relative;
        border-radius: 18px;
        border: 1px solid rgba(56, 189, 248, 0.35);
        overflow: hidden;
        background-size: cover;
        background-position: center 28%;
        min-height: 320px;
        box-shadow: 0 0 45px rgba(56, 189, 248, 0.18);
    }
    .hero-top { display:flex; justify-content:flex-end; align-items:center; gap:16px; padding:12px 18px 0 18px; }
    .tagline {
        position:absolute; top:15px; left:50%; transform:translateX(-50%);
        color:#cfe9fb; font-size:0.8rem; letter-spacing:4px; font-weight:600;
        text-shadow:0 0 12px rgba(56,189,248,0.6); white-space:nowrap;
    }
    .tagline .dt { color:#38bdf8; }
    .online-pill {
        display:inline-flex; align-items:center; gap:8px;
        background:rgba(6, 22, 18, 0.75); border:1px solid rgba(16,185,129,0.6);
        color:#34d399; padding:5px 14px; border-radius:20px; font-size:0.82rem; font-weight:700;
    }
    .online-pill .dot { width:8px; height:8px; border-radius:50%; background:#22c55e; box-shadow:0 0 10px #22c55e; }
    .clock { color:#dbeafe; font-size:0.85rem; font-weight:600; line-height:1.25; text-align:right; text-shadow:0 1px 6px rgba(0,0,0,0.8); }
    .hero-body { display:flex; justify-content:space-between; align-items:flex-end; gap:20px; padding:34px 26px 26px 30px; flex-wrap:wrap; }
    .hero-title {
        font-family:'Orbitron',sans-serif; font-size:3.35rem; font-weight:900; letter-spacing:5px; line-height:1;
        background: linear-gradient(180deg, #ffffff 15%, #b9e4ff 55%, #4fa9e8 100%);
        -webkit-background-clip:text; background-clip:text; color:transparent;
        filter: drop-shadow(0 0 22px rgba(56,189,248,0.75));
    }
    .hero-sub {
        font-family:'Orbitron',sans-serif; font-size:1.22rem; font-weight:700; letter-spacing:1.5px; margin-top:8px;
        background: linear-gradient(90deg, #c084fc 0%, #818cf8 45%, #38bdf8 100%);
        -webkit-background-clip:text; background-clip:text; color:transparent;
    }
    .hero-tag { color:#a9bed6; font-size:0.98rem; margin-top:10px; font-weight:600; letter-spacing:0.4px; }
    .hero-tag span { color:#38bdf8; font-weight:700; letter-spacing:2px; }
    .hero-pill {
        display:inline-block; margin-top:14px;
        background:rgba(16,185,129,0.16); border:1px solid rgba(16,185,129,0.6);
        color:#34d399; padding:6px 16px; border-radius:10px; font-size:0.92rem; font-weight:600;
    }
    .hero-pill b { color:#6ee7b7; }
    .threat-card {
        background:rgba(7, 17, 38, 0.82); border:1px solid rgba(56,189,248,0.55); border-radius:12px;
        padding:11px 16px; min-width:250px; backdrop-filter: blur(4px);
        box-shadow:0 0 22px rgba(56,189,248,0.22);
    }
    .tc-head { color:#7dd3fc; font-size:0.95rem; font-weight:700; }
    .tc-head b { color:#ffffff; font-size:1.05rem; }
    .tc-foot { color:#8ab4d8; font-size:0.8rem; margin-top:3px; display:flex; justify-content:space-between; align-items:center; }
    .tbars { letter-spacing:1px; color:#38bdf8; text-shadow:0 0 8px rgba(56,189,248,0.8); }

    .mcard-wrap { position:relative; filter: drop-shadow(0 0 16px var(--glow)); }
    .mcard {
        position:relative; overflow:hidden;
        background: linear-gradient(155deg, rgba(16, 33, 64, 0.92) 0%, rgba(7, 15, 33, 0.96) 55%, rgba(12, 25, 52, 0.93) 100%);
        clip-path: polygon(16px 0, 100% 0, 100% calc(100% - 16px), calc(100% - 16px) 100%, 0 100%, 0 16px);
        box-shadow: inset 0 0 0 1.4px var(--edge);
        padding: 13px 15px 15px 15px;
        min-height: 138px;
    }
    .mcard::after {
        content:""; position:absolute; top:0; left:16px; width:42%; height:2px;
        background: linear-gradient(90deg, var(--edge), transparent);
    }
    .mhead { display:flex; align-items:center; gap:9px; position:relative; z-index:2; }
    .micon {
        width:34px; height:34px; border-radius:9px; flex:none;
        display:flex; align-items:center; justify-content:center;
        background: var(--iconbg); border:1px solid var(--edge);
        box-shadow: 0 0 14px var(--glow);
    }
    .micon svg { width:19px; height:19px; }
    .mlabel { font-family:'Orbitron',sans-serif; font-size:0.73rem; font-weight:700; letter-spacing:1.1px; color:#dceaf7; }
    .mvalue {
        font-family:'Orbitron',sans-serif; font-size:1.85rem; font-weight:900; letter-spacing:1px;
        color:#ffffff; margin:7px 0 4px 2px; text-shadow:0 0 16px var(--glow); position:relative; z-index:2;
    }
    .mvalue.green { color:#34d399; font-size:1.65rem; text-shadow:0 0 18px rgba(16,185,129,0.8); }
    .msub { font-size:0.85rem; font-weight:600; position:relative; z-index:2; }
    .mgfx {
        position:absolute; right:4px; bottom:2px; width:102px; height:102px;
        object-fit:contain; mix-blend-mode:screen; opacity:0.95; pointer-events:none; z-index:1;
    }

    .panel-wrap { filter: drop-shadow(0 0 20px rgba(56,189,248,0.12)); }
    .panel {
        background: linear-gradient(165deg, rgba(13, 28, 56, 0.92) 0%, rgba(6, 13, 30, 0.96) 100%);
        clip-path: polygon(18px 0, 100% 0, 100% calc(100% - 18px), calc(100% - 18px) 100%, 0 100%, 0 18px);
        box-shadow: inset 0 0 0 1.4px rgba(56, 189, 248, 0.42);
        padding: 15px 17px 17px 17px;
        height: 100%;
    }
    .phead { display:flex; justify-content:space-between; align-items:center; margin-bottom:11px; }
    .ptitle { font-family:'Orbitron',sans-serif; font-size:0.82rem; font-weight:700; letter-spacing:1.2px; color:#e2e8f0; }
    .badge-live { color:#f43f5e; font-size:0.75rem; font-weight:800; letter-spacing:1px; display:flex; align-items:center; gap:6px; }
    .badge-live .dot { width:7px; height:7px; border-radius:50%; background:#f43f5e; box-shadow:0 0 9px #f43f5e; }
    .badge-chip {
        background:rgba(56,189,248,0.12); border:1px solid rgba(56,189,248,0.4);
        color:#7dd3fc; padding:2px 11px; border-radius:7px; font-size:0.74rem; font-weight:700;
    }
    .badge-link { color:#7dd3fc; font-size:0.8rem; font-weight:700; }

    .mapbox { position:relative; border-radius:11px; overflow:hidden; border:1px solid rgba(56,189,248,0.25); }
    .mapimg { width:100%; height:248px; object-fit:cover; display:block; opacity:0.96; }
    .maplegend {
        position:absolute; left:10px; bottom:10px;
        background:rgba(4, 10, 24, 0.72); border:1px solid rgba(56,189,248,0.3);
        border-radius:9px; padding:8px 12px; display:grid; grid-template-columns:1fr 1fr; gap:5px 14px;
    }
    .lg { display:flex; align-items:center; gap:7px; font-size:0.74rem; color:#c3d5e8; font-weight:600; }
    .lg i { width:9px; height:9px; border-radius:50%; display:inline-block; }

    .stat-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin-top:10px; }
    .stat-tile {
        background:rgba(12, 24, 48, 0.85); border:1px solid rgba(56,189,248,0.28);
        border-radius:9px; padding:8px 8px; display:flex; flex-direction:column; gap:1px;
    }
    .stat-tile .sv { font-family:'Orbitron',sans-serif; font-size:1.02rem; font-weight:800; color:#ffffff; display:flex; align-items:center; gap:7px; }
    .stat-tile .sl { color:#8fb0cf; font-size:0.72rem; font-weight:600; }
    .stat-tile svg { width:17px; height:17px; }

    .act-list { position:relative; padding-top:2px; }
    .act-list::before {
        content:""; position:absolute; left:80px; top:10px; bottom:12px; width:2px;
        background:linear-gradient(180deg, rgba(56,189,248,0.75), rgba(168,85,247,0.55));
    }
    .act-row { display:flex; align-items:flex-start; gap:12px; margin-bottom:13px; position:relative; }
    .act-time { width:52px; flex:none; color:#93a9c2; font-size:0.85rem; font-weight:700; padding-top:3px; font-family:'Share Tech Mono',monospace; }
    .act-icon {
        width:26px; height:26px; flex:none; border-radius:50%; z-index:1;
        display:flex; align-items:center; justify-content:center; font-size:0.78rem;
        background:#081226;
    }
    .act-text { color:#d5e4f2; font-size:0.88rem; font-weight:600; line-height:1.35; padding-top:3px; }

    [data-testid="stExpander"] {
        background: rgba(10, 22, 46, 0.85) !important;
        border: 1px solid rgba(56, 189, 248, 0.35) !important;
        border-radius: 12px !important;
    }
    .stCode { background: rgba(5, 12, 28, 0.9) !important; border:1px solid rgba(56,189,248,0.25) !important; }
    [data-testid="stTextInput"] input {
        background: rgba(7, 16, 34, 0.9) !important; border:1px solid rgba(56,189,248,0.35) !important;
        color:#e2e8f0 !important; border-radius:10px !important;
    }
    [data-testid="stTextInput"] input:focus { border-color:#38bdf8 !important; box-shadow:0 0 14px rgba(56,189,248,0.35) !important; }

    .subhead-bar {
        display:flex; align-items:center; gap:10px;
        background: linear-gradient(90deg, rgba(56,189,248,0.16), rgba(56,189,248,0.02));
        border:1px solid rgba(56,189,248,0.35); border-radius:11px;
        padding:11px 16px; margin-bottom:14px;
    }
    .subhead-bar .t { font-family:'Orbitron',sans-serif; font-size:0.95rem; font-weight:700; letter-spacing:1.1px; color:#e6f1fb; }

    .ai-card {
        background: linear-gradient(165deg, rgba(14, 30, 60, 0.95), rgba(6, 13, 30, 0.98));
        border: 1px solid rgba(56, 189, 248, 0.5);
        border-radius: 14px; padding: 16px 12px 12px 12px; text-align: center;
        box-shadow: 0 0 22px rgba(56, 189, 248, 0.22);
    }
    .ai-card .name { font-family:'Orbitron',sans-serif; font-size:0.82rem; color:#e2e8f0; font-weight:700; letter-spacing:1.5px; margin-top:8px; }
    .ai-card .on { color:#10b981; font-size:0.85rem; font-weight:700; margin:4px 0 2px 0; }
    .ai-card .mode { color:#64748b; font-size:0.72rem; }
    .wave { display:flex; align-items:flex-end; justify-content:center; gap:2px; height:26px; margin-top:9px; }
    .wave span {
        width:3px; border-radius:2px;
        background:linear-gradient(180deg, #34d399, #0e7a5f);
        box-shadow:0 0 5px rgba(16,185,129,0.6);
        animation: wv 1.2s ease-in-out infinite;
    }
    .wave span:nth-child(odd) { animation-delay:0.25s; }
    .wave span:nth-child(3n) { animation-delay:0.55s; }
    @keyframes wv { 0%,100% { transform:scaleY(0.55); } 50% { transform:scaleY(1.15); } }

    .login-wrap {
        background: linear-gradient(160deg, rgba(13, 28, 56, 0.95), rgba(5, 11, 26, 0.98));
        border: 1px solid rgba(56,189,248,0.45); border-radius:18px;
        padding: 30px 28px; text-align:center;
        box-shadow: 0 0 45px rgba(56,189,248,0.2);
    }

    /* ============ THEME POLISH : depth, glow & motion ============ */
    .stApp {
        background:
            radial-gradient(circle at 50% -8%, rgba(16,42,88,0.98) 0%, rgba(8,21,47,0.98) 34%, rgba(4,11,28,1) 66%, #01040c 100%),
            repeating-linear-gradient(0deg, rgba(56,189,248,0.045) 0 1px, transparent 1px 46px),
            repeating-linear-gradient(90deg, rgba(56,189,248,0.045) 0 1px, transparent 1px 46px) !important;
        background-attachment: fixed;
    }

    @keyframes blink { 0%,100% { opacity:1; } 50% { opacity:0.35; } }
    @keyframes ping { 0% { transform:scale(0.55); opacity:0.85; } 100% { transform:scale(3.4); opacity:0; } }
    @keyframes sweepMove { 0% { transform:translateX(-160px); } 100% { transform:translateX(1150px); } }
    @keyframes heroScan { 0% { transform:translateX(-60%); } 60%,100% { transform:translateX(330%); } }
    @keyframes valGlow { 0%,100% { text-shadow:0 0 14px var(--glow), 0 0 28px var(--glow); } 50% { text-shadow:0 0 26px var(--glow), 0 0 52px var(--glow); } }
    @keyframes hbRun { to { stroke-dashoffset:-120; } }
    @keyframes tbarsGlow { 0%,100% { text-shadow:0 0 8px rgba(56,189,248,0.8); opacity:0.85; } 50% { text-shadow:0 0 18px rgba(56,189,248,1); opacity:1; } }

    .badge-live .dot, .online-pill .dot { animation: blink 1.3s ease-in-out infinite; }
    .live-dot { animation: blink 1.5s ease-in-out infinite; }
    .hb path { stroke-dasharray:56; animation: hbRun 1.8s linear infinite; }
    .mvalue { animation: valGlow 3.4s ease-in-out infinite; }
    .tbars { animation: tbarsGlow 2.4s ease-in-out infinite; }

    .hero { box-shadow: 0 0 45px rgba(56,189,248,0.18), inset 0 0 90px rgba(2,6,20,0.5); }
    .hero-scan {
        position:absolute; top:0; bottom:0; left:-30%; width:36%;
        background:linear-gradient(105deg, transparent 0%, rgba(125,211,252,0.13) 48%, rgba(125,211,252,0.02) 62%, transparent 100%);
        animation: heroScan 8s ease-in-out infinite; pointer-events:none; z-index:3;
    }

    .panel { position:relative; }
    .panel::before {
        content:""; position:absolute; inset:0; pointer-events:none;
        background: repeating-linear-gradient(0deg, rgba(125,211,252,0.03) 0 1px, transparent 1px 3px);
    }
    .panel::after {
        content:""; position:absolute; top:0; left:18px; width:72px; height:2px; pointer-events:none;
        background:linear-gradient(90deg, #38bdf8, #a855f7 60%, transparent); box-shadow:0 0 12px rgba(56,189,248,0.8);
    }
    .mcard::before {
        content:""; position:absolute; inset:0; pointer-events:none; z-index:0;
        background: linear-gradient(180deg, rgba(125,211,252,0.07) 0%, transparent 38%),
                    repeating-linear-gradient(0deg, rgba(125,211,252,0.025) 0 1px, transparent 1px 3px);
    }

    .mapfx { position:absolute; inset:0; overflow:hidden; pointer-events:none; }
    .mapfx .hgrid {
        position:absolute; inset:0;
        background: repeating-linear-gradient(0deg, rgba(56,189,248,0.06) 0 1px, transparent 1px 26px),
                    repeating-linear-gradient(90deg, rgba(56,189,248,0.06) 0 1px, transparent 1px 26px);
    }
    .mapfx .sweep {
        position:absolute; top:0; bottom:0; width:150px;
        background:linear-gradient(90deg, transparent, rgba(56,189,248,0.18), rgba(56,189,248,0.02), transparent);
        animation: sweepMove 7s linear infinite;
    }
    .hot {
        position:absolute; width:10px; height:10px; border-radius:50%;
        background:var(--c); box-shadow:0 0 12px var(--c), 0 0 26px var(--c);
    }
    .hot::before, .hot::after {
        content:""; position:absolute; inset:-3px; border-radius:50%;
        border:1.5px solid var(--c); animation: ping 2.6s ease-out infinite;
    }
    .hot::after { animation-delay:1.3s; }

    [data-testid="stExpander"]:hover {
        border-color: rgba(56,189,248,0.6) !important;
        box-shadow: 0 0 18px rgba(56,189,248,0.15);
    }
    [data-testid="stAlert"] {
        border-radius: 11px !important;
        box-shadow: 0 0 16px rgba(56,189,248,0.10);
        font-family: 'Rajdhani', sans-serif !important;
    }
    .stat-tile { transition: all 0.2s ease; }
    .stat-tile:hover { border-color: rgba(56,189,248,0.55); box-shadow: 0 0 16px rgba(56,189,248,0.18); }

    /* ============ THEME POLISH II : HUD corners, float & shine ============ */
    @keyframes gfxFloat { 0%,100% { transform:translateY(0) scale(1); } 50% { transform:translateY(-6px) scale(1.03); } }
    @keyframes titleShine { 0% { background-position:220% 50%; } 60%,100% { background-position:-40% 50%; } }
    @keyframes emblemFloat { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-5px); } }
    @keyframes glowPulse {
        0%,100% { box-shadow:0 0 26px rgba(56,189,248,0.22), inset 0 0 26px rgba(56,189,248,0.08); }
        50% { box-shadow:0 0 40px rgba(56,189,248,0.45), inset 0 0 32px rgba(56,189,248,0.13); }
    }
    @keyframes fadeSlide { 0% { opacity:0; transform:translateY(7px); } 100% { opacity:1; transform:translateY(0); } }
    @keyframes twinkle { 0%,100% { opacity:0.55; } 50% { opacity:1; text-shadow:0 0 16px #38bdf8; } }
    @keyframes loginShine { 0% { transform:translateX(-80%) skewX(-18deg); } 60%,100% { transform:translateX(340%) skewX(-18deg); } }
    @keyframes particleDrift { 0% { background-position: 0 0, 0 0, 0 0; } 100% { background-position: 30px -70px, -46px -120px, 66px -52px; } }

    /* HUD corner brackets (on the square corners of beveled panels/cards) */
    .panel::before {
        background:
            linear-gradient(rgba(56,189,248,0.75), rgba(56,189,248,0.75)) 100% 0 / 20px 2px no-repeat,
            linear-gradient(rgba(56,189,248,0.75), rgba(56,189,248,0.75)) 100% 0 / 2px 20px no-repeat,
            linear-gradient(rgba(168,85,247,0.7), rgba(168,85,247,0.7)) 0 100% / 20px 2px no-repeat,
            linear-gradient(rgba(168,85,247,0.7), rgba(168,85,247,0.7)) 0 100% / 2px 20px no-repeat,
            repeating-linear-gradient(0deg, rgba(125,211,252,0.03) 0 1px, transparent 1px 3px);
    }
    .mcard::before {
        background:
            linear-gradient(rgba(125,211,252,0.55), rgba(125,211,252,0.55)) 100% 0 / 16px 2px no-repeat,
            linear-gradient(rgba(125,211,252,0.55), rgba(125,211,252,0.55)) 100% 0 / 2px 16px no-repeat,
            linear-gradient(rgba(125,211,252,0.55), rgba(125,211,252,0.55)) 0 100% / 16px 2px no-repeat,
            linear-gradient(rgba(125,211,252,0.55), rgba(125,211,252,0.55)) 0 100% / 2px 16px no-repeat,
            linear-gradient(180deg, rgba(125,211,252,0.07) 0%, transparent 38%),
            repeating-linear-gradient(0deg, rgba(125,211,252,0.025) 0 1px, transparent 1px 3px);
    }

    /* Hero: drifting light particles + glowing bottom edge */
    .hero::before {
        content:""; position:absolute; inset:0; pointer-events:none; z-index:2;
        background:
            radial-gradient(circle, rgba(125,211,252,0.5) 0 1.5px, transparent 2px) 12% 30% / 190px 190px repeat,
            radial-gradient(circle, rgba(168,85,247,0.45) 0 1.5px, transparent 2px) 62% 70% / 250px 250px repeat,
            radial-gradient(circle, rgba(56,189,248,0.4) 0 1px, transparent 2px) 40% 55% / 160px 160px repeat;
        animation: particleDrift 18s linear infinite;
        opacity:0.55;
    }
    .hero::after {
        content:""; position:absolute; left:0; right:0; bottom:0; height:3px; z-index:2;
        background:linear-gradient(90deg, transparent, rgba(56,189,248,0.8) 25%, rgba(168,85,247,0.8) 65%, transparent);
        box-shadow:0 0 18px rgba(56,189,248,0.6);
    }

    /* Title shine + twinkle tagline + floating card graphics */
    .hero-title {
        background: linear-gradient(100deg, #ffffff 12%, #b9e4ff 38%, #ffffff 50%, #b9e4ff 58%, #4fa9e8 100%);
        background-size: 220% 100%;
        -webkit-background-clip:text; background-clip:text; color:transparent;
        animation: titleShine 7s ease-in-out infinite;
    }
    .tagline .dt { animation: twinkle 2.2s ease-in-out infinite; }
    .mgfx { animation: gfxFloat 5.5s ease-in-out infinite; }

    /* Logo emblem breathing + AI card glow */
    .logo-stage { animation: glowPulse 4.2s ease-in-out infinite; }
    .logo-stage svg.emblem { animation: emblemFloat 4.5s ease-in-out infinite; }
    .ai-card { animation: glowPulse 5s ease-in-out infinite; }

    /* Activity feed entrance + icon pulse rings */
    .act-row { animation: fadeSlide 0.45s ease both; }
    .act-icon { position:relative; }
    .act-icon::after {
        content:""; position:absolute; inset:-2px; border-radius:50%;
        border:1.5px solid currentColor; opacity:0.4;
        animation: pingSoft 3.2s ease-out infinite;
    }
    @keyframes pingSoft { 0% { transform:scale(0.7); opacity:0.55; } 100% { transform:scale(2.1); opacity:0; } }

    /* Login card sweep */
    .login-wrap { position:relative; overflow:hidden; animation: glowPulse 5.2s ease-in-out infinite; }
    .login-wrap::after {
        content:""; position:absolute; top:0; bottom:0; left:-30%; width:26%;
        background:linear-gradient(105deg, transparent, rgba(125,211,252,0.14), transparent);
        animation: loginShine 7s ease-in-out infinite; pointer-events:none;
    }

    /* Sidebar nav icon glow */
    [data-testid="stSidebar"] .stButton > button svg { filter: drop-shadow(0 0 6px rgba(56,189,248,0.45)); }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] svg { filter: drop-shadow(0 0 8px rgba(255,255,255,0.7)); }

    /* Sub-page header accent bar */
    .subhead-bar { position:relative; overflow:hidden; }
    .subhead-bar::before {
        content:""; position:absolute; left:0; top:0; bottom:0; width:4px;
        background:linear-gradient(180deg, #38bdf8, #a855f7);
        box-shadow:0 0 12px rgba(56,189,248,0.7);
    }

    /* Panel hover lift */
    .panel-wrap { transition: filter 0.25s ease; }
    .panel-wrap:hover { filter: drop-shadow(0 0 28px rgba(56,189,248,0.22)); }
    .mcard-wrap { transition: filter 0.25s ease; }
    .mcard-wrap:hover { filter: drop-shadow(0 0 22px var(--glow)); }

    /* HUD scrollbars */
    ::-webkit-scrollbar { width:9px; height:9px; }
    ::-webkit-scrollbar-track { background: rgba(6,13,30,0.85); }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, rgba(56,189,248,0.55), rgba(168,85,247,0.45));
        border-radius:9px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, rgba(56,189,248,0.85), rgba(168,85,247,0.65));
    }

    /* ============ THEME POLISH III : "BEDAR QUANTUM" SIGNATURE IDENTITY ============ */

    /* 1. Living aurora backdrop + film grain */
    .stApp {
        background:
            radial-gradient(1100px 620px at 12% 4%, rgba(109,40,217,0.20) 0%, transparent 58%),
            radial-gradient(1000px 640px at 88% 12%, rgba(8,145,178,0.18) 0%, transparent 58%),
            radial-gradient(1200px 700px at 50% 112%, rgba(147,51,234,0.16) 0%, transparent 60%),
            repeating-linear-gradient(0deg, rgba(56,189,248,0.035) 0 1px, transparent 1px 46px),
            repeating-linear-gradient(90deg, rgba(56,189,248,0.035) 0 1px, transparent 1px 46px),
            linear-gradient(180deg, #071229 0%, #040b1c 55%, #02060f 100%) !important;
        background-attachment: fixed;
        animation: auroraDrift 38s ease-in-out infinite;
    }
    @keyframes auroraDrift {
        0%   { background-position: 0 0, 100% 0, 50% 100%, 0 0, 0 0, 0 0; }
        50%  { background-position: 6% 8%, 92% 10%, 44% 94%, 0 0, 0 0, 0 0; }
        100% { background-position: 0 0, 100% 0, 50% 100%, 0 0, 0 0, 0 0; }
    }
    .stApp::before {
        content:""; position:fixed; inset:0; z-index:9999; pointer-events:none; opacity:0.05;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)'/%3E%3C/svg%3E");
    }

    /* 2. Hexagon quantum badges for metric card icons */
    .micon {
        clip-path: polygon(26% 3%, 74% 3%, 98% 50%, 74% 97%, 26% 97%, 2% 50%);
        border: none !important;
        background: linear-gradient(150deg, var(--edge) 0%, var(--iconbg) 55%) !important;
        filter: drop-shadow(0 0 10px var(--glow));
    }

    /* 3. Rotating quantum energy ring behind the logo emblem */
    .logo-stage::after {
        content:""; position:absolute; left:50%; top:1px; width:138px; height:138px; z-index:0;
        transform: translateX(-50%);
        background: conic-gradient(from 0deg, transparent 0 38%, rgba(56,189,248,0.7) 47%, rgba(168,85,247,0.7) 54%, transparent 63%);
        border-radius:50%;
        -webkit-mask: radial-gradient(circle, transparent 62px, #000 64px, #000 66.5px, transparent 68.5px);
        mask: radial-gradient(circle, transparent 62px, #000 64px, #000 66.5px, transparent 68.5px);
        animation: spinRing 9s linear infinite;
    }
    @keyframes spinRing { to { transform: translateX(-50%) rotate(360deg); } }

    /* 4. (status ticker removed per CISO request) */

    /* 5. Chromatic quantum glow on metric values */
    @keyframes valGlow {
        0%,100% { text-shadow: 2px 0 2px rgba(168,85,247,0.22), -2px 0 2px rgba(34,211,238,0.22), 0 0 16px var(--glow), 0 0 30px var(--glow); }
        50% { text-shadow: 2px 0 3px rgba(168,85,247,0.30), -2px 0 3px rgba(34,211,238,0.30), 0 0 28px var(--glow), 0 0 54px var(--glow); }
    }

    /* 6. Hero viewfinder brackets (over the particle layer) */
    .hero::before {
        background:
            linear-gradient(rgba(56,189,248,0.85), rgba(56,189,248,0.85)) 0 0 / 26px 2px no-repeat,
            linear-gradient(rgba(56,189,248,0.85), rgba(56,189,248,0.85)) 0 0 / 2px 26px no-repeat,
            linear-gradient(rgba(56,189,248,0.85), rgba(56,189,248,0.85)) 100% 0 / 26px 2px no-repeat,
            linear-gradient(rgba(56,189,248,0.85), rgba(56,189,248,0.85)) 100% 0 / 2px 26px no-repeat,
            linear-gradient(rgba(168,85,247,0.85), rgba(168,85,247,0.85)) 0 100% / 26px 2px no-repeat,
            linear-gradient(rgba(168,85,247,0.85), rgba(168,85,247,0.85)) 0 100% / 2px 26px no-repeat,
            linear-gradient(rgba(168,85,247,0.85), rgba(168,85,247,0.85)) 100% 100% / 26px 2px no-repeat,
            linear-gradient(rgba(168,85,247,0.85), rgba(168,85,247,0.85)) 100% 100% / 2px 26px no-repeat,
            radial-gradient(circle, rgba(125,211,252,0.5) 0 1.5px, transparent 2px) 12% 30% / 190px 190px repeat,
            radial-gradient(circle, rgba(168,85,247,0.45) 0 1.5px, transparent 2px) 62% 70% / 250px 250px repeat,
            radial-gradient(circle, rgba(56,189,248,0.4) 0 1px, transparent 2px) 40% 55% / 160px 160px repeat;
        animation: particleDrift 18s linear infinite;
        opacity:0.6;
    }
    .hero-title { filter: drop-shadow(0 0 22px rgba(56,189,248,0.75)) drop-shadow(2px 1px 0 rgba(168,85,247,0.28)); }

    /* 7. Flowing energy timeline in recent activity */
    .act-list::before {
        background: linear-gradient(180deg, rgba(56,189,248,0.95), rgba(168,85,247,0.8), rgba(56,189,248,0.95));
        background-size:100% 220%;
        animation: lineFlow 4.5s linear infinite;
    }
    @keyframes lineFlow { 0% { background-position:0 0; } 100% { background-position:0 -220%; } }

    /* 8. Chamfered "quantum frame" geometry */
    .subhead-bar {
        clip-path: polygon(14px 0, 100% 0, 100% calc(100% - 14px), calc(100% - 14px) 100%, 0 100%, 0 14px);
    }
    .subhead-bar .t {
        background: linear-gradient(90deg, #e0f2fe, #7dd3fc 40%, #c084fc);
        -webkit-background-clip:text; background-clip:text; color:transparent;
    }
    [data-testid="stExpander"] {
        clip-path: polygon(12px 0, 100% 0, 100% calc(100% - 12px), calc(100% - 12px) 100%, 0 100%, 0 12px);
    }
    .login-wrap {
        clip-path: polygon(20px 0, 100% 0, 100% calc(100% - 20px), calc(100% - 20px) 100%, 0 100%, 0 20px);
    }

    /* ============ THEME POLISH IV : INSANE LEVEL ============ */

    /* 1. (scanner beam removed per CISO request) */
    .stApp::before {
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)'/%3E%3C/svg%3E"),
            radial-gradient(ellipse at center, transparent 52%, rgba(1,4,12,0.55) 100%);
    }

    /* 2. Kinetic hero title — letters float with individual glow */
    .hero-title span {
        display:inline-block;
        background: linear-gradient(180deg, #ffffff 12%, #b9e4ff 52%, #4fa9e8 100%);
        -webkit-background-clip:text; background-clip:text; color:transparent;
        animation: letterFloat 3.4s ease-in-out infinite;
    }
    .hero-title span:nth-child(2) { animation-delay:0.18s; }
    .hero-title span:nth-child(3) { animation-delay:0.36s; }
    .hero-title span:nth-child(4) { animation-delay:0.54s; }
    .hero-title span:nth-child(5) { animation-delay:0.72s; }
    @keyframes letterFloat {
        0%,100% { transform:translateY(0) scale(1); filter:drop-shadow(0 0 10px rgba(56,189,248,0.55)); }
        50% { transform:translateY(-5px) scale(1.05); filter:drop-shadow(0 0 20px rgba(56,189,248,0.95)) drop-shadow(1px 0 0 rgba(168,85,247,0.5)); }
    }

    /* 3. Periodic glitch on the subtitle */
    .hero-sub { animation: glitchFx 9s linear infinite; }
    @keyframes glitchFx {
        0%, 91%, 100% { transform:translate(0,0) skewX(0); filter:none; }
        92% { transform:translate(-2px,1px) skewX(-2.5deg); filter:hue-rotate(30deg); }
        93.5% { transform:translate(2px,-1px) skewX(2.5deg); filter:hue-rotate(-30deg); }
        95% { transform:translate(-1px,0) skewX(-1deg); filter:hue-rotate(15deg); }
        96.5% { transform:translate(1px,1px) skewX(1deg); }
        98% { transform:translate(0,0); }
    }

    /* 4. 3D tilt + rotating conic energy edge on metric cards */
    .mcard-wrap { transition: filter 0.25s ease, transform 0.35s ease; }
    .mcard-wrap:hover {
        filter: drop-shadow(0 0 28px var(--glow));
        transform: perspective(750px) rotateX(4deg) rotateY(-5deg) translateY(-6px);
    }
    .mcard-wrap::before {
        content:""; position:absolute; inset:-3px; z-index:-1;
        background: conic-gradient(from 0deg, transparent 0 30%, var(--edge) 46%, transparent 62%, transparent 100%);
        animation: spinEdge 7s linear infinite;
        opacity:0.85;
    }
    @keyframes spinEdge { to { transform: rotate(360deg); } }

    /* 5. Live radar: rotating sweep wedge + pulsing range rings on the map */
    .mapfx::after {
        content:""; position:absolute; left:50%; top:50%; width:300px; height:300px;
        transform:translate(-50%,-50%);
        background: conic-gradient(from 0deg, rgba(56,189,248,0.32) 0 10deg, transparent 12deg 360deg);
        border-radius:50%;
        animation: radarSpin 11s linear infinite;
        opacity:0.55;
    }
    @keyframes radarSpin { to { transform:translate(-50%,-50%) rotate(360deg); } }
    .mapfx::before {
        content:""; position:absolute; left:50%; top:50%; width:340px; height:340px;
        transform:translate(-50%,-50%);
        border-radius:50%;
        background: radial-gradient(circle, transparent 88px, rgba(56,189,248,0.18) 89px, transparent 91px,
                    transparent 128px, rgba(56,189,248,0.14) 129px, transparent 131px,
                    transparent 168px, rgba(56,189,248,0.10) 169px, transparent 171px);
        animation: ringPulse 5s ease-in-out infinite;
    }
    @keyframes ringPulse {
        0%,100% { opacity:0.6; transform:translate(-50%,-50%) scale(1); }
        50% { opacity:1; transform:translate(-50%,-50%) scale(1.05); }
    }

    /* 6. Energy sheen sweeping across primary buttons */
    .stButton > button[kind="primary"] { position:relative; overflow:hidden; }
    .stButton > button[kind="primary"]::before {
        content:""; position:absolute; top:0; bottom:0; left:-40%; width:28%;
        background:linear-gradient(105deg, transparent, rgba(255,255,255,0.28), transparent);
        animation: loginShine 5s ease-in-out infinite; pointer-events:none;
    }

    /* 7. AI agent orbits breathing */
    .ai-card svg ellipse { animation: orbitPulse 3.2s ease-in-out infinite; }
    .ai-card svg ellipse:nth-of-type(2) { animation-delay:0.7s; }
    .ai-card svg ellipse:nth-of-type(3) { animation-delay:1.4s; }
    @keyframes orbitPulse { 0%,100% { opacity:0.65; } 50% { opacity:1; } }

    /* 8. (ticker glow removed per CISO request) */

    /* 9. Sidebar drifting micro-particles */
    [data-testid="stSidebar"] {
        background:
            radial-gradient(circle, rgba(56,189,248,0.10) 0 1px, transparent 1.5px) 0 0 / 130px 130px repeat,
            radial-gradient(circle, rgba(168,85,247,0.08) 0 1px, transparent 1.5px) 40px 60px / 170px 170px repeat,
            linear-gradient(180deg, rgba(4,11,26,0.99) 0%, rgba(2,7,18,1) 100%) !important;
        animation: sideDrift 26s linear infinite;
    }
    @keyframes sideDrift { 0% { background-position: 0 0, 0 0, 0 0; } 100% { background-position: 0 130px, 0 170px, 0 0; } }

    /* 10. Nav active pill: sliding light sweep */
    [data-testid="stSidebar"] .stButton > button[kind="primary"] { overflow:hidden; position:relative; }
    [data-testid="stSidebar"] .stButton > button[kind="primary"]::before {
        content:""; position:absolute; top:0; bottom:0; left:-45%; width:32%;
        background:linear-gradient(105deg, transparent, rgba(255,255,255,0.3), transparent);
        animation: loginShine 4.2s ease-in-out infinite; pointer-events:none;
    }

    /* ============ THEME POLISH V : GRAND FINALE ============ */

    /* 1. (boot sequence removed per CISO request) */

    /* 2. Live alert toasts (rotating SOC popups, bottom-right) */
    .toast-stack {
        position:fixed; right:22px; top:96px; z-index:9990;
        width:330px; height:110px;
        pointer-events:none;
    }
    .toast {
        position:absolute; right:0; top:0;
        background: linear-gradient(120deg, rgba(10,22,46,0.96), rgba(6,13,30,0.98));
        border:1px solid var(--tc); border-left-width:4px;
        border-radius:10px; padding:11px 16px; min-width:300px;
        box-shadow:0 0 22px rgba(0,0,0,0.5), 0 0 18px var(--tg);
        font-family:'Rajdhani',sans-serif; color:#d7e6f5; font-size:0.88rem; font-weight:600; line-height:1.4;
        opacity:0; transform:translateX(120%);
        animation: toastCycle 15s ease-in-out infinite;
    }
    .toast b { color: var(--tc); letter-spacing:0.8px; }
    @keyframes toastCycle {
        0% { opacity:0; transform:translateX(120%); }
        6% { opacity:1; transform:translateX(0); }
        28% { opacity:1; transform:translateX(0); }
        34% { opacity:0; transform:translateX(120%); }
        100% { opacity:0; transform:translateX(120%); }
    }

    /* 3. Entrance choreography for all column groups */
    @keyframes riseIn { 0% { opacity:0; transform:translateY(20px) scale(0.985); } 100% { opacity:1; transform:translateY(0) scale(1); } }
    [data-testid="stHorizontalBlock"] > div { animation: riseIn 0.55s cubic-bezier(0.2,0.7,0.2,1) both; }
    [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay:0.09s; }
    [data-testid="stHorizontalBlock"] > div:nth-child(3) { animation-delay:0.18s; }
    [data-testid="stHorizontalBlock"] > div:nth-child(4) { animation-delay:0.27s; }
    [data-testid="stHorizontalBlock"] > div:nth-child(5) { animation-delay:0.36s; }

    /* 4. Sidebar system vitals */
    .vitals {
        background: linear-gradient(165deg, rgba(14,30,60,0.9), rgba(6,13,30,0.96));
        border:1px solid rgba(56,189,248,0.4); border-radius:12px;
        padding:11px 13px;
    }
    .vitals .vtitle {
        font-family:'Orbitron',sans-serif; font-size:0.62rem; letter-spacing:2px;
        color:#7dd3fc; margin-bottom:8px; text-shadow:0 0 10px rgba(56,189,248,0.5);
    }
    .vitals .vrow { display:flex; align-items:center; gap:8px; margin:6px 0; font-size:0.66rem; color:#93a9c2; letter-spacing:1px; }
    .vitals .vrow span { width:92px; flex:none; }
    .vitals .vrow i { flex:1; height:5px; border-radius:5px; background:rgba(56,189,248,0.15); overflow:hidden; }
    .vitals .vrow i b {
        display:block; height:100%; border-radius:5px;
        background:linear-gradient(90deg, #38bdf8, #a855f7);
        box-shadow:0 0 10px rgba(56,189,248,0.7);
        animation: vitBar 3.2s ease-in-out infinite alternate;
    }
    .vitals .vrow em { width:34px; text-align:right; color:#7dd3fc; font-style:normal; font-weight:700; }
    @keyframes vitBar { 0% { filter:brightness(0.85) saturate(0.9); } 100% { filter:brightness(1.45) saturate(1.25); } }

    /* 5. Micro-delight: button press + expander content fade */
    .stButton > button:active { transform: scale(0.97); }
    [data-testid="stExpander"] .streamlit-expanderContent { animation: fadeSlide 0.4s ease both; }

    /* ============ AGENT BRAIN : live reasoning stream ============ */
    .brain-panel { box-shadow: inset 0 0 0 1.4px rgba(168,85,247,0.5); }
    .brain-card {
        position:relative;
        background: linear-gradient(120deg, rgba(17,29,58,0.9), rgba(9,17,38,0.95));
        border:1px solid rgba(168,85,247,0.35);
        border-left:3px solid #a855f7;
        border-radius:11px; padding:12px 15px; margin-bottom:11px;
        animation: fadeSlide 0.5s ease both;
    }
    .brain-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; flex-wrap:wrap; gap:6px; }
    .brain-id { font-family:'Orbitron',sans-serif; font-size:0.72rem; letter-spacing:1.5px; color:#c084fc; text-shadow:0 0 12px rgba(168,85,247,0.6); }
    .brain-meta { font-size:0.76rem; color:#8fa8c8; font-family:'Share Tech Mono',monospace; }
    .brain-bar { height:4px; border-radius:4px; background:rgba(168,85,247,0.15); overflow:hidden; margin:2px 0 10px; }
    .brain-bar i { display:block; height:100%; border-radius:4px; box-shadow:0 0 12px rgba(168,85,247,0.7); }
    .brain-steps { display:flex; flex-direction:column; gap:6px; }
    .bstep { display:flex; gap:10px; align-items:flex-start; font-size:0.82rem; color:#cfe0f2; line-height:1.45; }
    .bstep .sicon {
        width:24px; height:24px; flex:none; border-radius:7px;
        display:flex; align-items:center; justify-content:center; font-size:0.72rem;
        background:rgba(168,85,247,0.12); border:1px solid rgba(168,85,247,0.4);
    }
    .bstep b {
        display:block; font-family:'Orbitron',sans-serif; font-size:0.6rem;
        letter-spacing:2px; margin-bottom:1px;
    }
    .s-obs b { color:#7dd3fc; } .s-obs .sicon { background:rgba(56,189,248,0.12); border-color:rgba(56,189,248,0.45); }
    .s-rea b { color:#c084fc; }
    .s-dec b { color:#fbbf24; } .s-dec .sicon { background:rgba(251,191,36,0.10); border-color:rgba(251,191,36,0.4); }
    .s-act b { color:#34d399; } .s-act .sicon { background:rgba(16,185,129,0.12); border-color:rgba(16,185,129,0.45); }
    .s-lrn b { color:#f472b6; } .s-lrn .sicon { background:rgba(244,114,182,0.10); border-color:rgba(244,114,182,0.4); }
    .brain-foot {
        margin-top:11px; padding-top:9px; border-top:1px solid rgba(168,85,247,0.25);
        font-family:'Share Tech Mono',monospace; font-size:0.68rem; letter-spacing:1.6px; color:#8fa8c8;
    }

    /* ============ EVOLUTION CURVE : self-improvement proof ============ */
    .evo-panel { box-shadow: inset 0 0 0 1.4px rgba(16,185,129,0.5); }
    .evo-stats { display:grid; grid-template-columns:repeat(4,1fr); gap:8px; margin:2px 0 10px; }
    .evo-tile {
        background:rgba(12,24,48,0.85); border:1px solid rgba(16,185,129,0.3);
        border-radius:9px; padding:8px 10px;
    }
    .evo-tile em {
        display:block; font-style:normal; font-family:'Orbitron',sans-serif;
        font-size:0.56rem; letter-spacing:1.6px; color:#6ee7b7; margin-bottom:2px;
    }
    .evo-tile b { font-family:'Orbitron',sans-serif; font-size:1.05rem; color:#ffffff; }
    .evo-tile.big b { font-size:1.35rem; color:#34d399; text-shadow:0 0 14px rgba(16,185,129,0.7); }
    .evo-foot {
        margin-top:9px; font-family:'Share Tech Mono',monospace; font-size:0.7rem;
        letter-spacing:1.4px; color:#8fa8c8;
    }
    .evo-foot b { color:#34d399; }

    /* ============ CISO REPORT : one-click executive export ============ */
    .rpt-panel { box-shadow: inset 0 0 0 1.4px rgba(251,191,36,0.45); }
    .rpt-line { color:#a9bed6; font-size:0.88rem; line-height:1.55; font-weight:600; }

    /* ============ ATTACK DRILL : live red-team demo ============ */
    .drill-panel { box-shadow: inset 0 0 0 1.4px rgba(244,63,94,0.5); }
    .drill-banner {
        text-align:center; font-family:'Orbitron',sans-serif; font-size:1.15rem; font-weight:900;
        letter-spacing:2.5px; color:#34d399; padding:14px; margin-bottom:8px;
        background:linear-gradient(90deg, rgba(16,185,129,0.16), rgba(16,185,129,0.05));
        border:1px solid rgba(16,185,129,0.5); border-radius:11px;
        text-shadow:0 0 22px rgba(16,185,129,0.7);
    }
    .drill-meta {
        text-align:center; font-family:'Share Tech Mono',monospace; font-size:0.72rem;
        letter-spacing:1.6px; color:#8fa8c8; margin-bottom:12px;
    }
    .drill-meta b { color:#7dd3fc; }
    .dlist { display:flex; flex-direction:column; gap:8px; }
    .dstep {
        display:flex; gap:11px; align-items:flex-start;
        background:rgba(15,27,54,0.75); border-left:3px solid #f43f5e;
        border-radius:9px; padding:10px 13px;
        animation: fadeSlide 0.5s ease both;
    }
    .dstep .dsicon {
        width:28px; height:28px; flex:none; border-radius:8px;
        display:flex; align-items:center; justify-content:center; font-size:0.9rem;
        background:rgba(244,63,94,0.12); border:1px solid rgba(244,63,94,0.4);
    }
    .dsbody { min-width:0; }
    .dstitle { font-family:'Orbitron',sans-serif; font-size:0.68rem; letter-spacing:1.6px; color:#e2e8f0; }
    .dstime { color:#7dd3fc; font-family:'Share Tech Mono',monospace; letter-spacing:1px; margin-left:8px; }
    .dsdetail { color:#a9bed6; font-size:0.84rem; line-height:1.5; margin-top:3px; overflow-wrap:break-word; }

    /* ============ ASK BEDAR : floating chat widget ============ */
    [data-testid="stPopover"],
    [data-testid="stElementContainer"]:has([data-testid="stPopover"]) {
        position:fixed; right:26px; bottom:26px; z-index:9995;
    }
    [data-baseweb="popover"],
    [data-testid="stPopoverContent"] {
        width:min(600px, calc(100vw - 48px)) !important;
        min-width:0 !important;
        max-height:none !important; overflow:visible !important;
    }
    [data-baseweb="popover"] > div { max-height:none !important; overflow:visible !important; }

    /* cute circular launcher: glossy chat bubble + orbit ring + floating bob */
    [data-testid="stPopover"] { animation: launcherBob 3.4s ease-in-out infinite; }
    [data-testid="stPopover"]::before {
        content:""; position:absolute; left:50%; top:50%; width:92px; height:92px;
        transform:translate(-50%,-50%); border-radius:50%;
        border:2px dashed rgba(125,211,252,0.55);
        animation: launcherRing 10s linear infinite; pointer-events:none; z-index:-1;
    }
    [data-testid="stPopover"] button {
        width:72px !important; height:72px !important; min-width:72px !important;
        padding:0 !important;
        border-radius:50% !important;
        background:
            radial-gradient(circle at 32% 26%, rgba(255,255,255,0.38) 0%, transparent 45%),
            linear-gradient(140deg, #22d3ee 0%, #3b82f6 48%, #8b5cf6 100%) !important;
        border:2px solid rgba(125,211,252,0.85) !important;
        font-size:0 !important; color:transparent !important;
        display:flex !important; align-items:center; justify-content:center;
        position:relative !important; overflow:visible !important;
        box-shadow:0 0 38px rgba(56,189,248,0.8), 0 0 80px rgba(124,58,237,0.35), 0 14px 30px rgba(0,0,0,0.5) !important;
        animation: launcherPulse 2.8s ease-in-out infinite;
        transition:all 0.25s ease;
    }
    [data-testid="stPopover"] button svg { display:none !important; }
    [data-testid="stPopover"] button::before {
        content:""; position:absolute; left:50%; top:50%; transform:translate(-50%,-50%);
        width:36px; height:36px;
        background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect x='8' y='10' width='48' height='36' rx='13' fill='white'/%3E%3Cpath d='M22 45 L15 58 L34 45 Z' fill='white'/%3E%3Ccircle cx='22' cy='28' r='4' fill='%237c3aed'/%3E%3Ccircle cx='32' cy='28' r='4' fill='%233b82f6'/%3E%3Ccircle cx='42' cy='28' r='4' fill='%2322d3ee'/%3E%3C/svg%3E") center/contain no-repeat;
        filter:drop-shadow(0 2px 6px rgba(0,0,0,0.35));
    }
    [data-testid="stPopover"] button:hover { transform:translateY(-5px) scale(1.1); }
    [data-testid="stPopover"] button::after {
        content:""; position:absolute; right:3px; top:3px; width:15px; height:15px;
        border-radius:50%; background:#22c55e; border:2px solid #072033;
        box-shadow:0 0 12px #22c55e;
    }
    [data-baseweb="popover"] button {
        min-height:44px !important; border-radius:12px !important;
        white-space:nowrap !important;
        font-family:'Rajdhani',sans-serif !important;
        font-size:0.86rem !important; font-weight:700 !important; letter-spacing:0.5px !important;
    }
    @keyframes launcherPulse {
        0%,100% { box-shadow:0 0 34px rgba(56,189,248,0.75), 0 0 80px rgba(124,58,237,0.3), 0 14px 30px rgba(0,0,0,0.5); }
        50% { box-shadow:0 0 62px rgba(124,58,237,0.95), 0 0 100px rgba(56,189,248,0.4), 0 16px 34px rgba(0,0,0,0.55); }
    }
    @keyframes launcherBob { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-6px); } }
    @keyframes launcherRing { to { transform:translate(-50%,-50%) rotate(360deg); } }
    .chat-head {
        text-align:center; font-family:'Orbitron',sans-serif; font-size:0.72rem; letter-spacing:2px;
        color:#7dd3fc; padding:2px 0 10px 0; text-shadow:0 0 12px rgba(56,189,248,0.5);
    }
    .chat-head span { color:#34d399; }
    .chat-panel { box-shadow: inset 0 0 0 1.4px rgba(56,189,248,0.5); }
    .chat-list { display:flex; flex-direction:column; gap:10px; max-height:min(66vh, 560px); overflow-y:auto; padding-right:4px; }
    .chat-row { display:flex; animation: fadeSlide 0.4s ease both; min-width:0; }
    .chat-row.me { justify-content:flex-end; }
    .chat-row.bot { justify-content:flex-start; }
    .chat-bubble {
        max-width:78%; min-width:0; padding:10px 14px; border-radius:13px;
        font-size:0.86rem; line-height:1.5; font-weight:600; color:#dceaf7;
        overflow-wrap:break-word; word-break:break-word; overflow:hidden;
    }
    .chat-bubble b { color:#7dd3fc; }
    .me-b {
        background:linear-gradient(120deg, rgba(2,132,199,0.85), rgba(6,182,212,0.85));
        border:1px solid rgba(125,211,252,0.7); border-bottom-right-radius:4px;
        color:#f0f9ff; box-shadow:0 0 18px rgba(56,189,248,0.35);
    }
    .bot-b {
        background:linear-gradient(120deg, rgba(20,32,64,0.95), rgba(12,20,44,0.98));
        border:1px solid rgba(168,85,247,0.45); border-bottom-left-radius:4px;
        box-shadow:0 0 18px rgba(168,85,247,0.2);
    }
</style>
"""

RTL_CSS = """
<style>
    div.block-container { direction: rtl; }
    [data-testid="stSidebar"] > div { direction: rtl; }
    .hero-body { direction: rtl; }
    .act-time, .dstime, .clock, code { direction:ltr; }
    .hero-title, .hero-title span { direction:ltr; unicode-bidi:isolate; }
    .brand, .brand-sub { direction:ltr; unicode-bidi:isolate; }
    .ai-card .name { direction:ltr; unicode-bidi:isolate; }
    .mgfx { right:auto !important; left:4px !important; }
    .act-list::before { left:auto !important; right:80px; }
    .maplegend { left:auto !important; right:10px; }
    .brain-card { border-left:0 !important; border-right:3px solid #a855f7 !important; }
    .dstep { border-left:0 !important; border-right:3px solid #f43f5e !important; }
    .act-text { min-width:0; position:relative; z-index:2; }
</style>
"""

HERO_TPL = """
<div class="hero" style="__HERO_BG_STYLE__">
    <div class="hero-scan"></div>
    <div class="hero-top">
        <span class="online-pill"><span class="dot"></span>__ONLINE__
            <svg class="hb" width="40" height="15" viewBox="0 0 40 15"><path d="M0 8 H11 L15 3 L19 12 L23 8 H40" fill="none" stroke="#34d399" stroke-width="1.7"/></svg>
        </span>
        <div class="clock">🕒 __DATE__<br>__TIME__</div>
    </div>
    <div class="tagline"><span class="dt">✦</span> __TAGLINE__ <span class="dt">✦</span></div>
    <div class="hero-body">
        <div>
            <div class="hero-title"><span>B</span><span>E</span><span>D</span><span>A</span><span>R</span></div>
            <div class="hero-sub">__HERO_SUB__</div>
            <div class="hero-tag"><span>///</span>&nbsp; __HERO_TAG__</div>
            <div class="hero-pill">🛡️ __HERO_PILL__</div>
        </div>
        <div>
            <div class="threat-card">
                <div class="tc-head">🛡️ __THREATS__: <b>__QC__</b></div>
                <div class="tc-foot"><span>__LAST24__</span><span class="tbars">▂▃▅▆▇█</span></div>
            </div>
        </div>
    </div>
</div>
"""

MCARD_TPL = """
<div class="mcard-wrap" style="--edge:__EDGE__; --glow:__GLOW__; --iconbg:__IBG__;">
  <div class="mcard">
    <div class="mhead"><span class="micon" style="color:__EDGE__;">__ICON__</span><span class="mlabel">__LABEL__</span></div>
    <div class="mvalue __VCLS__">__VALUE__</div>
    <div class="msub" style="color:__EDGE__;">__SUB__</div>
    __GFX__
  </div>
</div>
"""

SVG_SHIELD = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2 20 5v6.5c0 5-4.6 8.6-8 10.5-3.4-1.9-8-5.5-8-10.5V5z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>"""
SVG_DB = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><ellipse cx="12" cy="5.5" rx="7.5" ry="3"/><path d="M4.5 5.5v13c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-13"/><path d="M4.5 12c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3"/></svg>"""
SVG_BOLT = """<svg viewBox="0 0 24 24" fill="currentColor"><path d="M13 2 4 14h6l-1 8 9-12h-6z"/></svg>"""
SVG_WARN = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 3 22.5 20.5H1.5z"/><path d="M12 9.5v5"/><circle cx="12" cy="17.3" r="0.7" fill="currentColor"/></svg>"""
SVG_BRAIN = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M9.2 3.6a3 3 0 0 0-3 3 3 3 0 0 0-2.2 4.6A3 3 0 0 0 5 16.4a3 3 0 0 0 4 3.2 3 3 0 0 0 2.8-2.2V5.4a2.6 2.6 0 0 0-2.6-1.8z"/><path d="M14.8 3.6a3 3 0 0 1 3 3 3 3 0 0 1 2.2 4.6 3 3 0 0 1-1 5.2 3 3 0 0 1-4 3.2 3 3 0 0 1-2.8-2.2"/></svg>"""
SVG_TARGET = """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>"""

WAVE_BARS = "".join(
    f'<span style="height:{h}px"></span>'
    for h in (8, 15, 11, 22, 9, 18, 26, 13, 20, 10, 24, 16, 8, 19, 25, 12, 21, 9, 17, 23, 11, 15, 8, 18)
)

LOGO_SVG = """
<svg width="86" height="94" viewBox="0 0 100 110">
    <defs>
        <linearGradient id="shieldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#38bdf8"/><stop offset="50%" stop-color="#6366f1"/><stop offset="100%" stop-color="#a855f7"/>
        </linearGradient>
        <filter id="glow"><feGaussianBlur stdDeviation="3.2" result="coloredBlur"/><feMerge><feMergeNode in="coloredBlur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    </defs>
    <ellipse cx="50" cy="55" rx="44" ry="17" transform="rotate(-24 50 55)" fill="none" stroke="#38bdf8" stroke-width="1.4" opacity="0.75" filter="url(#glow)"/>
    <ellipse cx="50" cy="55" rx="44" ry="17" transform="rotate(24 50 55)" fill="none" stroke="#a855f7" stroke-width="1.4" opacity="0.75" filter="url(#glow)"/>
    <path d="M50 10 L86 24 V54 C86 78 50 98 50 98 C50 98 14 78 14 54 V24 Z" fill="rgba(14,165,233,0.20)" stroke="url(#shieldGrad)" stroke-width="3.5" filter="url(#glow)"/>
    <path d="M50 27 C39 27 31 35 31 45 C31 51 34 56 38 59 C38 65 41 70 46 72 C47 73 48 73 50 73 C52 73 53 73 54 72 C59 70 62 65 62 59 C66 56 69 51 69 45 C69 35 61 27 50 27 Z" fill="none" stroke="#7dd3fc" stroke-width="2.2" stroke-linecap="round"/>
    <path d="M50 29 V71 M40 38 C44 40 47 42 50 45 M60 38 C56 40 53 42 50 45 M39 51 C43 51 47 52 50 54 M61 51 C57 51 53 52 50 54" fill="none" stroke="#7dd3fc" stroke-width="1.6" stroke-linecap="round" opacity="0.9"/>
</svg>
"""

# --- Sidebar emblem & deco (sidebar design only) ---
EMBLEM_SVG = """
<svg class="emblem" width="96" height="104" viewBox="0 0 100 110">
    <defs>
        <linearGradient id="emblemShield" x1="8%" y1="0%" x2="92%" y2="100%">
            <stop offset="0%" stop-color="#a5f3fc"/><stop offset="35%" stop-color="#38bdf8"/>
            <stop offset="70%" stop-color="#6366f1"/><stop offset="100%" stop-color="#a855f7"/>
        </linearGradient>
        <linearGradient id="emblemBrain" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#67e8f9"/><stop offset="55%" stop-color="#818cf8"/><stop offset="100%" stop-color="#c084fc"/>
        </linearGradient>
        <filter id="emblemGlow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    </defs>
    <path d="M50 8 L88 23 V52 C88 76 50 100 50 100 C50 100 12 76 12 52 V23 Z" fill="rgba(37,99,235,0.22)" stroke="url(#emblemShield)" stroke-width="4.2" stroke-linejoin="round" filter="url(#emblemGlow)"/>
    <path d="M50 15 L81 27 V52 C81 71 50 91 50 91 C50 91 19 71 19 52 V27 Z" fill="none" stroke="rgba(125,211,252,0.35)" stroke-width="1.2"/>
    <path d="M48 34 C40 30 32 33 30 40 C24 42 21.5 49 26 54 C22 59 25 66 31 67 C33 73 40 76 46 73 C47.5 73.6 48 74 48 74 Z" fill="none" stroke="url(#emblemBrain)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" filter="url(#emblemGlow)"/>
    <path d="M52 34 C60 30 68 33 70 40 C76 42 78.5 49 74 54 C78 59 75 66 69 67 C67 73 60 76 54 73 C52.5 73.6 52 74 52 74 Z" fill="none" stroke="url(#emblemBrain)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" filter="url(#emblemGlow)"/>
    <path d="M50 33 V74 M38 42 C42 43.5 45 45 48 47 M62 42 C58 43.5 55 45 52 47 M34 54 C39 53.5 44 55 48 57 M66 54 C61 53.5 56 55 52 57 M37 65 C41 64.5 45 66 48 68 M63 65 C59 64.5 55 66 52 68" fill="none" stroke="url(#emblemBrain)" stroke-width="1.7" stroke-linecap="round" opacity="0.95"/>
</svg>
"""

SIDE_DECO = """
<svg class="side-deco" width="120" height="30" viewBox="0 0 120 30">
    <path d="M2 28 L2 14 L16 2 L118 2" fill="none" stroke="rgba(56,189,248,0.55)" stroke-width="1.6"/>
    <path d="M10 28 L10 19 L19 10 L92 10" fill="none" stroke="rgba(168,85,247,0.4)" stroke-width="1.2"/>
    <circle cx="118" cy="2" r="2.2" fill="#38bdf8"/><circle cx="92" cy="10" r="1.8" fill="#a855f7"/>
</svg>
"""

NAV_ITEMS = [
    ("Dashboard", "Dashboard", "home"),
    ("Quarantine Vault", "Quarantine Vault", "lock"),
    ("Approval Gate", "Approval Gate", "gavel"),
    ("MFA Compliance", "MFA Compliance", "verified_user"),
    ("Canary Beacons", "Canary Beacons", "bug_report"),
    ("Neural Auto-Trainer", "Neural Auto-Trainer", "memory"),
    ("Threat Intel Radar", "Threat Intel Radar", "public"),
    ("Comms Outbox", "Comms Outbox", "forum"),
    ("Matrix Audit Trail", "Matrix Audit Trail", "history"),
    ("Attack Drill", "Attack Drill", "rocket_launch"),
    ("CISO Report", "CISO Report", "description"),
]

_SUPPORTS_ICON = "icon" in inspect.signature(st.button).parameters


def _nav_btn(label, key, icon, active):
    """Sidebar nav button — uniform icons for perfect alignment (no mixed emoji/SVG)."""
    btype = "primary" if active else "secondary"
    if _SUPPORTS_ICON and st.session_state.get("nav_icon_mode", "icons") == "icons":
        try:
            return st.button(label, key=f"nav_{key}", use_container_width=True, type=btype,
                             icon=f":material/{icon}:")
        except Exception:
            st.session_state.nav_icon_mode = "plain"   # uniform fallback for ALL buttons
            st.rerun()
    return st.button(label, key=f"nav_{key}", use_container_width=True, type=btype)


TOASTS_HTML = """<div class="toast-stack">
    <div class="toast" style="--tc:#f43f5e; --tg:rgba(244,63,94,0.35); animation-delay:0s;">
        ⚠&nbsp; <b>__T1T__</b><br>__T1B__
    </div>
    <div class="toast" style="--tc:#10b981; --tg:rgba(16,185,129,0.35); animation-delay:5s;">
        ✔&nbsp; <b>__T2T__</b><br>__T2B__
    </div>
    <div class="toast" style="--tc:#a855f7; --tg:rgba(168,85,247,0.35); animation-delay:10s;">
        ⚛&nbsp; <b>__T3T__</b><br>__T3B__
    </div>
</div>"""

VITALS_HTML = """<div class="vitals">
    <div class="vtitle">__VT__</div>
    <div class="vrow"><span>__V1__</span><i><b style="width:72%"></b></i><em>72%</em></div>
    <div class="vrow"><span>__V2__</span><i><b style="width:54%"></b></i><em>54%</em></div>
    <div class="vrow"><span>__V3__</span><i><b style="width:88%"></b></i><em>88%</em></div>
</div>"""

LOGIN_CSS = """
<style>
    /* ===== NEXT-LEVEL LOGIN SCENE ===== */
    .login-scene {
        position:fixed; inset:0; pointer-events:none; overflow:hidden;
        background:
            radial-gradient(900px 600px at 18% 18%, rgba(88,28,135,0.32) 0%, transparent 60%),
            radial-gradient(1000px 620px at 82% 22%, rgba(8,145,178,0.28) 0%, transparent 60%),
            radial-gradient(1200px 700px at 50% 110%, rgba(124,58,237,0.24) 0%, transparent 62%);
        animation: sceneDrift 30s ease-in-out infinite;
    }
    @keyframes sceneDrift {
        0%   { background-position: 0 0, 100% 0, 50% 100%; }
        50%  { background-position: 5% 7%, 93% 9%, 45% 95%; }
        100% { background-position: 0 0, 100% 0, 50% 100%; }
    }
    .login-scene::before {
        content:""; position:absolute; inset:0;
        background:
            repeating-linear-gradient(0deg, rgba(56,189,248,0.05) 0 1px, transparent 1px 44px),
            repeating-linear-gradient(90deg, rgba(56,189,248,0.05) 0 1px, transparent 1px 44px);
        -webkit-mask-image: radial-gradient(ellipse at center, #000 30%, transparent 78%);
        mask-image: radial-gradient(ellipse at center, #000 30%, transparent 78%);
    }
    .login-scene::after {
        content:""; position:absolute; inset:0;
        background:
            radial-gradient(circle, rgba(125,211,252,0.55) 0 1.5px, transparent 2px) 10% 20% / 210px 210px repeat,
            radial-gradient(circle, rgba(168,85,247,0.5) 0 1.5px, transparent 2px) 60% 65% / 260px 260px repeat;
        animation: particleDrift 20s linear infinite;
    }
    .scene-orb { position:absolute; border-radius:50%; filter: blur(42px); opacity:0.5; animation: orbFloat 12s ease-in-out infinite; }
    .scene-orb.o1 { width:320px; height:320px; left:5%; top:12%; background:radial-gradient(circle, rgba(56,189,248,0.5), transparent 70%); }
    .scene-orb.o2 { width:380px; height:380px; right:3%; top:36%; background:radial-gradient(circle, rgba(168,85,247,0.45), transparent 70%); animation-delay:-4s; }
    .scene-orb.o3 { width:260px; height:260px; left:36%; bottom:4%; background:radial-gradient(circle, rgba(34,211,238,0.4), transparent 70%); animation-delay:-8s; }
    @keyframes orbFloat {
        0%,100% { transform:translate(0,0) scale(1); }
        33% { transform:translate(26px,-22px) scale(1.06); }
        66% { transform:translate(-18px,16px) scale(0.96); }
    }

    .login-frame span { position:fixed; width:38px; height:38px; border:2.5px solid rgba(56,189,248,0.6); z-index:0; pointer-events:none; }
    .login-frame .f1 { top:18px; left:18px; border-right:0; border-bottom:0; }
    .login-frame .f2 { top:18px; right:18px; border-left:0; border-bottom:0; }
    .login-frame .f3 { bottom:18px; left:18px; border-right:0; border-top:0; }
    .login-frame .f4 { bottom:18px; right:18px; border-left:0; border-top:0; }

    .login-wrap {
        clip-path:none; animation:none;
        position:relative; z-index:1; text-align:center;
        background: linear-gradient(165deg, rgba(16,34,68,0.92), rgba(7,15,34,0.97));
        border:1px solid rgba(56,189,248,0.55); border-bottom:none;
        border-radius: 24px 24px 0 0;
        padding: 30px 34px 16px;
        box-shadow: 0 -10px 50px rgba(56,189,248,0.12);
    }
    .login-logo { position:relative; display:inline-block; padding:6px; }
    .login-logo .ring {
        position:absolute; left:50%; top:50%; border-radius:50%;
        border:1.5px dashed rgba(56,189,248,0.5);
        transform:translate(-50%,-50%);
    }
    .login-logo .ring::after {
        content:""; position:absolute; top:-4px; left:50%; width:8px; height:8px; border-radius:50%;
        background:#38bdf8; box-shadow:0 0 12px #38bdf8;
    }
    .login-logo .ring.r1 { width:150px; height:150px; animation: ringSpin 14s linear infinite; }
    .login-logo .ring.r2 { width:186px; height:186px; border-color:rgba(168,85,247,0.45); animation: ringSpin 22s linear infinite reverse; }
    .login-logo .ring.r2::after { background:#a855f7; box-shadow:0 0 12px #a855f7; }
    @keyframes ringSpin { to { transform:translate(-50%,-50%) rotate(360deg); } }

    .login-title {
        font-family:'Orbitron',sans-serif; font-size:1.65rem; font-weight:900; letter-spacing:2.5px; margin:16px 0 0;
        background:linear-gradient(90deg, #ffffff, #7dd3fc 50%, #c084fc);
        -webkit-background-clip:text; background-clip:text; color:transparent;
        filter:drop-shadow(0 0 18px rgba(56,189,248,0.7));
    }
    .login-sub {
        color:#7dd3fc; font-size:0.92rem; letter-spacing:1.5px; margin:9px 0 2px; font-weight:600;
        text-shadow:0 0 12px rgba(56,189,248,0.4);
    }
    .login-chips { display:flex; gap:9px; justify-content:center; margin:16px 0 2px; flex-wrap:wrap; }
    .login-chips .chip {
        font-family:'Share Tech Mono',monospace; font-size:0.64rem; letter-spacing:1.5px; color:#7dd3fc;
        border:1px solid rgba(56,189,248,0.4); border-radius:20px; padding:4px 11px;
        background:rgba(56,189,248,0.08);
        animation: chipFloat 4s ease-in-out infinite;
    }
    .login-chips .chip.c2 { color:#c084fc; border-color:rgba(168,85,247,0.45); background:rgba(168,85,247,0.08); animation-delay:0.7s; }
    .login-chips .chip.c3 { color:#34d399; border-color:rgba(16,185,129,0.45); background:rgba(16,185,129,0.08); animation-delay:1.4s; }
    @keyframes chipFloat { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-4px); } }

    [data-testid="stForm"] {
        position:relative; z-index:1; margin-top:-14px;
        background: linear-gradient(165deg, rgba(11,24,50,0.96), rgba(6,13,30,0.98));
        border:1px solid rgba(56,189,248,0.55); border-top:1px solid rgba(56,189,248,0.3);
        border-radius: 0 0 24px 24px;
        padding: 22px 30px 28px;
        box-shadow: 0 30px 60px rgba(0,0,0,0.55), 0 0 45px rgba(56,189,248,0.15);
    }
    [data-testid="stTextInput"] { margin:10px 0; }
    [data-testid="stTextInput"] label {
        color:#7dd3fc !important; letter-spacing:1.2px; font-weight:700;
        font-family:'Rajdhani',sans-serif !important; font-size:0.88rem !important;
    }
    [data-testid="stTextInput"] input {
        background: rgba(4,10,24,0.85) !important;
        border:1px solid rgba(56,189,248,0.35) !important;
        border-radius:12px !important; padding:11px 16px !important;
        font-size:1rem !important; color:#eaf6ff !important;
        transition: all 0.25s ease;
    }
    [data-testid="stTextInput"] input:focus {
        border-color:#38bdf8 !important;
        box-shadow:0 0 22px rgba(56,189,248,0.4), 0 0 0 3px rgba(56,189,248,0.12) !important;
    }
    [data-testid="stFormSubmitButton"] button {
        margin-top:14px; height:50px;
        font-size:0.95rem !important; letter-spacing:2.5px;
        border-radius:14px !important;
        background:linear-gradient(90deg, rgba(2,132,199,0.95), rgba(6,182,212,0.98), rgba(124,58,237,0.9)) !important;
        border:1px solid rgba(125,211,252,0.8) !important;
        box-shadow:0 0 30px rgba(56,189,248,0.5) !important;
    }
    [data-testid="stFormSubmitButton"] button:hover {
        transform: translateY(-2px);
        box-shadow:0 0 44px rgba(56,189,248,0.75) !important;
    }
</style>
"""

LOGIN_HTML = """<div class="login-scene">
    <div class="scene-orb o1"></div><div class="scene-orb o2"></div><div class="scene-orb o3"></div>
</div>
<div class="login-frame"><span class="f1"></span><span class="f2"></span><span class="f3"></span><span class="f4"></span></div>
<div class="login-wrap">
    <div class="login-logo">__LOGO__
        <div class="ring r1"></div><div class="ring r2"></div>
    </div>
    <div class="login-title">🛡️ BEDAR // QUANTUM MATRIX</div>
    <div class="login-sub">Secure Neural HUD Authentication Required</div>
    <div class="login-chips"><span class="chip">◈ QUANTUM SHIELD</span><span class="chip c2">◈ AES-256 ENCRYPTED</span><span class="chip c3">◈ MFA READY</span></div>
</div>""".replace("__LOGO__", LOGO_SVG.strip())


USERS = {
    "ciso": {"password": os.environ.get("BEDAR_ADMIN_PASS", "bedar2026"), "role": "CISO_ADMIN", "name": "Muhammad Mohsin (CISO)"},
    "analyst": {"password": "viewonly", "role": "ANALYST_READONLY", "name": "SOC Tier-1 Analyst"}
}

st.markdown(HUD_CSS, unsafe_allow_html=True)

if "authenticated_user" not in st.session_state:
    st.session_state.authenticated_user = None

if not st.session_state.authenticated_user:
    col_l, col_c, col_r = st.columns([1, 1.4, 1])
    with col_c:
        st.markdown(LOGIN_CSS, unsafe_allow_html=True)
        st.markdown(LOGIN_HTML, unsafe_allow_html=True)
        with st.form("login_form"):
            username = st.text_input("Operator ID", placeholder="ciso")
            password = st.text_input("Security Key", type="password", placeholder="••••••••")
            submit = st.form_submit_button("Engage Defense Matrix", type="primary", use_container_width=True)
            if submit:
                rec = USERS.get(username.strip().lower())
                if rec and rec["password"] == password:
                    st.session_state.authenticated_user = rec
                    st.rerun()
                else:
                    st.error("⛔ Access Denied: Invalid Security Signature.")
    st.stop()

current_user = st.session_state.authenticated_user
is_admin = current_user["role"] == "CISO_ADMIN"
active_ngrok = HoneypotManager.get_active_ngrok_url()

if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Dashboard"

# --- TOP BAR : brand + premium language switcher (top-right) ---
_LANG_LABELS = {"English": "EN · ENGLISH", "العربية": "AR · العربية", "اردو": "UR · اردو"}
_DISP2CODE = {_LANG_LABELS.get(n, n): c for c, n in UI_LANGS.items()}
_hdr_l, _hdr_r = st.columns([2.4, 2])
with _hdr_l:
    st.markdown('<div class="topbar-title">🛡️ BEDAR <span>//</span> QUANTUM MATRIX</div>', unsafe_allow_html=True)
with _hdr_r:
    _lang_names = list(UI_LANGS.values())
    _lang_disp = [_LANG_LABELS.get(n, n) for n in _lang_names]
    if "ui_lang_pick" not in st.session_state:   # default once, then widget state owns it
        _cur0 = st.session_state.get("ui_lang", "en")
        st.session_state["ui_lang_pick"] = _LANG_LABELS.get(UI_LANGS.get(_cur0, "English"), "English")
    _lang_pick = st.radio("Language", _lang_disp,
                          horizontal=True, key="ui_lang_pick", label_visibility="collapsed")
    st.session_state["ui_lang"] = _DISP2CODE.get(_lang_pick, "en")

with st.sidebar:
    _L = st.session_state.get("ui_lang", "en")

    st.markdown(f"""<div class="logo-stage">
    <div class="corner c1"></div><div class="corner c2"></div><div class="corner c3"></div><div class="corner c4"></div>
    {EMBLEM_SVG.strip()}
    <div class="brand">BEDAR CORE</div>
    <div class="brand-sub">Muhammad Mohsin (CISO)</div>
</div>""", unsafe_allow_html=True)

    for label, key, icon in NAV_ITEMS:
        _nlabel = t("nav_" + key.lower().replace(" ", "_"), _L)
        if _nav_btn(_nlabel, key, icon, st.session_state.nav_page == key):
            st.session_state.nav_page = key
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""<div class="ai-card">
    <svg width="52" height="52" viewBox="0 0 64 64" style="filter: drop-shadow(0 0 10px rgba(56,189,248,0.8));">
        <ellipse cx="32" cy="32" rx="27" ry="11" fill="none" stroke="#60a5fa" stroke-width="1.8"/>
        <ellipse cx="32" cy="32" rx="27" ry="11" transform="rotate(60 32 32)" fill="none" stroke="#818cf8" stroke-width="1.8"/>
        <ellipse cx="32" cy="32" rx="27" ry="11" transform="rotate(120 32 32)" fill="none" stroke="#a855f7" stroke-width="1.8"/>
        <circle cx="32" cy="32" r="6.5" fill="#38bdf8"/>
        <circle cx="59" cy="32" r="2.6" fill="#7dd3fc"/><circle cx="18" cy="56" r="2.6" fill="#c084fc"/><circle cx="46" cy="8" r="2.6" fill="#818cf8"/>
    </svg>
    <div class="name">{t('ai_name', _L)}</div>
    <div class="on">● {t('ai_online', _L)}</div>
    <div class="mode">{t('ai_mode', _L)}</div>
    <div class="wave">{WAVE_BARS}</div>
</div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    _vitals_html = VITALS_HTML
    for _k, _v in {"__VT__": t("vitals_title", _L), "__V1__": t("vitals_core", _L),
                   "__V2__": t("vitals_load", _L), "__V3__": t("vitals_uplink", _L)}.items():
        _vitals_html = _vitals_html.replace(_k, _v)
    st.markdown(_vitals_html, unsafe_allow_html=True)
    if st.button(f"🚪 {t('btn_terminate', _L)}", use_container_width=True):
        st.session_state.authenticated_user = None
        st.rerun()

    st.markdown(SIDE_DECO, unsafe_allow_html=True)

# RTL layout (rendered AFTER the language selector updates state)
if st.session_state.get("ui_lang", "en") in RTL_LANGS:
    st.markdown(RTL_CSS, unsafe_allow_html=True)

# --- background i18n warm-up (non-blocking: cache fills while you browse) ---
if st.session_state.get("authenticated_user") and not st.session_state.get("i18n_warm"):
    st.session_state["i18n_warm"] = True
    prefetch()

# --- LIVE ALERT TOASTS (theme theater, localized) ---
_toast_html = TOASTS_HTML
try:   # real model numbers in the learning toast (honest stats)
    from agent_brain import model_stats as _model_stats_fn
    _ms = _model_stats_fn()
    _t3b = (f"{t('toast_u_b', _L)} {_ms['accuracy']:.1f}% · {_ms['labeled']} labeled"
            if _ms.get("labeled") else t("toast_u_b", _L))
except Exception:
    _t3b = t("toast_u_b", _L)
for _k, _v in {
    "__T1T__": t("toast_i_t", _L), "__T1B__": t("toast_i_b", _L),
    "__T2T__": t("toast_n_t", _L), "__T2B__": t("toast_n_b", _L),
    "__T3T__": t("toast_u_t", _L), "__T3B__": _t3b,
}.items():
    _toast_html = _toast_html.replace(_k, _v)
st.markdown(_toast_html, unsafe_allow_html=True)

# --- ASK BEDAR : floating chat widget (corner icon -> side window) ---
_ask = AskBedar()
if "ask_chat_reset" not in st.session_state:   # fresh chat every session — no stale data
    _ask.clear()
    st.session_state.ask_chat_reset = True
_chat_ctx = st.popover("💬", help="Ask BEDAR — your AI security agent", use_container_width=False) if hasattr(st, "popover") else st.expander("💬 Ask BEDAR")
with _chat_ctx:
    if not _ASK_OK:
        st.warning("⚠ ask_bedar.py missing or broken — copy ask_bedar.py next to app.py and restart.")
    st.markdown(f'<div class="chat-head">💬 {t("btn_ask", _L)} &nbsp;·&nbsp; <span>● ONLINE</span></div>', unsafe_allow_html=True)
    _rows = ""
    for _m in _ask.history(5):
        if _m["role"] == "user":
            _rows += f"""<div class="chat-row me"><div class="chat-bubble me-b">🗣 {html.escape(str(_m['text']))}</div></div>"""
        else:
            _body = html.escape(str(_m["text"])).replace("\n", "<br>")
            _body = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", _body)
            _rows += f"""<div class="chat-row bot"><div class="chat-bubble bot-b">{_body}</div></div>"""
    st.markdown(f"""<div class="chat-list">{_rows.strip() if _rows else '<div style="color:#64748b;">Ask me anything about your security posture…</div>'}</div>""", unsafe_allow_html=True)
    _r1c1, _r1c2 = st.columns(2)
    _r2c1, _r2c2 = st.columns(2)
    _quick = ""
    if _r1c1.button(f"📊 {t('btn_status', _L)}", key="ask_q1", use_container_width=True):
        _quick = "status"
    if _r1c2.button(f"⚠️ {t('btn_threats', _L)}", key="ask_q2", use_container_width=True):
        _quick = "threats today"
    if _r2c1.button(f"📄 {t('btn_report', _L)}", key="ask_q3", use_container_width=True):
        _quick = "report"
    if _r2c2.button(f"🛡 {t('btn_help', _L)}", key="ask_q4", use_container_width=True):
        _quick = "help"
    _q = st.text_input("Ask BEDAR", placeholder=t("chat_placeholder", _L),
                       key="ask_bedar_input", label_visibility="collapsed")
    if st.button(f"⚡ {t('btn_ask', _L)}", key="ask_bedar_send", use_container_width=True, type="primary"):
        _quick = _quick or _q.strip()
    if _quick:
        _ask.ask(_quick, lang=_L)
        st.session_state.pop("ask_bedar_input", None)
        st.rerun()


@st.fragment(run_every=10)
def render_live_soc():
    lang = st.session_state.get("ui_lang", "en")
    conn = get_connection()
    q_count = conn.execute("SELECT COUNT(*) FROM emails WHERE quarantined = 1").fetchone()[0]
    p_count = conn.execute("SELECT COUNT(*) FROM approvals WHERE status = 'Pending'").fetchone()[0]
    mfa_missing = conn.execute("SELECT COUNT(*) FROM accounts WHERE has_mfa = 0").fetchone()[0]
    honey_count = conn.execute("SELECT COUNT(*) FROM honeypot_alerts").fetchone()[0]
    # Flexible training count covering all background trainer / simulation events
    training_runs = conn.execute("SELECT COUNT(*) FROM audit_logs WHERE event_type LIKE '%TRAINING%' OR event_type LIKE '%FUZZ%' OR event_type LIKE '%MUTATION%' OR event_type LIKE '%SIMULATION%' OR event_type LIKE '%PROBE%' OR event_type LIKE '%ZERO_DAY%'").fetchone()[0]
    recent_logs = conn.execute("SELECT timestamp, event_type, details FROM audit_logs ORDER BY timestamp DESC LIMIT 4").fetchall()
    conn.close()

    now = datetime.datetime.now()
    date_str = now.strftime("%b %d, %Y")
    time_str = now.strftime("%H:%M:%S")
    hero_bg = img_uri("hero-bg")
    hero_bg_style = (
        "background-image: linear-gradient(90deg, rgba(3,8,20,0.94) 0%, rgba(3,8,20,0.55) 30%, "
        "rgba(3,8,20,0.15) 55%, rgba(3,8,20,0.45) 100%), url('" + hero_bg + "');"
        if hero_bg else
        "background-image: linear-gradient(120deg, rgba(13,32,66,0.98) 0%, rgba(8,18,40,0.98) 55%, rgba(10,22,48,0.98) 100%);"
    )
    hero = HERO_TPL
    for k, v in {
        "__HERO_BG_STYLE__": hero_bg_style,
        "__DATE__": date_str,
        "__TIME__": time_str,
        "__QC__": str(q_count),
        "__ONLINE__": t("hero_online", lang), "__HERO_SUB__": t("hero_sub", lang),
        "__HERO_TAG__": t("hero_tag", lang), "__HERO_PILL__": t("hero_pill", lang),
        "__THREATS__": t("hero_threats", lang), "__LAST24__": t("hero_last24", lang),
        "__TAGLINE__": t("tagline", lang),
    }.items():
        hero = hero.replace(k, v)
    st.markdown(hero, unsafe_allow_html=True)

    cards = [
        ("m-green", "#10b981", "rgba(16,185,129,0.22)", "rgba(16,185,129,0.14)", SVG_SHIELD,
         "🛡️ " + t("card_matrix", lang), t("val_secure", lang), "green", "✔ " + t("card_matrix_sub", lang), None),
        ("m-blue", "#3b82f6", "rgba(59,130,246,0.22)", "rgba(59,130,246,0.14)", SVG_DB,
         "🗄️ " + t("card_vault", lang), str(q_count), "", "↑ " + t("card_vault_sub", lang), "gfx-cube-blue"),
        ("m-cyan", "#22d3ee", "rgba(34,211,238,0.22)", "rgba(34,211,238,0.14)", SVG_BOLT,
         "⚡ " + t("card_gate", lang), str(p_count), "",
         ("↑ " + t("card_gate_pending", lang) if p_count > 0 else "↑ " + t("card_gate_none", lang)), "gfx-portal-cyan"),
        ("m-red", "#f43f5e", "rgba(244,63,94,0.24)", "rgba(244,63,94,0.15)", SVG_WARN,
         "⚠️ " + t("card_mfa", lang), str(mfa_missing), "", "↑ " + t("card_mfa_sub", lang), "gfx-cube-red"),
        ("m-purple", "#a855f7", "rgba(168,85,247,0.22)", "rgba(168,85,247,0.14)", SVG_BRAIN,
         "🧠 " + t("card_train", lang), str(training_runs), "", "↑ " + t("card_train_sub", lang), "gfx-brain-purple"),
    ]

    cols = st.columns(5)
    for col, (cls, edge, glow, ibg, icon, label, value, vcls, sub, gfx) in zip(cols, cards):
        card = MCARD_TPL
        for k, v in {
            "__EDGE__": edge,
            "__GLOW__": glow,
            "__IBG__": ibg,
            "__ICON__": icon,
            "__LABEL__": label,
            "__VALUE__": value,
            "__VCLS__": vcls,
            "__SUB__": sub,
            "__GFX__": (f'<img class="mgfx" src="{img_uri(gfx)}" alt="">' if gfx and img_uri(gfx) else ""),
        }.items():
            card = card.replace(k, v)
        col.markdown(card, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    page = st.session_state.nav_page
    qm = QuarantineManager()
    am = ApprovalManager()
    logger_mgr = AuditAndAlertManager()

    if page == "Dashboard":
        col_map, col_wave, col_act = st.columns([1.15, 1.15, 1])

        with col_map:
            map_uri = img_uri("world-map")
            map_inner = (
                f'<img class="mapimg" src="{map_uri}" alt="">'
                if map_uri else
                '<div class="mapimg" style="background: radial-gradient(ellipse at 50% 45%, rgba(14,65,120,0.55) 0%, rgba(4,12,28,0.98) 75%);"></div>'
            )
            map_html = f"""<div class="panel-wrap"><div class="panel">
                <div class="phead">
                    <span class="ptitle">🌐 {t('panel_map', lang)}</span>
                    <span class="badge-live"><span class="dot"></span>{t('badge_live', lang)}</span>
                </div>
                <div class="mapbox">
                    {map_inner}
                    <div class="mapfx">
                        <div class="hgrid"></div>
                        <div class="sweep"></div>
                        <div class="hot" style="left:21%; top:36%; --c:#f43f5e;"></div>
                        <div class="hot" style="left:31%; top:64%; --c:#f59e0b;"></div>
                        <div class="hot" style="left:49%; top:31%; --c:#f43f5e;"></div>
                        <div class="hot" style="left:53%; top:57%; --c:#eab308;"></div>
                        <div class="hot" style="left:68%; top:37%; --c:#f43f5e;"></div>
                        <div class="hot" style="left:81%; top:70%; --c:#3b82f6;"></div>
                    </div>
                    <div class="maplegend">
                        <div class="lg"><i style="background:#f43f5e; box-shadow:0 0 8px #f43f5e;"></i>{t('legend_critical', lang)}</div>
                        <div class="lg"><i style="background:#f59e0b; box-shadow:0 0 8px #f59e0b;"></i>{t('legend_high', lang)}</div>
                        <div class="lg"><i style="background:#eab308; box-shadow:0 0 8px #eab308;"></i>{t('legend_medium', lang)}</div>
                        <div class="lg"><i style="background:#3b82f6; box-shadow:0 0 8px #3b82f6;"></i>{t('legend_low', lang)}</div>
                    </div>
                </div>
            </div></div>
            """
            st.markdown(map_html, unsafe_allow_html=True)

        with col_wave:
            wave_html = f"""<div class="panel-wrap"><div class="panel">
                <div class="phead">
                    <span class="ptitle">📈 {t('panel_analytics', lang)}</span>
                    <span class="badge-chip">24h ▾</span>
                </div>
                <svg width="100%" height="172" viewBox="0 0 340 172" style="background:rgba(2,6,23,0.55); border-radius:9px; border:1px solid rgba(56,189,248,0.18);">
                    <defs>
                        <linearGradient id="waveFill" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.5"/>
                            <stop offset="55%" stop-color="#0ea5e9" stop-opacity="0.18"/>
                            <stop offset="100%" stop-color="#22d3ee" stop-opacity="0.0"/>
                        </linearGradient>
                        <filter id="lineGlow"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
                    </defs>
                    <g stroke="rgba(56,189,248,0.13)" stroke-width="1">
                        <line x1="30" y1="18" x2="336" y2="18"/><line x1="30" y1="48" x2="336" y2="48"/>
                        <line x1="30" y1="78" x2="336" y2="78"/><line x1="30" y1="108" x2="336" y2="108"/>
                        <line x1="30" y1="138" x2="336" y2="138"/><line x1="30" y1="158" x2="336" y2="158"/>
                    </g>
                    <path d="M30 142 L60 128 L90 104 L120 118 L150 82 L180 96 L210 62 L240 78 L270 46 L300 62 L336 30 L336 158 L30 158 Z" fill="url(#waveFill)"/>
                    <path d="M30 142 L60 128 L90 104 L120 118 L150 82 L180 96 L210 62 L240 78 L270 46 L300 62 L336 30" fill="none" stroke="#22d3ee" stroke-width="2.4" filter="url(#lineGlow)" stroke-linejoin="round"/>
                    <circle cx="336" cy="30" r="8" fill="none" stroke="#22d3ee" stroke-width="1" opacity="0.5"/><circle class="live-dot" cx="336" cy="30" r="4" fill="#22d3ee"/>
                </svg>
                <div class="stat-grid">
                    <div class="stat-tile">
                        <div class="sv" style="color:#7dd3fc;">{SVG_SHIELD} {t('stat_threats', lang)}</div>
                        <div class="sl">{t('stat_threats_sub', lang)}</div>
                        <div class="sv" style="font-size:1.15rem;">{q_count}</div>
                    </div>
                    <div class="stat-tile">
                        <div class="sv" style="color:#7dd3fc;">{SVG_BOLT} {t('stat_response', lang)}</div>
                        <div class="sl">{t('stat_response_sub', lang)}</div>
                        <div class="sv" style="font-size:1.15rem; color:#38bdf8;">28ms</div>
                    </div>
                    <div class="stat-tile">
                        <div class="sv" style="color:#7dd3fc;">{SVG_TARGET} {t('stat_detection', lang)}</div>
                        <div class="sl">{t('stat_detection_sub', lang)}</div>
                        <div class="sv" style="font-size:1.15rem; color:#10b981;">99.9%</div>
                    </div>
                </div>
            </div></div>
            """
            st.markdown(wave_html, unsafe_allow_html=True)

        with col_act:
            def act_icon(t):
                tl = str(t).upper()
                if "TRAINING" in tl or "FUZZ" in tl or "MUTATION" in tl or "PROBE" in tl: return ("&#9876;", "#a855f7")
                if "THREAT" in tl or "MALWARE" in tl: return ("&#9888;", "#f43f5e")
                if "POLICY" in tl: return ("&#8505;", "#38bdf8")
                return ("&#10003;", "#10b981")

            rows = ""
            for row in recent_logs:
                ts = str(row["timestamp"])[-8:-3] if len(str(row["timestamp"])) >= 8 else "LIVE"
                detail_short = html.escape(tr(str(row["details"]), lang))
                if len(detail_short) > 82:
                    detail_short = detail_short[:82] + "..."
                glyph, color = act_icon(row["event_type"])
                rows += f"""
                <div class="act-row">
                    <div class="act-time">{ts}</div>
                    <div class="act-icon" style="border:1.5px solid {color}; color:{color}; box-shadow:0 0 10px {color}55;">{glyph}</div>
                    <div class="act-text">{detail_short}</div>
                </div>"""

            act_html = f"""<div class="panel-wrap"><div class="panel">
                <div class="phead">
                    <span class="ptitle">⚡ {t('panel_activity', lang)}</span>
                    <span class="badge-link">{t('view_all', lang)} →</span>
                </div>
                <div class="act-list">{rows if rows else f'<div style="color:#64748b;">{t("empty_activity", lang)}</div>'}</div>
            </div></div>
            """
            st.markdown(act_html, unsafe_allow_html=True)

        # --- AGENT BRAIN : live reasoning stream (visible AI decision-making) ---
        if not _BRAIN_OK:
            st.warning("⚠ agent_brain.py missing or broken — copy agent_brain.py next to app.py and restart.")
        brain = AgentBrain()
        brain.think()
        bstats = brain.stats()
        cls_colors = {"bec": "#f59e0b", "phishing": "#f43f5e", "malware": "#ef4444",
                      "intrusion": "#f43f5e", "suspicious": "#eab308", "clean": "#10b981"}
        b_rows = ""
        for ch in brain.stream(4):
            cc = cls_colors.get(ch["classification"], "#38bdf8")
            pct = int(float(ch["score"]) * 100)
            ts = str(ch["ts"])[-8:] if ch["ts"] else "LIVE"
            _src = t("lbl_email", lang) if str(ch.get("source_type", "EMAIL")) == "EMAIL" else t("lbl_beacon", lang)
            _cls = t("cls_" + str(ch["classification"]), lang)
            b_rows += f"""
                <div class="brain-card">
                    <div class="brain-head">
                        <span class="brain-id">🧠 {t('lbl_decision_n', lang)} {ch['id']}</span>
                        <span class="brain-meta">{html.escape(str(ts))} · {_src} · <b style="color:{cc}">{_cls} · {pct}% {t('lbl_confidence', lang)}</b></span>
                    </div>
                    <div class="brain-bar"><i style="width:{pct}%; background:linear-gradient(90deg, {cc}, #a855f7);"></i></div>
                    <div class="brain-steps">
                        <div class="bstep s-obs"><span class="sicon">👁</span><div><b>{t('step_observed', lang)}</b>{tr(html.escape(str(ch['observed'])), lang)}</div></div>
                        <div class="bstep s-rea"><span class="sicon">🧠</span><div><b>{t('step_reasoning', lang)}</b>{tr(html.escape(str(ch['reasoning'])), lang)}</div></div>
                        <div class="bstep s-dec"><span class="sicon">⚡</span><div><b>{t('step_decision', lang)}</b>{tr(html.escape(str(ch['decision'])), lang)}</div></div>
                        <div class="bstep s-act"><span class="sicon">🛡</span><div><b>{t('step_action', lang)}</b>{tr(html.escape(str(ch['action'])), lang)}</div></div>
                        <div class="bstep s-lrn"><span class="sicon">📈</span><div><b>{t('step_learned', lang)}</b>{tr(html.escape(str(ch['learned'])), lang)}</div></div>
                    </div>
                </div>"""
        brain_html = f"""<div class="panel-wrap"><div class="panel brain-panel">
                <div class="phead">
                    <span class="ptitle">🧠 {t('panel_brain', lang)}</span>
                    <span class="badge-live"><span class="dot"></span>{t('badge_thinking', lang)}</span>
                </div>
                <div class="brain-list">{b_rows.strip() if b_rows else '<div style="color:#64748b;">Neural pathways idle — awaiting stimuli...</div>'}</div>
                <div class="brain-foot">◆ {t('brain_foot_dec', lang)}: {bstats['decisions']} &nbsp;·&nbsp; {t('brain_foot_avg', lang)}: {bstats['avg_confidence']}% &nbsp;·&nbsp; LANGS: EN · عربي · اردو &nbsp;·&nbsp; {t('brain_foot_auto', lang)}</div>
            </div></div>
            """
        st.markdown(brain_html, unsafe_allow_html=True)

    elif page == "Quarantine Vault":
        st.markdown(f'<div class="subhead-bar"><span class="t">🔒 {t("page_vault", lang)}</span></div>', unsafe_allow_html=True)
        q_emails = qm.get_quarantined_emails()
        if not q_emails:
            st.info(t("vault_empty", lang))
        for q in q_emails:
            _qcls = t("cls_" + str(q['classification']), lang)
            with st.expander(f"🚨 #{q['id']} | [{_qcls}] {tr(str(q['subject']), lang)}  •  {t('lbl_from', lang)} {html.escape(str(q['sender']))}"):
                st.code(tr(str(q["body"]), lang), language="text")
                if is_admin and st.button(f"📤 Restore #{q['id']}", key=f"rest_{q['id']}", type="primary"):
                    qm.restore_email(q["id"])
                    st.rerun()

    elif page == "Approval Gate":
        st.markdown(f'<div class="subhead-bar"><span class="t">⚖️ {t("page_gate", lang)}</span></div>', unsafe_allow_html=True)
        pending = am.get_pending_approvals()
        if not pending:
            st.success(t("gate_clear", lang))
        for item in pending:
            with st.expander(f"⚖️ {t('lbl_action', lang)} {item['id']} | {tr(str(item['action_type']), lang)} ➔ {html.escape(str(item['target_entity']))}"):
                st.write(tr(str(item["description"]), lang))
                if is_admin:
                    col_a, col_b = st.columns(2)
                    if col_a.button("✅ Approve", key=f"app_{item['id']}", type="primary"):
                        am.handle_approval(item["id"], "Approved")
                        st.rerun()
                    if col_b.button("❌ Reject", key=f"rej_{item['id']}"):
                        am.handle_approval(item["id"], "Rejected")
                        st.rerun()

    elif page == "MFA Compliance":
        st.markdown(f'<div class="subhead-bar"><span class="t">👥 {t("page_mfa", lang)}</span></div>', unsafe_allow_html=True)
        for acc in AccountSecurityAuditor.audit_accounts():
            badge = f"🔴 {t('lbl_admin', lang)}" if acc["is_admin"] else f"🟠 {t('lbl_user', lang)}"
            st.markdown(f"**{badge}** — `{acc['username']}` (`{acc['email']}`)")
            st.error(tr(str(acc["risk_description"]), lang))

    elif page == "Canary Beacons":
        st.markdown(f'<div class="subhead-bar"><span class="t">🪤 {t("page_canary", lang)}</span></div>', unsafe_allow_html=True)
        trap_label = st.text_input(t("canary_target_label", lang), value="Quantum_Matrix_Manifest_2026.pdf", key="canary_trap_label")
        canary_res = HoneypotManager.create_canary_trap(trap_label)
        if canary_res["success"]:
            st.markdown(f"🟢 **{t('canary_status', lang)}**")
            st.code(canary_res["url"], language="text")
        st.markdown("---")
        st.subheader(t("canary_intrusions", lang))
        honeys = HoneypotManager.get_honeypot_alerts()
        if not honeys:
            st.info(t("canary_empty", lang))
        for h in honeys:
            st.warning(f"🚨 **[{h['timestamp']}]** {t('canary_trap_lbl', lang)}: `{h['decoy_type']}` | IP: `{h['ip_address']}`\n\n`{html.escape(tr(str(h['details']), lang))}`")

    elif page == "Neural Auto-Trainer":
        st.markdown(f'<div class="subhead-bar"><span class="t">⚔️ {t("page_trainer", lang)}</span></div>', unsafe_allow_html=True)
        st.caption(t("trainer_caption", lang))
        if not _EVO_OK:
            st.warning("⚠ evolution.py missing or broken — copy evolution.py next to app.py and restart.")
        st.markdown(EvolutionEngine().render_panel(lang), unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        conn_l = get_connection()
        # Flexible query capturing all background training/simulation events automatically
        t_logs = conn_l.execute("SELECT * FROM audit_logs WHERE event_type LIKE '%TRAINING%' OR event_type LIKE '%FUZZ%' OR event_type LIKE '%MUTATION%' OR event_type LIKE '%SIMULATION%' OR event_type LIKE '%PROBE%' OR event_type LIKE '%ZERO_DAY%' ORDER BY timestamp DESC LIMIT 35").fetchall()
        conn_l.close()
        for l in t_logs:
            st.markdown(f"`[{l['timestamp']}]` ⚔️ **`[{tr(str(l['event_type']), lang)}]`** — {html.escape(tr(str(l['details']), lang))}")

    elif page == "Threat Intel Radar":
        st.markdown(f'<div class="subhead-bar"><span class="t">🌐 {t("page_intel", lang)}</span></div>', unsafe_allow_html=True)
        conn_t = get_connection()
        recent_emails = conn_t.execute("SELECT sender, body FROM emails ORDER BY id DESC LIMIT 10").fetchall()
        conn_t.close()
        found_domains = []
        for em in recent_emails:
            found_domains.extend(ThreatIntelligence.extract_domains(em["body"]))
        found_domains = list(set(found_domains))
        if not found_domains:
            st.info(t("intel_empty", lang))
        for dom in found_domains:
            info = ThreatIntelligence.lookup_domain(dom)
            st.markdown(f"**Domain:** `{info['domain']}` | **IP:** `{info['ip']}` | **Reputation:** `{info['reputation']}`")

    elif page == "Comms Outbox":
        st.markdown(f'<div class="subhead-bar"><span class="t">📱 {t("page_comms", lang)}</span></div>', unsafe_allow_html=True)
        outbox = logger_mgr.get_whatsapp_outbox()
        if not outbox:
            st.info(t("comms_empty", lang))
        for out in outbox:
            with st.expander(f"📱 [{out['sent_at']}] {t('lbl_to', lang)} {out['phone']}  •  {t('lbl_status', lang)} {tr(str(out['status']), lang)}"):
                st.code(tr(str(out["message"]), lang), language="text")

    elif page == "Matrix Audit Trail":
        st.markdown(f'<div class="subhead-bar"><span class="t">📜 {t("page_audit", lang)}</span></div>', unsafe_allow_html=True)
        for log in logger_mgr.get_audit_logs(35):
            st.markdown(f"`[{log['timestamp']}]` **`[{tr(str(log['event_type']), lang)}]`** — {html.escape(tr(str(log['details']), lang))}")

    elif page == "Attack Drill":
        st.markdown(f'<div class="subhead-bar"><span class="t">⚔️ {t("page_drill", lang)}</span></div>', unsafe_allow_html=True)
        st.markdown(f"""<div class="panel-wrap"><div class="panel drill-panel">
                <div class="phead">
                    <span class="ptitle">🎯 {t('drill_demo_title', lang)}</span>
                    <span class="badge-live"><span class="dot"></span>{t('badge_armed', lang)}</span>
                </div>
                <div class="rpt-line">{t('drill_intro', lang)}</div>
            </div></div>
            """, unsafe_allow_html=True)
        if st.button(f"⚔️ {t('btn_launch', lang)}", key="launch_drill", use_container_width=True, type="primary"):
            if _DRILL_OK:
                try:
                    st.session_state["attack_drill_result"] = AttackDrill().launch()
                except Exception as _err:
                    st.error(f"Drill failed: {_err}")
        _res = st.session_state.get("attack_drill_result")
        if _res:
            _DSK = {"RED-TEAM PAYLOAD INJECTED": "ds_inject", "PERIMETER INTERCEPT": "ds_intercept",
                    "NEURAL ANALYSIS": "ds_analyze", "VERDICT": "ds_verdict",
                    "ACTIONS EXECUTED": "ds_actions", "LEARNED": "ds_learned", "RESPONSE TIME": "ds_time"}
            _dsteps = ""
            for _s in _res["steps"]:
                _dsteps += f"""<div class="dstep"><span class="dsicon">{_s['icon']}</span><div class="dsbody"><div class="dstitle">{t(_DSK.get(str(_s['title']), str(_s['title'])), lang)}<span class="dstime">{html.escape(str(_s['t']))}</span></div><div class="dsdetail">{tr(html.escape(str(_s['detail'])), lang)}</div></div></div>"""
            st.markdown(f"""<div class="panel-wrap"><div class="panel drill-panel">
                <div class="drill-banner">🎯 {t('drill_banner', lang)} — {html.escape(str(_res['category']))}</div>
                <div class="drill-meta">{t('drill_class', lang)}: <b>{t('cls_' + str(_res['classification']), lang)}</b> &nbsp;·&nbsp; {t('drill_response', lang)}: <b>{_res['elapsed']}s</b> &nbsp;·&nbsp; {t('drill_mode', lang)}: <b>{t('drill_autonomous', lang)}</b></div>
                <div class="dlist">{_dsteps}</div>
                <div class="brain-foot">✅ {t('drill_evidence', lang)} 🔒 {t('nav_quarantine_vault', lang)} &nbsp;·&nbsp; 🧠 {t('panel_brain', lang)} &nbsp;·&nbsp; 📜 {t('nav_matrix_audit_trail', lang)}</div>
            </div></div>
            """, unsafe_allow_html=True)

    elif page == "CISO Report":
        st.markdown(f'<div class="subhead-bar"><span class="t">📄 {t("page_report", lang)}</span></div>', unsafe_allow_html=True)
        if not _RPT_OK:
            st.warning("⚠ ciso_report.py missing or broken — copy ciso_report.py next to app.py and restart.")
        else:
            try:
                if "ciso_report_data" not in st.session_state:   # build once per session (fast nav)
                    _path = CisoReport().save()
                    with open(_path, "rb") as _f:
                        _data = _f.read()
                    st.session_state["ciso_report_data"] = _data
                    st.session_state["ciso_report_path"] = _path
                _data = st.session_state["ciso_report_data"]
                _path = st.session_state["ciso_report_path"]
                st.download_button(f"⬇ {t('btn_download', lang)}", data=_data,
                                   file_name="BEDAR_CISO_Report.html", mime="text/html",
                                   use_container_width=True, key="dl_report")
                st.markdown(f"""<div class="rpt-line">✅ {t('report_ready', lang)} <code>{html.escape(str(_path))}</code> · {t('report_hint', lang)}</div>""", unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                try:
                    components.html(_data.decode("utf-8", "ignore"), height=880, scrolling=True)
                except Exception:
                    st.info("Live preview is not available in this Streamlit version — use the download button above (open in any browser / Save as PDF).")
            except Exception as _err:
                st.error(f"Report generation failed: {_err}")

render_live_soc()
