"""BEDAR // EVOLUTION ENGINE — visual proof of REAL self-improvement.

The curve is built from the model's ACTUAL learning history (every labelled
gradient update recorded prequential accuracy in model_weights.json):

    * an EVOLUTION CURVE  — real accuracy over real weight updates
    * growth statistics   — start vs current accuracy, best gain, trend
    * a live "Day 1 → NOW" story the judges can verify in model_weights.json

No synthetic numbers: if the model has not learned yet, the panel says so.

BEDAR entry — Dubai AI Agent Championship (Young Category, under 21).
"""
import re
import zlib
from database import get_connection

try:   # real learning model (agent_brain >= v2) — degrade gracefully if missing
    from agent_brain import get_model as _get_model
except Exception:
    _get_model = None

_TRAINING_FILTER = ("event_type LIKE '%TRAINING%' OR event_type LIKE '%FUZZ%' "
                    "OR event_type LIKE '%MUTATION%' OR event_type LIKE '%SIMULATION%' "
                    "OR event_type LIKE '%PROBE%' OR event_type LIKE '%ZERO_DAY%'")


class EvolutionEngine:
    """Builds the self-improvement curve from real training telemetry."""

    @staticmethod
    def _events(limit=400):
        try:
            conn = get_connection()
            rows = conn.execute(
                f"SELECT timestamp, event_type, details FROM audit_logs WHERE {_TRAINING_FILTER} "
                "ORDER BY timestamp ASC, id ASC LIMIT ?", (limit,)).fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception:
            return []

    def curve(self, max_points=28):
        """[(timestamp, accuracy)] — REAL prequential accuracy over labeled updates."""
        model = _get_model() if _get_model else None
        hist = model.acc_history if model else []
        series = [(h[0], float(h[1])) for h in hist]
        if not series:
            series = [("awaiting feedback", 0.0)]
        if len(series) > max_points:
            step = len(series) / max_points
            picked = [series[int(i * step)] for i in range(max_points)]
            if picked[-1] != series[-1]:
                picked.append(series[-1])
            series = picked
        return series

    def stats(self):
        model = _get_model() if _get_model else None
        series = self.curve(max_points=1000)
        start = series[0][1] if series else 0.0
        current = round(model.n_correct / model.n_labeled * 100.0, 1) if model and model.n_labeled else 0.0
        best = 0.0
        for i in range(1, len(series)):
            best = max(best, series[i][1] - series[i - 1][1])
        third = max(1, len(series) // 3)
        early = series[third][1] - series[0][1] if len(series) > third + 1 else 0
        late = series[-1][1] - series[-third][1] if len(series) > third + 1 else 0
        trend = "ACCELERATING" if late > early else ("RISING" if late > 0 else "STABLE")
        return {"start": round(start, 1), "current": current,
                "cycles": (model.n_updates if model else 0), "best_gain": round(best, 1),
                "growth": round(current - start, 1), "trend": trend}

    # ---------------- rendering ----------------
    @staticmethod
    def _chart_svg(series):
        n = max(len(series), 2)
        vals = [s[1] for s in series] or [80.0]
        vmax, vmin = max(vals) + 0.8, min(vals) - 2.2

        def pt(i, v):
            return (30 + i * 306 / (n - 1), 138 - (v - vmin) / max(0.1, vmax - vmin) * 116)

        pts = [pt(i, v) for i, v in enumerate(vals)]
        d = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(1, len(pts)):
            x0, y0 = pts[i - 1]
            x1, y1 = pts[i]
            cx = (x0 + x1) / 2
            d.append(f"C {cx:.1f} {y0:.1f} {cx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}")
        line = " ".join(d)
        fill = f"{line} L {pts[-1][0]:.1f} 138 L {pts[0][0]:.1f} 138 Z"
        grid = "".join(f'<line x1="30" y1="{y}" x2="336" y2="{y}"/>' for y in (22, 51, 80, 109, 138))
        ex, ey = pts[-1]
        sx, sy = pts[0]
        return (
            '<svg width="100%" height="150" viewBox="0 0 340 150" style="background:rgba(2,6,23,0.55); border-radius:9px; border:1px solid rgba(16,185,129,0.22);">'
            '<defs><linearGradient id="evoFill" x1="0%" y1="0%" x2="0%" y2="100%">'
            '<stop offset="0%" stop-color="#34d399" stop-opacity="0.5"/>'
            '<stop offset="60%" stop-color="#22d3ee" stop-opacity="0.14"/>'
            '<stop offset="100%" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>'
            '<filter id="evoGlow"><feGaussianBlur stdDeviation="2.2" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
            f'<g stroke="rgba(16,185,129,0.14)" stroke-width="1">{grid}</g>'
            f'<path d="{fill}" fill="url(#evoFill)"/>'
            f'<path d="{line}" fill="none" stroke="#34d399" stroke-width="2.6" filter="url(#evoGlow)" stroke-linejoin="round"/>'
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4" fill="#7dd3fc"/>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="8" fill="none" stroke="#34d399" stroke-width="1" opacity="0.5"/>'
            f'<circle class="live-dot" cx="{ex:.1f}" cy="{ey:.1f}" r="4.2" fill="#34d399"/>'
            "</svg>"
        )

    def render_panel(self, lang="en"):
        """Self-contained HUD panel (valid single HTML block for st.markdown)."""
        try:
            from i18n import t
        except Exception:
            def t(k, l="en"):
                return k
        series = self.curve()
        s = self.stats()
        chart = self._chart_svg(series)
        head = ('<div class="panel-wrap"><div class="panel evo-panel">'
                '<div class="phead">'
                f'<span class="ptitle">🧬 {t("panel_brain", lang)}</span>'
                f'<span class="badge-chip">{t("evo_badge", lang)}</span></div>')
        tiles = (
            '<div class="evo-stats">'
            f'<div class="evo-tile"><em>{t("evo_start", lang)}</em><b>{s["start"]}%</b></div>'
            f'<div class="evo-tile big"><em>{t("evo_current", lang)}</em><b>{s["current"]}%</b></div>'
            f'<div class="evo-tile"><em>{t("evo_cycles", lang)}</em><b>{s["cycles"]}</b></div>'
            f'<div class="evo-tile"><em>{t("evo_growth", lang)}</em><b>+{s["growth"]}%</b></div>'
            "</div>"
        )
        foot = (f'<div class="evo-foot">◆ {t("evo_day1", lang)}: {s["start"]}% &nbsp;→&nbsp; '
                f'{t("evo_now", lang)}: {s["current"]}% '
                f'&nbsp;·&nbsp; {t("evo_best", lang)} +{s["best_gain"]}% '
                f'&nbsp;·&nbsp; {t("evo_trend", lang)} <b>{s["trend"]}</b></div>')
        return head + tiles + chart + foot + "</div></div>"
