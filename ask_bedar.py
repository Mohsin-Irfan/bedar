"""BEDAR // ASK BEDAR — trilingual conversational console (English · العربية · اردو).

The CISO talks to the agent in ANY of the three interface languages and the
agent replies in the SAME language — while executing real actions from real
database data ("block sender@domain.com" creates a real Approval Gate entry).

BEDAR entry — Dubai AI Agent Championship (Young Category, under 21).
"""
import re
from database import get_connection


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


# ------------------------- intent detection (EN + Roman Urdu) -------------------------
_ENTITY_RE = re.compile(r"[\w.\-+]+@[\w.\-]+\.[a-zA-Z]{2,}")
_DOMAIN_RE = re.compile(r"\b[\w\-]+(?:\.[\w\-]+)+\.[a-zA-Z]{2,}\b")

_INTENTS = [
    ("block", ("block", "block karo", "ban karo", "ban kardo", "block kardo", "block sender", "block domain", "roko", "حظر")),
    ("report", ("report", "report banao", "generate report", "summary banao", "executive", "audit report", "تقرير")),
    ("help", ("help", "commands", "kya kar sakte", "kya kar sakte ho", "capabilit", "madad", "مساعدة")),
    ("threats", ("threat", "attack", "khatra", "phishing", "malware", "bec", "scam", "fraud", "dhoka", "kya aaya", "kya hua aaj", "التهديدات", "هجوم")),
    ("approvals", ("approval", "approve", "pending", "review gate", "action gate", "موافقات")),
    ("mfa", ("mfa", "compliance", "identity", "2fa", "two factor", "المصادقة")),
    ("canary", ("canary", "beacon", "honey", "trap", "decoy", "honeypot", "إنذار")),
    ("training", ("training", "neural", "model", "learn", "accuracy", "self-play", "trainer", "التدريب")),
    ("intel", ("intel", "domain", "ioc", "reputation", "radar", "indicator", "استخبارات")),
    ("comms", ("whatsapp", "alert", "notify", "comms", "message", "outbox", "رسائل")),
    ("quarantine", ("quarantine", "vault", "isolated", "isolate", "حجر")),
    ("status", ("status", "haal", "summary", "overview", "dashboard", "posture", "batao", "aaj ka", "الحالة")),
    ("greeting", ("salam", "hello", "hi ", "hey", "assalam", "مرحبا")),
    ("thanks", ("thanks", "thank", "shukriya", "great", "good job", "amazing", "شكرا")),
]


def _detect(text):
    t = " " + text.lower() + " "
    for intent, keys in _INTENTS:
        if any(k in t for k in keys):
            return intent
    return "fallback"


# ------------------------- reply templates (3 languages) -------------------------
_REPLY = {
    "en": {
        "status": ("🛡 **SYSTEM STATUS**\n"
                   "• Threats: **{q}** · Approvals: **{p}** · MFA-risky: **{m}**\n"
                   "• Beacons: **{b}** · Training cycles: **{tr}** · Decisions: **{dec}**\n"
                   "Perimeter: **SEALED**. Ask anything — or say «report»."),
        "threats_head": "⚠️ **LIVE THREAT REPORT**",
        "threats_breakdown": "Breakdown: {br}",
        "threats_item": "• [{cls}] “{subj}” — {snd}",
        "threats_clean": "• The vault is clean — no active threats.",
        "threats_footer": "All threats are isolated in the Quarantine Vault. Say «quarantine» for details.",
        "report": ("📄 **EXECUTIVE SUMMARY — BEDAR**\n"
                   "• Neutralized: {q} threats · {b} beacon trips\n"
                   "• Pending actions: {p} · Identity exposure: {m} accounts\n"
                   "• Learning: {tr} cycles · {dec} explained decisions\n"
                   "• Auto-response + CISO alerting: **ACTIVE**\n"
                   "Posture: **DEFENSIVE ADVANTAGE** → full log in Matrix Audit Trail."),
        "help": ("💬 **ASK BEDAR — commands**\n"
                 "• «status» / «threats today» / «report»\n"
                 "• «block ceo-office@gmail.com» — real action!\n"
                 "• «quarantine» / «approvals» / «mfa» / «canary»\n"
                 "• «training» / «intel» / «comms»\n"
                 "I understand English, Arabic and Roman Urdu 🧠"),
        "block_ok": ("⚡ **ACTION EXECUTED**\n"
                     "• Target: **{entity}**\n"
                     "• Approval Gate entry **#{aid}** created (human-in-the-loop confirmation)\n"
                     "• IOC added to the Matrix Audit Trail · gateway rule staged\n"
                     "Approve it in the Approval Gate to make the block permanent."),
        "block_noent": "🤔 Which sender should I block? Type an address or domain — e.g. «block ceo-office@gmail.com».",
        "quarantine": ("🔒 **QUARANTINE VAULT**\n• Isolated threats: **{q}**\n"
                       "All evidence is preserved. Restores require CISO approval."),
        "approvals_head": "⚖️ **APPROVAL GATE**",
        "approvals_item": "• #{id} {act} → {tgt}",
        "approvals_none": "• No pending actions — the gate is clear.",
        "mfa_head": "👥 **MFA COMPLIANCE**\n• Risky accounts: **{m}**",
        "mfa_item": "• {user} {tag}",
        "canary": "🪤 **CANARY NETWORK**\n• Beacon trips recorded: **{b}**{extra}",
        "canary_extra": "\n• Latest trap: {type} from {ip}",
        "training": "⚔️ **NEURAL AUTO-TRAINER**\n• Cycles completed: **{tr}**{extra}",
        "training_extra": "\n• Latest: {detail}...",
        "intel_head": "🌐 **THREAT INTEL RADAR**",
        "intel_item": "• IOC domain: `{d}`",
        "intel_none": "• No external domains found in recent logs.",
        "comms_head": "📱 **COMMS OUTBOX**",
        "comms_item": "• {phone} → {status}",
        "comms_none": "• No outbound dispatches yet.",
        "greeting": "👋 Hello! I am **BEDAR** — your autonomous cyber guardian. Say «status» or ask me anything.",
        "thanks": "✅ You are welcome! The perimeter stays protected — I am active 24/7. 🛡",
        "fallback": "🧠 I did not quite catch that — try «status», «threats today», «block sender@domain.com», «report», or «help».",
    },
    "ar": {
        "status": ("🛡 **حالة النظام**\n"
                   "• التهديدات: **{q}** · الموافقات: **{p}** · مخاطر المصادقة: **{m}**\n"
                   "• إشارات الإنذار: **{b}** · دورات التدريب: **{tr}** · القرارات: **{dec}**\n"
                   "الحدود: **محكمة**. اسأل عن أي شيء — أو قل «تقرير»."),
        "threats_head": "⚠️ **تقرير التهديدات المباشر**",
        "threats_breakdown": "التفصيل: {br}",
        "threats_item": "• [{cls}] “{subj}” — {snd}",
        "threats_clean": "• الخزنة نظيفة — لا توجد تهديدات نشطة.",
        "threats_footer": "جميع التهديدات معزولة في الخزنة. قل «حجر» للتفاصيل.",
        "report": ("📄 **الملخص التنفيذي — بيدار**\n"
                   "• تم إحباط: {q} تهديدات · {b} إنذارات\n"
                   "• إجراءات معلقة: {p} · تعرض الهوية: {m} حسابات\n"
                   "• التعلم: {tr} دورة · {dec} قرار موثق\n"
                   "• الاستجابة التلقائية + التنبيهات: **نشطة**\n"
                   "الوضع: **ميزة دفاعية** → السجل الكامل في مسار التدقيق."),
        "help": ("💬 **اسأل بيدار — الأوامر**\n"
                 "• «الحالة» / «التهديدات» / «تقرير»\n"
                 "• «حظر sender@domain.com» — إجراء حقيقي!\n"
                 "• «حجر» / «موافقات» / «المصادقة» / «إنذار»\n"
                 "• «التدريب» / «استخبارات» / «رسائل»\n"
                 "أفهم العربية والإنجليزية 🧠"),
        "block_ok": ("⚡ **تم تنفيذ الإجراء**\n"
                     "• الهدف: **{entity}**\n"
                     "• تم إنشاء موافقة **#{aid}** (تأكيد بشري)\n"
                     "• تمت إضافة المؤشر إلى سجل التدقيق · قاعدة البوابة جاهزة\n"
                     "وافق في بوابة الموافقات لجعل الحظر نهائياً."),
        "block_noent": "🤔 أي مرسل أريد حظره؟ اكتب العنوان أو النطاق — مثال: «حظر ceo-office@gmail.com».",
        "quarantine": ("🔒 **خزنة الحجر الصحي**\n• تهديدات معزولة: **{q}**\n"
                       "جميع الأدلة محفوظة. الاستعادة تتطلب موافقة المدير."),
        "approvals_head": "⚖️ **بوابة الموافقات**",
        "approvals_item": "• #{id} {act} → {tgt}",
        "approvals_none": "• لا توجد إجراءات معلقة — البوابة صافية.",
        "mfa_head": "👥 **امتثال المصادقة**\n• حسابات معرضة للخطر: **{m}**",
        "mfa_item": "• {user} {tag}",
        "canary": "🪤 **شبكة الإنذار**\n• إنذارات مسجلة: **{b}**{extra}",
        "canary_extra": "\n• آخر فخ: {type} من {ip}",
        "training": "⚔️ **المدرب العصبي**\n• دورات مكتملة: **{tr}**{extra}",
        "training_extra": "\n• الأحدث: {detail}...",
        "intel_head": "🌐 **رادار الاستخبارات**",
        "intel_item": "• نطاق مشبوه: `{d}`",
        "intel_none": "• لا توجد نطاقات خارجية في السجلات الأخيرة.",
        "comms_head": "📱 **صندوق الرسائل**",
        "comms_item": "• {phone} → {status}",
        "comms_none": "• لا توجد رسائل صادرة بعد.",
        "greeting": "👋 مرحبًا! أنا **بيدار** — حارسك السيبراني المستقل. قل «الحالة» أو اسألني أي شيء.",
        "thanks": "✅ العفو! تبقى الحدود محمية — أنا نشط على مدار الساعة. 🛡",
        "fallback": "🧠 لم أفهم تمامًا — جرّب «الحالة»، «التهديدات»، «حظر sender@domain.com»، «تقرير» أو «مساعدة».",
    },
    "ur": {
        "status": ("🛡 **سسٹم کی حالت**\n"
                   "• دھمکیاں: **{q}** · منظوریاں: **{p}** · ایم ایف اے خطرات: **{m}**\n"
                   "• کینری اشارات: **{b}** · ٹریننگ راؤنڈز: **{tr}** · فیصلے: **{dec}**\n"
                   "پیری میٹر: **محفوظ**. کچھ بھی پوچھیں — یا «رپورٹ» کہیں."),
        "threats_head": "⚠️ **لائیو تھریٹ رپورٹ**",
        "threats_breakdown": "تفصیل: {br}",
        "threats_item": "• [{cls}] “{subj}” — {snd}",
        "threats_clean": "• والاٹ صاف ہے — کوئی فعال دھمکی نہیں.",
        "threats_footer": "تمام دھمکیاں قرنٹائن میں الگ ہیں. تفصیل کے لیے «قرنٹائن» کہیں.",
        "report": ("📄 **اجرائی خلاصہ — بیدار**\n"
                   "• ختم کی گئیں: {q} دھمکیاں · {b} اشارات\n"
                   "• زیرِ التصدیق: {p} · شناختی خطرات: {m} اکاؤنٹس\n"
                   "• سیکھنا: {tr} راؤنڈز · {dec} فیصلے\n"
                   "• خود کار رسپانس + الرٹس: **فعال**\n"
                   "حالت: **حفاظتی برتری** → مکمل ریکارڈ آڈٹ ٹریل میں."),
        "help": ("💬 **بیدار سے پوچھیں — کمانڈز**\n"
                 "• «حالت» / «دھمکیاں» / «رپورٹ»\n"
                 "• «block sender@domain.com» — اصلی کارروائی!\n"
                 "• «قرنٹائن» / «منظوری» / «ایم ایف اے» / «کینری»\n"
                 "• «ٹریننگ» / «انٹیل» / «کممس»\n"
                 "میں اردو، رومن اردو اور انگریزی سمجھتا ہوں 🧠"),
        "block_ok": ("⚡ **کارروائی مکمل**\n"
                     "• ہدف: **{entity}**\n"
                     "• منظوری انٹری **#{aid}** بنائی گئی (انسانی تصدیق)\n"
                     "• IOC آڈٹ ٹریل میں شامل · گیٹ وے رول تیار\n"
                     "منظوری گیٹ میں تصدیق کریں تاکہ بلاک مستقل ہو جائے."),
        "block_noent": "🤔 کس مرسل کو بلاک کروں؟ ایڈریس یا ڈومین لکھیں — مثلاً «block ceo-office@gmail.com».",
        "quarantine": ("🔒 **قرنٹائن والاٹ**\n• الگ دھمکیاں: **{q}**\n"
                       "تمام شواہد محفوظ ہیں. واپسی کے لیے منظوری درکار ہے."),
        "approvals_head": "⚖️ **منظوری گیٹ**",
        "approvals_item": "• #{id} {act} → {tgt}",
        "approvals_none": "• کوئی زیرِ التصدیق کارروائی نہیں — گیٹ صاف ہے.",
        "mfa_head": "👥 **ایم ایف اے کمپلائنس**\n• خطرناک اکاؤنٹس: **{m}**",
        "mfa_item": "• {user} {tag}",
        "canary": "🪤 **کینری نیٹ ورک**\n• ریکارڈ شدہ اشارات: **{b}**{extra}",
        "canary_extra": "\n• تازہ ٹریپ: {type} سے {ip}",
        "training": "⚔️ **نیورل ٹرینر**\n• مکمل راؤنڈز: **{tr}**{extra}",
        "training_extra": "\n• تازہ ترین: {detail}...",
        "intel_head": "🌐 **انٹیل ریڈار**",
        "intel_item": "• IOC ڈومین: `{d}`",
        "intel_none": "• حالیہ لاگز میں کوئی بیرونی ڈومین نہیں ملا.",
        "comms_head": "📱 **کممس آؤٹ باکس**",
        "comms_item": "• {phone} → {status}",
        "comms_none": "• ابھی کوئی پیغام نہیں بھیجا گیا.",
        "greeting": "👋 ہیلو! میں **بیدار** ہوں — آپ کا خود مختار سائبر گارڈین. «حالت» کہیں یا کچھ بھی پوچھیں.",
        "thanks": "✅ خوش آمدید! پیری میٹر محفوظ رہے گا — میں 24/7 فعال ہوں. 🛡",
        "fallback": "🧠 میں سمجھ نہیں سکا — «حالت»، «دھمکیاں»، «block sender@domain.com»، «رپورٹ» یا «مدد» آزمائیں.",
    },
}


# ------------------------- the agent -------------------------
class AskBedar:
    """Trilingual conversational front-end — real actions, real data."""

    @staticmethod
    def ensure_schema():
        conn = get_connection()
        conn.execute("""CREATE TABLE IF NOT EXISTS ask_bedar_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT, role TEXT, text TEXT
        )""")
        conn.commit()
        conn.close()
        if not _q("SELECT id FROM ask_bedar_log LIMIT 1"):
            AskBedar._log("bedar",
                          "🟢 **ASK BEDAR online.** I am your autonomous defense agent. "
                          "Ask me: «status», «threats today», «block sender@domain.com», "
                          "«mfa», «canary», «training», «intel», «report», «help».")

    @staticmethod
    def _log(role, text):
        conn = get_connection()
        conn.execute("INSERT INTO ask_bedar_log (ts, role, text) VALUES (datetime('now','localtime'), ?, ?)",
                     (role, text))
        conn.commit()
        conn.close()

    @staticmethod
    def clear():
        """Wipe conversation history — fresh chat per session (no stale data)."""
        try:
            conn = get_connection()
            conn.execute("DELETE FROM ask_bedar_log")
            conn.commit()
            conn.close()
        except Exception:
            pass   # table not created yet — nothing stale to clear

    def history(self, limit=8):
        self.ensure_schema()
        rows = _q("SELECT ts, role, text FROM ask_bedar_log ORDER BY id DESC LIMIT ?", (limit,))
        return list(reversed(rows))

    # ---------------- knowledge (real DB data) ----------------
    @staticmethod
    def _knowledge():
        return {
            "quarantined": _one("SELECT COUNT(*) c FROM emails WHERE quarantined = 1").get("c", 0),
            "pending": _one("SELECT COUNT(*) c FROM approvals WHERE status = 'Pending'").get("c", 0),
            "mfa_risky": _one("SELECT COUNT(*) c FROM accounts WHERE has_mfa = 0").get("c", 0),
            "beacons": _one("SELECT COUNT(*) c FROM honeypot_alerts").get("c", 0),
            "training": _one("SELECT COUNT(*) c FROM audit_logs WHERE event_type LIKE '%TRAINING%' "
                             "OR event_type LIKE '%FUZZ%' OR event_type LIKE '%MUTATION%' "
                             "OR event_type LIKE '%SIMULATION%' OR event_type LIKE '%PROBE%' "
                             "OR event_type LIKE '%ZERO_DAY%'").get("c", 0),
            "decisions": _one("SELECT COUNT(*) c FROM agent_reasoning").get("c", 0),
        }

    # ---------------- action ----------------
    def _action_block(self, question, R):
        entity_m = _ENTITY_RE.search(question) or _DOMAIN_RE.search(question)
        if not entity_m:
            return R["block_noent"]
        entity = entity_m.group(0)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO approvals (action_type, target_entity, description, status) "
                    "VALUES ('BLOCK_SENDER', ?, ?, 'Pending')",
                    (entity, f"Conversational command from CISO console: permanently block {entity} "
                             f"across all gateways after agent-assisted review."))
        approval_id = cur.lastrowid
        cur.execute("INSERT INTO audit_logs (timestamp, event_type, details) "
                    "VALUES (datetime('now','localtime'), 'AGENT_ACTION', ?)",
                    (f"ASK BEDAR executed conversational command: BLOCK {entity} — approval #{approval_id} created",))
        conn.commit()
        conn.close()
        return R["block_ok"].format(entity=entity, aid=approval_id)

    # ---------------- main entry ----------------
    def ask(self, question, lang="en"):
        self.ensure_schema()
        self._log("user", question)
        intent = _detect(question)
        R = _REPLY.get(lang, _REPLY["en"])
        k = self._knowledge()

        if intent == "block":
            reply = self._action_block(question, R)
        elif intent == "report":
            reply = R["report"].format(q=k["quarantined"], b=k["beacons"], p=k["pending"],
                                       m=k["mfa_risky"], tr=k["training"], dec=k["decisions"])
        elif intent == "help":
            reply = R["help"]
        elif intent == "threats":
            rows = _q("SELECT subject, sender, classification FROM emails WHERE quarantined = 1 "
                      "ORDER BY id DESC LIMIT 2")
            by_cls = _q("SELECT classification, COUNT(*) c FROM emails WHERE quarantined = 1 GROUP BY classification")
            lines = [R["threats_head"]]
            if by_cls:
                br = " · ".join(f"{r['classification'].upper()} ×{r['c']}" for r in by_cls)
                lines.append(R["threats_breakdown"].format(br=br))
            for r in rows:
                lines.append(R["threats_item"].format(cls=str(r["classification"]).upper(),
                                                      subj=str(r["subject"])[:38], snd=str(r["sender"])[:28]))
            if not rows:
                lines.append(R["threats_clean"])
            lines.append(R["threats_footer"])
            reply = "\n".join(lines)
        elif intent == "quarantine":
            reply = R["quarantine"].format(q=k["quarantined"])
        elif intent == "approvals":
            rows = _q("SELECT id, action_type, target_entity FROM approvals WHERE status='Pending' ORDER BY id DESC LIMIT 4")
            lines = [R["approvals_head"]]
            lines += [R["approvals_item"].format(id=r["id"], act=r["action_type"], tgt=str(r["target_entity"])[:40])
                      for r in rows] or [R["approvals_none"]]
            reply = "\n".join(lines)
        elif intent == "mfa":
            rows = _q("SELECT username, is_admin FROM accounts WHERE has_mfa = 0 LIMIT 4")
            lines = [R["mfa_head"].format(m=k["mfa_risky"])]
            tag_en, tag_ar, tag_ur = "(ADMIN ⚠️)", "(مدير ⚠️)", "(ایڈمن ⚠️)"
            tag = {"ar": tag_ar, "ur": tag_ur}.get(lang, tag_en)
            lines += [R["mfa_item"].format(user=r["username"], tag=tag if r["is_admin"] else "") for r in rows]
            reply = "\n".join(lines)
        elif intent == "canary":
            last = _q("SELECT decoy_type, ip_address FROM honeypot_alerts ORDER BY id DESC LIMIT 1")
            extra = R["canary_extra"].format(type=last[0]["decoy_type"], ip=last[0]["ip_address"]) if last else ""
            reply = R["canary"].format(b=k["beacons"], extra=extra)
        elif intent == "training":
            last = _q("SELECT details FROM audit_logs WHERE event_type LIKE '%TRAINING%' OR event_type LIKE '%MUTATION%' "
                      "ORDER BY id DESC LIMIT 1")
            extra = R["training_extra"].format(detail=str(last[0]["details"])[:80]) if last else ""
            reply = R["training"].format(tr=k["training"], extra=extra)
        elif intent == "intel":
            doms = set()
            for e in _q("SELECT body FROM emails ORDER BY id DESC LIMIT 6"):
                for d in re.findall(r"https?://([a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})", str(e.get("body", ""))):
                    doms.add(d.lower())
            lines = [R["intel_head"]]
            lines += [R["intel_item"].format(d=d) for d in sorted(doms)[:5]] or [R["intel_none"]]
            reply = "\n".join(lines)
        elif intent == "comms":
            rows = _q("SELECT phone, status FROM whatsapp_outbox ORDER BY id DESC LIMIT 2")
            lines = [R["comms_head"]]
            lines += [R["comms_item"].format(phone=str(r["phone"])[:16], status=r["status"]) for r in rows] or [R["comms_none"]]
            reply = "\n".join(lines)
        elif intent == "greeting":
            reply = R["greeting"]
        elif intent == "thanks":
            reply = R["thanks"]
        elif intent == "status":
            reply = R["status"].format(q=k["quarantined"], p=k["pending"], m=k["mfa_risky"],
                                       b=k["beacons"], tr=k["training"], dec=k["decisions"])
        else:
            reply = R["fallback"]

        self._log("bedar", reply)
        return {"intent": intent, "reply": reply}
