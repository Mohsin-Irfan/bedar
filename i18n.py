"""BEDAR // I18N — full interface localization engine.

One selector switches the ENTIRE agent — navigation, hero, cards, panels,
buttons, pages, agent brain labels and the conversational assistant —
between three languages:

    English   ·   العربية (Arabic, RTL)   ·   اردو (Urdu, RTL)

Usage in app.py:
    from i18n import t, UI_LANGS, RTL_LANGS
    lang = st.session_state.get("ui_lang", "en")
    st.markdown(t("nav_dashboard", lang))       -> "Dashboard" / "لوحة التحكم" / "ڈیش بورڈ"

BEDAR entry — Dubai AI Agent Championship (Young Category, under 21).
"""

UI_LANGS = {"en": "English", "ar": "العربية", "ur": "اردو"}
RTL_LANGS = ("ar", "ur")

import os  # noqa: E402  (used by the auto-translate engine below)

_STR = {
    # ------------------------------------------------------------------ ENGLISH
    "en": {
        "nav_dashboard": "Dashboard", "nav_quarantine_vault": "Quarantine Vault",
        "nav_approval_gate": "Approval Gate", "nav_mfa_compliance": "MFA Compliance",
        "nav_canary_beacons": "Canary Beacons", "nav_neural_auto-trainer": "Neural Auto-Trainer",
        "nav_threat_intel_radar": "Threat Intel Radar", "nav_comms_outbox": "Comms Outbox",
        "nav_matrix_audit_trail": "Matrix Audit Trail", "nav_attack_drill": "Attack Drill",
        "nav_ciso_report": "CISO Report",
        "hero_sub": "Quantum Autonomous Defense Matrix",
        "hero_tag": "Autonomous Threat Interdiction &nbsp;·&nbsp; Self-Healing Neural Defense Core",
        "hero_pill": "Holistic Protection Protocol : ENGAGED",
        "hero_online": "System Online", "hero_threats": "Threats Neutralized",
        "hero_last24": "Last 24 Hours",
        "card_matrix": "MATRIX STATUS", "card_matrix_sub": "All Systems Operational",
        "card_vault": "ISOLATED VAULT", "card_vault_sub": "Active Quarantine",
        "card_gate": "ACTION GATE", "card_gate_pending": "Pending Review", "card_gate_none": "No Pending",
        "card_mfa": "MFA RISKY", "card_mfa_sub": "Critical Admin Exposure",
        "card_train": "NEURAL TRAINING", "card_train_sub": "Real Weight Updates",
        "panel_map": "THREAT INTELLIGENCE MAP", "panel_analytics": "REAL-TIME ANALYTICS",
        "panel_activity": "RECENT ACTIVITY", "panel_brain": "AGENT BRAIN · LIVE REASONING STREAM",
        "badge_live": "LIVE", "badge_thinking": "THINKING", "badge_armed": "ARMED",
        "step_observed": "OBSERVED", "step_reasoning": "REASONING", "step_decision": "DECISION",
        "step_action": "ACTION", "step_learned": "LEARNED",
        "page_vault": "Isolated Threat Vault", "page_gate": "Human-in-the-Loop CISO Action Gate",
        "page_mfa": "Identity & MFA Compliance", "page_canary": "Automated Canary Beacons & Honeytokens",
        "page_trainer": "Continuous Autonomous Neural Self-Trainer",
        "page_intel": "Threat Intelligence & Domain IOC Radar",
        "page_comms": "WhatsApp CISO Bridge Outbox", "page_audit": "Immutable Matrix Audit Trail",
        "page_drill": "Red-Team Attack Drill", "page_report": "CISO Executive Report",
        "btn_launch": "LAUNCH RED-TEAM ATTACK", "btn_ask": "ASK BEDAR", "btn_terminate": "Terminate Link",
        "btn_status": "Status", "btn_threats": "Threats", "btn_report": "Report", "btn_help": "Help",
        "chat_placeholder": "type here… (e.g. block sender@domain.com)",
        "drill_banner": "ATTACK NEUTRALIZED", "drill_class": "CLASSIFICATION",
        "drill_response": "RESPONSE TIME", "drill_mode": "MODE", "drill_autonomous": "FULLY AUTONOMOUS",
        "drill_evidence": "EVIDENCE LIVE IN:",
        "ds_inject": "RED-TEAM PAYLOAD INJECTED", "ds_intercept": "PERIMETER INTERCEPT",
        "ds_analyze": "NEURAL ANALYSIS", "ds_verdict": "VERDICT",
        "ds_actions": "ACTIONS EXECUTED", "ds_learned": "LEARNED", "ds_time": "RESPONSE TIME",
        "tagline": "PREDICT &nbsp;·&nbsp; INTERDICT &nbsp;·&nbsp; ADAPT &nbsp;·&nbsp; EVOLVE",
        "val_secure": "SECURE", "view_all": "View All",
        "stat_threats": "Threats Blocked", "stat_threats_sub": "Last 24h total",
        "stat_response": "Response Time", "stat_response_sub": "Average latency",
        "stat_detection": "Detection Rate", "stat_detection_sub": "Neural engine",
        "legend_critical": "Critical", "legend_high": "High", "legend_medium": "Medium", "legend_low": "Low",
        "toast_i_t": "PERIMETER INTERDICTION", "toast_i_b": "Hostile node 185.220.101.44 auto-isolated · signature committed to IOC ledger",
        "toast_n_t": "AUTONOMOUS CONTAINMENT", "toast_n_b": "Trojan.Generic.KD quarantined — blast radius sealed · zero lateral movement",
        "toast_u_t": "NEURAL WEIGHTS RECALIBRATED", "toast_u_b": "Online gradient update applied · live accuracy",
        "vitals_title": "SYSTEM VITALS", "vitals_core": "QUANTUM CORE",
        "vitals_load": "NEURAL LOAD", "vitals_uplink": "THREAT UPLINK",
        "ai_name": "AI AGENT", "ai_online": "ONLINE", "ai_mode": "Autonomous Mode Active",
        "empty_activity": "Awaiting telemetry events...",
        "cls_bec": "BEC", "cls_phishing": "PHISHING", "cls_malware": "MALWARE",
        "cls_suspicious": "SUSPICIOUS", "cls_clean": "CLEAN", "cls_intrusion": "INTRUSION",
        "lbl_confidence": "CONFIDENCE", "lbl_decision_n": "DECISION #",
        "lbl_email": "EMAIL", "lbl_beacon": "BEACON",
        "brain_foot_dec": "DECISIONS MADE", "brain_foot_avg": "AVG CONFIDENCE",
        "brain_foot_auto": "AUTONOMOUS MODE: ON",
        "drill_intro": "Launch a simulated real-world attack — BEC fraud, spear phishing, malware drop or credential harvest, in English, Arabic or Urdu — and watch the autonomous agent intercept, reason, decide and respond end to end in seconds. Every step writes real evidence into the Quarantine Vault, the Agent Brain stream and the Matrix Audit Trail.",
        "drill_demo_title": "LIVE RED-TEAM DEMONSTRATION",
        "vault_empty": "✅ Vault secure. Zero anomalies detected.",
        "gate_clear": "✅ All escalations resolved.",
        "intel_empty": "No external URLs/domains detected in recent logs.",
        "comms_empty": "No outbound comms dispatches logged yet.",
        "trainer_caption": "BEDAR runs automated adversarial training loops continuously in the background.",
        "canary_target_label": "Decoy Asset Target", "canary_status": "Quantum Beacon Status: ARMED",
        "canary_intrusions": "Real-Time Beacon Intrusions", "canary_trap_lbl": "Trap",
        "canary_empty": "🛡️ Perimeter intact. No beacon triggers recorded.",
        "btn_download": "DOWNLOAD CISO REPORT (HTML)",
        "report_ready": "Report ready — saved to:",
        "report_hint": "press the download button above or use Save as PDF in the preview below.",
        "lbl_from": "From:", "lbl_action": "ACTION #", "lbl_user": "USER", "lbl_admin": "ADMIN",
        "lbl_to": "To:", "lbl_status": "Status:",
        "evo_start": "START", "evo_current": "CURRENT ACCURACY", "evo_cycles": "TRAINING CYCLES",
        "evo_growth": "TOTAL GROWTH", "evo_badge": "MODEL GROWTH ▲",
        "evo_day1": "Day 1", "evo_now": "NOW", "evo_best": "best cycle gain", "evo_trend": "trend",
        "lang_title": "◆ SELECT LANGUAGE ◆",
    },
    # ------------------------------------------------------------------ ARABIC
    "ar": {
        "nav_dashboard": "لوحة التحكم", "nav_quarantine_vault": "خزنة الحجر الصحي",
        "nav_approval_gate": "بوابة الموافقات", "nav_mfa_compliance": "امتثال المصادقة",
        "nav_canary_beacons": "إشارات الإنذار", "nav_neural_auto-trainer": "المدرب العصبي",
        "nav_threat_intel_radar": "رادار الاستخبارات", "nav_comms_outbox": "صندوق الرسائل",
        "nav_matrix_audit_trail": "سجل التدقيق", "nav_attack_drill": "تمرين الهجوم",
        "nav_ciso_report": "تقرير المدير الأمني",
        "hero_sub": "مصفوفة الدفاع المستقلة الكمية",
        "hero_tag": "اعتراض تهديدات مستقل &nbsp;·&nbsp; نواة دفاع عصبية ذاتية الشفاء",
        "hero_pill": "بروتوكول الحماية الشاملة : مُفعّل",
        "hero_online": "النظام متصل", "hero_threats": "التهديدات المحايدة",
        "hero_last24": "آخر 24 ساعة",
        "card_matrix": "حالة المصفوفة", "card_matrix_sub": "جميع الأنظمة تعمل",
        "card_vault": "الخزنة المعزولة", "card_vault_sub": "حجر نشط",
        "card_gate": "بوابة الإجراءات", "card_gate_pending": "قيد المراجعة", "card_gate_none": "لا يوجد معلق",
        "card_mfa": "مخاطر المصادقة", "card_mfa_sub": "تعرض إداري حرج",
        "card_train": "التدريب العصبي", "card_train_sub": "تحديثات أوزان حقيقية",
        "panel_map": "خريطة الاستخبارات الأمنية", "panel_analytics": "تحليلات لحظية",
        "panel_activity": "النشاط الأخير", "panel_brain": "دماغ الوكيل · تدفق التفكير المباشر",
        "badge_live": "مباشر", "badge_thinking": "يفكر", "badge_armed": "جاهز",
        "step_observed": "الملاحظة", "step_reasoning": "الاستدلال", "step_decision": "القرار",
        "step_action": "الإجراء", "step_learned": "التعلم",
        "page_vault": "خزنة التهديدات المعزولة", "page_gate": "بوابة الإجراءات",
        "page_mfa": "الهوية والامتثال", "page_canary": "إشارات الإنذار التلقائية",
        "page_trainer": "المدرب العصبي المستمر", "page_intel": "رادار الاستخبارات والمؤشرات",
        "page_comms": "صندوق الرسائل", "page_audit": "سجل التدقيق",
        "page_drill": "تمرين الهجوم الأحمر", "page_report": "التقرير التنفيذي",
        "btn_launch": "إطلاق هجوم تجريبي", "btn_ask": "اسأل بيدار", "btn_terminate": "إنهاء الاتصال",
        "btn_status": "الحالة", "btn_threats": "التهديدات", "btn_report": "التقرير", "btn_help": "المساعدة",
        "chat_placeholder": "اكتب هنا… (مثال: حظر sender@domain.com)",
        "drill_banner": "تم إحباط الهجوم", "drill_class": "التصنيف",
        "drill_response": "زمن الاستجابة", "drill_mode": "الوضع", "drill_autonomous": "مستقل بالكامل",
        "drill_evidence": "الأدلة مباشرة في:",
        "ds_inject": "إدخال الحمولة الهجومية", "ds_intercept": "الاعتراض على الحدود",
        "ds_analyze": "التحليل العصبي", "ds_verdict": "الحكم",
        "ds_actions": "تنفيذ الإجراءات", "ds_learned": "التعلم", "ds_time": "زمن الاستجابة",
        "tagline": "التنبؤ &nbsp;·&nbsp; الاعتراض &nbsp;·&nbsp; التكيف &nbsp;·&nbsp; التطور",
        "val_secure": "آمن", "view_all": "عرض الكل",
        "stat_threats": "التهديدات المحجوبة", "stat_threats_sub": "إجمالي آخر 24 ساعة",
        "stat_response": "زمن الاستجابة", "stat_response_sub": "متوسط الزمن",
        "stat_detection": "معدل الكشف", "stat_detection_sub": "المحرك العصبي",
        "legend_critical": "حرج", "legend_high": "عالٍ", "legend_medium": "متوسط", "legend_low": "منخفض",
        "toast_i_t": "اعتراض على الحدود", "toast_i_b": "تم عزل العقدة المعادية 185.220.101.44 تلقائيًا · سُجّلت البصمة في سجل المؤشرات",
        "toast_n_t": "احتواء مستقل", "toast_n_b": "تم حجر Trojan.Generic.KD — أُغلق نطاق التأثير · دون حركة جانبية",
        "toast_u_t": "إعادة معايرة الأوزان العصبية", "toast_u_b": "تم تطبيق تحديث التدرّج عبر الإنترنت · الدقة الحية",
        "vitals_title": "حالة النظام", "vitals_core": "النواة الكمية",
        "vitals_load": "الحمل العصبي", "vitals_uplink": "الاتصال الأمني",
        "ai_name": "الوكيل الذكي", "ai_online": "متصل", "ai_mode": "الوضع المستقل نشط",
        "empty_activity": "في انتظار الأحداث...",
        "cls_bec": "احتيال", "cls_phishing": "تصيد", "cls_malware": "برمجيات خبيثة",
        "cls_suspicious": "مشبوه", "cls_clean": "نظيف", "cls_intrusion": "اختراق",
        "lbl_confidence": "الثقة", "lbl_decision_n": "قرار #",
        "lbl_email": "بريد", "lbl_beacon": "إشارة",
        "brain_foot_dec": "القرارات المتخذة", "brain_foot_avg": "متوسط الثقة",
        "brain_foot_auto": "الوضع المستقل: نشط",
        "drill_intro": "أطلق هجومًا تجريبيًا واقعيًا — احتيال تنفيذي، تصيد، برمجيات خبيثة أو سرقة بيانات، بالعربية أو الإنجليزية أو الأردية — وشاهد الوكيل المستقل يعترض ويستدل ويقرر ويستجيب في ثوانٍ. كل خطوة تكتب أدلة حقيقية في الخزنة ودماغ الوكيل وسجل التدقيق.",
        "drill_demo_title": "عرض الهجوم الأحمر المباشر",
        "vault_empty": "✅ الخزنة آمنة. لا توجد شذوذات.",
        "gate_clear": "✅ تم حل جميع الإجراءات.",
        "intel_empty": "لا توجد نطاقات خارجية في السجلات الأخيرة.",
        "comms_empty": "لا توجد رسائل صادرة بعد.",
        "trainer_caption": "يشغّل بيدار حلقات تدريب عدائية مستمرة في الخلفية.",
        "canary_target_label": "هدف الأصل المزيف", "canary_status": "حالة الإشارة: جاهزة",
        "canary_intrusions": "اختراقات الإشارة المباشرة", "canary_trap_lbl": "فخ",
        "canary_empty": "🛡️ الحدود سليمة. لا توجد إشارات.",
        "btn_download": "تحميل التقرير (HTML)",
        "report_ready": "التقرير جاهز — حُفظ في:",
        "report_hint": "اضغط زر التحميل أو استخدم حفظ كـ PDF في المعاينة أدناه.",
        "lbl_from": "من:", "lbl_action": "إجراء #", "lbl_user": "مستخدم", "lbl_admin": "مدير",
        "lbl_to": "إلى:", "lbl_status": "الحالة:",
        "evo_start": "البداية", "evo_current": "الدقة الحالية", "evo_cycles": "دورات التدريب",
        "evo_growth": "النمو الكلي", "evo_badge": "نمو النموذج ▲",
        "evo_day1": "اليوم 1", "evo_now": "الآن", "evo_best": "أفضل مكسب", "evo_trend": "الاتجاه",
        "lang_title": "◆ اختر اللغة ◆",
    },
    # ------------------------------------------------------------------ URDU
    "ur": {
        "nav_dashboard": "ڈیش بورڈ", "nav_quarantine_vault": "قرنٹائن والاٹ",
        "nav_approval_gate": "منظوری گیٹ", "nav_mfa_compliance": "ایم ایف اے کمپلائنس",
        "nav_canary_beacons": "کینری بیکنز", "nav_neural_auto-trainer": "نیورل ٹرینر",
        "nav_threat_intel_radar": "تھریٹ انٹیل ریڈار", "nav_comms_outbox": "کممس آؤٹ باکس",
        "nav_matrix_audit_trail": "آڈٹ ٹریل", "nav_attack_drill": "اٹیک ڈرل",
        "nav_ciso_report": "سیزو رپورٹ",
        "hero_sub": "کوانٹم خود مختار ڈیفنس میٹرکس",
        "hero_tag": "خود مختار دھمکی رکاوٹ &nbsp;·&nbsp; خود شفا نیورل ڈیفنس کور",
        "hero_pill": "مکمل تحفظ پروٹوکول : فعال",
        "hero_online": "سسٹم آن لائن", "hero_threats": "دھمکیں ختم کی گئیں",
        "hero_last24": "گزشتہ 24 گھنٹے",
        "card_matrix": "میٹرکس اسٹیٹس", "card_matrix_sub": "تمام سسٹمز چل رہے ہیں",
        "card_vault": "الگ والاٹ", "card_vault_sub": "فعال قرنطین",
        "card_gate": "ایکشن گیٹ", "card_gate_pending": "زیرِ التصدیق", "card_gate_none": "کوئی زیرِ التصدیق نہیں",
        "card_mfa": "ایم ایف اے خطرہ", "card_mfa_sub": "انتظامی خطرہ",
        "card_train": "نیورل ٹریننگ", "card_train_sub": "اصلی وزن اپڈیٹس",
        "panel_map": "تھریٹ انٹیل ج نقشہ", "panel_analytics": "ریئل ٹائم تجزیات",
        "panel_activity": "حالیہ سرگرمی", "panel_brain": "ایجنٹ برین · لائیو ریزننگ",
        "badge_live": "لائیو", "badge_thinking": "سوچ رہا ہے", "badge_armed": "تیار",
        "step_observed": "دیکھا گیا", "step_reasoning": "استدلال", "step_decision": "فیصلہ",
        "step_action": "کارروائی", "step_learned": "سیکھا",
        "page_vault": "الگ تھریٹ والاٹ", "page_gate": "ایکشن گیٹ",
        "page_mfa": "شناخت اور ایم ایف اے", "page_canary": "کینری بیکنز",
        "page_trainer": "مسلسل نیورل ٹرینر", "page_intel": "انٹیل ریڈار",
        "page_comms": "کممس آؤٹ باکس", "page_audit": "آڈٹ ٹریل",
        "page_drill": "ریڈ ٹیم اٹیک ڈرل", "page_report": "سیزو رپورٹ",
        "btn_launch": "ریڈ ٹیم اٹیک شروع کریں", "btn_ask": "بیدار سے پوچھیں", "btn_terminate": "لنک بند کریں",
        "btn_status": "حالت", "btn_threats": "دھمکیاں", "btn_report": "رپورٹ", "btn_help": "مدد",
        "chat_placeholder": "یہاں لکھیں… (مثلاً: block sender@domain.com)",
        "drill_banner": "حملہ ناکام بنایا گیا", "drill_class": "زمرہ",
        "drill_response": "رسپانس ٹائم", "drill_mode": "موڈ", "drill_autonomous": "مکمل خود مختار",
        "drill_evidence": "ثابت قدم شواہد:",
        "ds_inject": "حملہ کی پیلود بھیجی گئی", "ds_intercept": "پیری میٹر روک",
        "ds_analyze": "نیورل تجزیہ", "ds_verdict": "فیصلہ",
        "ds_actions": "کارروائی مکمل", "ds_learned": "سیکھا", "ds_time": "رسپانس ٹائم",
        "tagline": "پہچان &nbsp;·&nbsp; تجزیہ &nbsp;·&nbsp; دفاع &nbsp;·&nbsp; ترقی",
        "val_secure": "محفوظ", "view_all": "سب دیکھیں",
        "stat_threats": "دھمکیاں روکی گئیں", "stat_threats_sub": "گزشتہ 24 گھنٹے",
        "stat_response": "رسپانس ٹائم", "stat_response_sub": "اوسط لیٹنسی",
        "stat_detection": "ڈیٹیکشن ریٹ", "stat_detection_sub": "نیورل انجن",
        "legend_critical": "سنگین", "legend_high": "زیادہ", "legend_medium": "درمیانہ", "legend_low": "کم",
        "toast_i_t": "پیری میٹر مداخلت روک", "toast_i_b": "دشمن نوڈ 185.220.101.44 خود بعید · دھمکی سگنیچر IOC رجسٹر میں درج",
        "toast_n_t": "خود مختار احتواء", "toast_n_b": "Trojan.Generic.KD قرنٹائن میں — اثر کا دائرہ بند · کوئی جانبی حرکت نہیں",
        "toast_u_t": "نیورل وزن دوبارہ ترتیب", "toast_u_b": "آن لائن گریڈینٹ اپڈیٹ لاگو · لائیو درستگی",
        "vitals_title": "سسٹم وائٹلز", "vitals_core": "کوانٹم کور",
        "vitals_load": "نیورل لوڈ", "vitals_uplink": "تھریٹ اپ لنک",
        "ai_name": "اے آی ایجنٹ", "ai_online": "آن لائن", "ai_mode": "خود مختار موڈ فعال",
        "empty_activity": "واقعات کا انتظار...",
        "cls_bec": "دھوکہ", "cls_phishing": "پھشنگ", "cls_malware": "میلویئر",
        "cls_suspicious": "مشکوک", "cls_clean": "صاف", "cls_intrusion": "دستبرد",
        "lbl_confidence": "اعتماد", "lbl_decision_n": "فیصلہ #",
        "lbl_email": "ای میل", "lbl_beacon": "بیکن",
        "brain_foot_dec": "لیے گئے فیصلے", "brain_foot_avg": "اوسط اعتماد",
        "brain_foot_auto": "خود مختار موڈ: آن",
        "drill_intro": "ایک حقیقی حملہ شروع کریں — دھوکہ، پھشنگ، میلویئر یا اسناد چوری، عربی، انگریزی یا اردو میں — اور دیکھیں خود مختار ایجنٹ روکتا، سوچتا، فیصلہ کرتا اور چند سیکنڈز میں جواب دیتا ہے۔ ہر قدم کے اصلی شواہد قرنٹائن، ایجنٹ برین اور آڈٹ ٹریل میں درج ہوتے ہیں۔",
        "drill_demo_title": "لائیو ریڈ ٹیم ڈیمو",
        "vault_empty": "✅ والاٹ محفوظ ہے۔ کوئی غیر معمولی چیز نہیں۔",
        "gate_clear": "✅ تمام کارروائیاں حل ہو گئیں۔",
        "intel_empty": "حالیہ لاگز میں کوئی بیرونی ڈومین نہیں ملا۔",
        "comms_empty": "ابھی کوئی پیغام نہیں بھیجا گیا۔",
        "trainer_caption": "بیدار پس منظر میں مسلسل ایڈورسیریل ٹریننگ چلاتا ہے۔",
        "canary_target_label": "جعلی ایسٹ ٹارگیٹ", "canary_status": "بیکن اسٹیٹس: تیار",
        "canary_intrusions": "لائیو بیکن دستبرد", "canary_trap_lbl": "ٹریپ",
        "canary_empty": "🛡️ پیری میٹر محفوظ۔ کوئی اشارہ نہیں۔",
        "btn_download": "رپورٹ ڈاؤن لوڈ (HTML)",
        "report_ready": "رپورٹ تیار ہے — محفوظ مقام:",
        "report_hint": "اوپر ڈاؤن لوڈ بٹن دبائیں یا نیچے پرویو میں Save as PDF استعمال کریں۔",
        "lbl_from": "مرسل کنندہ:", "lbl_action": "کارروائی #", "lbl_user": "صارف", "lbl_admin": "ایڈمن",
        "lbl_to": "موصول کنندہ:", "lbl_status": "حالت:",
        "evo_start": "شروع", "evo_current": "موجودہ درستگی", "evo_cycles": "ٹریننگ راؤنڈز",
        "evo_growth": "کل ترقی", "evo_badge": "ماڈل گروتھ ▲",
        "evo_day1": "دن 1", "evo_now": "ابھی", "evo_best": "بہترین اضافہ", "evo_trend": "رخن",
        "lang_title": "◆ زبان منتخب کریں ◆",
    },
}


def t(key, lang="en"):
    """Localized UI string — falls back to English, then to the key itself."""
    table = _STR.get(lang, _STR["en"])
    return table.get(key, _STR["en"].get(key, key))


# ---------------------------------------------------------------------------
#  CHAIN PHRASES — localize the Agent Brain / Attack Drill decision chains
#  (quoted evidence «...» stays verbatim; labels & templates are translated)
# ---------------------------------------------------------------------------
_CHAIN_PHRASES = [
    ("urgency + money-movement language", "لغة الاستعجال وحركة الأموال", "جلدی اور رقم کی منتقلی کی زبان"),
    ("credential-harvest language", "لغة سرقة بيانات الاعتماد", "اسناد چوری کی زبان"),
    ("brand look-alike tokens", "رموز علامات تجارية مقلدة", "نقلی برانڈ نشانیاں"),
    ("payload delivery pattern", "نمط تسليم الحمولة", "پیلود ڈیلیوری پیٹرن"),
    ("authority impersonation", "انتحال السلطة", "اختیار کی نقل"),
    ("Arabic credential-harvest", "سرقة بيانات الاعتماد (عربي)", "اسناد چوری (عربی)"),
    ("Arabic money-movement", "حركة أموال (عربي)", "رقم کی منتقلی (عربی)"),
    ("Arabic urgency cue", "إشارة استعجال (عربي)", "جلدی کی نشانی (عربی)"),
    ("Urdu credential-harvest", "سرقة بيانات الاعتماد (أردو)", "اسناد چوری (اردو)"),
    ("Urdu money-movement", "حركة أموال (أردو)", "رقم کی منتقلی (اردو)"),
    ("Roman-Urdu social engineering", "هندسة اجتماعية (رومن أردو)", "سوشل انجینئرنگ (رومن اردو)"),
    ("regional brand impersonation (UAE/Gulf)", "انتحال علامات تجارية إقليمية", "علاقائی برانڈ نقل"),
    ("IP-literal URL", "رابطه بعنوان IP", "آئی پی ایڈریس لنک"),
    ("punycode IDN domain", "نطاق مزيف (IDN)", "جعلی ڈومین (IDN)"),
    ("URL shortener", "مختصر روابط", "چھوٹی لنکس"),
    ("display-name / address mismatch", "عدم تطابق الاسم والعنوان", "نام اور ایڈریس میں فرق"),
    ("no threat indicators — clean communication profile", "لا مؤشرات تهديد — اتصال نظيف", "کوئی دھمکی نشانی نہیں — عام مراسلہ"),
    ("QUARANTINE + BLOCK SENDER + CISO ALERT", "حجر + حظر المرسل + تنبيه المدير", "قرنٹائن + مرسل بلاک + انتظامی الرٹ"),
    ("QUARANTINE + FLAG FOR CISO REVIEW", "حجر + علامة للمراجعة", "قرنٹائن + زیرِ التصدیق"),
    ("DELIVER WITH WARNING + BEHAVIOR MONITORING", "تسليم مع تحذير + مراقبة السلوك", "تحذیر کے ساتھ ترسیل + نگرانی"),
    ("DELIVER + PASSIVE LOGGING", "تسليم + تسجيل سلبي", "ترسیل + ریکارڈ"),
    ("Message moved to Quarantine Vault · sender reputation downgraded · CISO bridge notified",
     "تم نقل الرسالة إلى الخزنة · خُفضت سمعة المرسل · تم إبلاغ المدير",
     "پیغام قرنٹائن میں منتقل · مرسل کی ساکھ کم · انتظامی الرٹ"),
    ("Delivered with inline warning banner · sender added to watchlist",
     "تم التسليم مع تحذير · المرسل في قائمة المراقبة", "تحذیر کے ساتھ ترسیل · مرسل نگرانی فہرست میں"),
    ("Delivered normally · session telemetry retained",
     "تم التسليم بشكل عادي · بيانات الجلسة محفوظة", "عام ترسیل · سیشن ریکارڈ محفوظ"),
    ("Source IP isolated at perimeter · session forensics captured · CISO bridge notified",
     "تم عزل عنوان IP · حُفظت الأدلة · تم إبلاغ المدير", "آئی پی عزل · فورینسک محفوظ · انتظامی الرٹ"),
    ("Indicator profile", "ملف المؤشرات", "انڈیکٹر پروفائل"),
    ("reinforced in neural weights · model accuracy", "مُعزّز في الأوزان العصبية · دقة النموذج", "نیورل وزن میں مضبوط · ماڈل درستگی"),
    ("Attacker TTP mapped to lateral-movement playbook · deception coverage +1 node",
     "خُطط المهاجم موثقة · تغطية التضليل +1", "مهاجم کے طریقے میپ شدہ · دھوکہ کوریج +1"),
    ("Mail gateway captured the payload — autonomous agent attention locked",
     "التقط بوابة البريد الحمولة — تمت متابعة الوكيل", "میل گیٹ وے نے پیلود پکڑی — ایجنٹ فعال"),
    ("Message isolated in Quarantine Vault", "تم عزل الرسالة في الخزنة", "پیغام قرنٹائن میں الگ"),
    ("sender block staged (approval #", "حظر المرسل مجدول (موافقة #", "مرسل بلاک تیار (منظوری #"),
    ("CISO bridge alerted", "تم تنبيه المدير", "انتظامی الرٹ بھیجا گیا"),
    ("IOC written to Matrix Audit Trail", "تم تسجيل المؤشر في سجل التدقيق", "IOC آڈٹ ٹریل میں درج"),
    ("scenario delivered to", "تم تسليم سيناريو إلى", "سیناریو بھیجا گیا"),
    ("behavioral engine scanning headers, links and language patterns…",
     "المحرك السلوكي يفحص الترويسات والروابط وأنماط اللغة…", "بیویورل انجن ہیڈرز اور لنکس اسکن کر رہا ہے…"),
    ("Threat neutralized in", "تم إحباط التهديد في", "دھمکی ختم کی گئی"),
    ("seconds — fully autonomous, zero human clicks", "ثوانٍ — مستقل بالكامل، دون تدخل بشري", "سیکنڈز — مکمل خود مختار"),
    ("protected-inbox", "صندوق محمي", "محفوظ ان باکس"),
    ("unknown", "مجهول", "نامعلوم"),
    ("Confidence", "الثقة", "اعتماد"),
    ("Decoy", "فخ", "جھانسا"),
    ("tripped from", "تم تفعيله من", "فعال ہوا"),
    ("Attack drill auto-response:", "استجابة تلقائية للتمرين:", "ڈرل خود کار جواب:"),
    ("Attack drill launched:", "بدأ تمرين الهجوم:", "اٹیک ڈرل شروع:"),
    ("payload injected (email #", "تم حقن الحمولة (رسالة #", "پیلود بھیجی گئی (ای میل #"),
    ("quarantined + block staged (approval #", "في الحجر + حظر مجدول (موافقة #", "قرنٹائن + بلاک تیار (منظوری #"),
    ("ASK BEDAR executed conversational command: BLOCK ", "نفّذ بيدار أمرًا: حظر ", "بیدار نے کمانڈ چلائی: بلاک "),
    ("— approval #", " — موافقة #", " — منظوری #"),
    ("Generated 1,420 synthetic phishing mutations; neural defense weights updated successfully",
     "تم توليد 1,420 طفرة تصيد اصطناعية؛ حُدّثت أوزان الدفاع العصبي بنجاح",
     "1,420 مصنوعی پھشنگ میوٹیشن بنائیں؛ نیورل ڈیفنس وزن کامیابی سے اپڈیٹ"),
    ("Injected polyglot XSS payload into authentication header; neutralized by Bedar sanitizer",
     "حقن حمولة XSS متعددة في ترويسة المصادقة؛ تم تعطيلها بواسطة منقّي بيدار",
     "ایوتھنٹیکیشن ہیڈر میں XSS پیلود ڈالی؛ بیدار سنٹائزر نے ختم کی"),
    ("Simulated novel prompt injection vector against LLM gateway; blocked by heuristic weight checks",
     "محاكاة متجه حقن تعليمات جديد ضد بوابة LLM؛ تم حظره بفحوصات الأوزان",
     "ایل ایل ایم گیٹ وے کے خلاف نیا پرامپٹ انجیکشن ٹرائل؛ ہیورسٹک وزن چیکس نے روکا"),
    ("Adversarial self-play epoch", "حقبة لعب ذاتي عدائي", "ایڈورسیریل سیلف پلے ایپوک"),
    ("CRITICAL: Privileged admin account without MFA — full domain takeover exposure. Enforce hardware-key MFA immediately.",
     "حرج: حساب إداري بدون مصادقة — خطرة اختراق كامل. فرض مصادقة المفاتيح فورًا.",
     "سنگین: ایڈمن اکاؤنٹ بغیر ایم ایف اے — مکمل خطرہ۔ فوراً ہارڈ ویر کی ایم ایف اے لازمی کریں۔"),
    ("HIGH: Standard account without MFA — credential-stuffing susceptible. Schedule mandatory MFA enrollment.",
     "عالٍ: حساب عادي بدون مصادقة — عرضة لسرقة البيانات. جدولة التسجيل الإلزامي.",
     "زیادہ: عام اکاؤنٹ بغیر ایم ایف اے — ڈیٹا چوری کا خطرہ۔ لازمی اندراج کا انتظام کریں۔"),
    ("COMPLIANT: MFA enforced. Continuous behavior monitoring active.",
     "متوافق: المصادقة مفعلة. مراقبة السلوك المستمرة نشطة.",
     "مطابق: ایم ایف اے فعال۔ مسلسل رویہ نگرانی چل رہی ہے۔"),
    ("ADVERSARIAL_FUZZ", "اختبار عدائي", "ایڈورسیریل فاز"),
    ("HEURISTIC_MUTATION", "طفرات استدلالية", "ہیورسٹک میوٹیشن"),
    ("ZERO_DAY_PROBE", "اختبار يوم صفر", "زیرو ڈے پروب"),
    ("NEURAL_TRAINING", "تدريب عصبي", "نیورل ٹریننگ"),
    ("MAIL_SHIELD_SYNC", "مزامنة درع البريد", "میل شیلڈ سنک"),
    ("THREAT_BLOCKED", "تم إيقاف التهديد", "دھمکی روکی گئی"),
    ("MALWARE_NEUTRALIZED", "تم إحباط البرمجيات الخبيثة", "میلویئر ختم ہوا"),
    ("POLICY_UPDATED", "تم تحديث السياسة", "پالیسی اپڈیٹ ہوئی"),
    ("AGENT_RESPONSE", "استجابة الوكيل", "ایجنٹ ردعمل"),
    ("AGENT_ACTION", "إجراء الوكيل", "ایجنٹ کارروائی"),
    ("RED_TEAM_DRILL", "تمرين الفريق الأحمر", "ریڈ ٹیم ڈرل"),
    ("BEACON_TRIP", "تفعيل إشارة", "بیکن ٹرپ"),
    ("BLOCK_SENDER", "حظر المرسل", "مرسل بلاک"),
    ("FORCE_MFA_RESET", "إعادة تعيين المصادقة", "ایم ایف اے ری سیٹ"),
    ("RELEASE_EMAIL", "تحرير الرسالة", "ای میل ریلیز"),
    ("RESTORE", "استعادة", "بحالی"),
    ("APPROVAL", "موافقة", "منظوری"),
    ("QUARANTINE", "حجر", "قرنٹائن"),
    ("SIMULATION", "محاكاة", "سمولیشن"),
    ("FUZZ", "اختبار عدائي", "فاز"),
    ("MUTATION", "طفرة", "میوٹیشن"),
    ("PROBE", "اختبار", "پروب"),
    ("TRAINING", "تدريب", "ٹریننگ"),
]
_CHAIN_PHRASES.sort(key=lambda p: -len(p[0]))


def tchain(text, lang="en"):
    """Localize an Agent-Brain/Drill chain string (evidence «...» preserved)."""
    if not text or lang == "en":
        return text
    out = str(text)
    for en, ar, ur in _CHAIN_PHRASES:
        if en in out:
            out = out.replace(en, ar if lang == "ar" else ur)
    return out


# ---------------------------------------------------------------------------
#  AUTO-TRANSLATE ENGINE — any NEW sentence translates itself, automatically.
#
#  pipeline:   manual dictionary  ->  persistent DB cache  ->  machine translation
#  backends:   deep-translator (Google)  ->  MyMemory API  ->  original text
#
#  Every unique sentence is machine-translated exactly ONCE and cached in the
#  database forever — so nothing ever needs to be translated by hand again.
#  Set BEDAR_OFFLINE=1 to disable network translation (demo-safe mode).
# ---------------------------------------------------------------------------
import re as _re
import json as _json
import hashlib as _hashlib
import urllib.request as _ureq
import urllib.parse as _uparse
from functools import lru_cache

_MT_DISABLED = {"off": False}          # session latch: stop retrying dead backends


def _cache_get(key):
    try:
        from database import get_connection
        conn = get_connection()
        row = conn.execute("SELECT translated FROM i18n_cache WHERE k = ?", (key,)).fetchone()
        conn.close()
        return row["translated"] if row else None
    except Exception:
        return None


def _cache_put(key, lang, translated):
    try:
        from database import get_connection
        conn = get_connection()
        conn.execute("CREATE TABLE IF NOT EXISTS i18n_cache (k TEXT PRIMARY KEY, lang TEXT, translated TEXT)")
        conn.execute("INSERT OR REPLACE INTO i18n_cache (k, lang, translated) VALUES (?,?,?)",
                     (key, lang, translated))
        conn.commit()
        conn.close()
    except Exception:
        pass


def _chunk(text, size=460):
    if len(text) <= size:
        return [text]
    parts, buf = [], ""
    for piece in _re.split(r"(?<=[.!?。！؟\n])\s+", text):
        if buf and len(buf) + len(piece) > size:
            parts.append(buf)
            buf = piece
        else:
            buf = (buf + " " + piece).strip()
    if buf:
        parts.append(buf)
    return [p for p in parts if p] or [text[:size]]


def _machine(text, lang):
    """Best-effort machine translation — returns None when unavailable."""
    if _MT_DISABLED["off"] or os.environ.get("BEDAR_OFFLINE") == "1":
        return None
    for piece in _chunk(text):
        out = None
        try:                                   # backend 1: deep-translator (Google)
            from deep_translator import GoogleTranslator
            out = GoogleTranslator(source="en", target=lang).translate(piece)
        except Exception:
            pass
        if not out or out == piece:
            try:                               # backend 2: MyMemory (no dependency)
                url = ("https://api.mymemory.translated.net/get?q=" +
                       _uparse.quote(piece[:460]) + "&langpair=en|" + lang)
                with _ureq.urlopen(url, timeout=4) as r:
                    out = _json.loads(r.read().decode())["responseData"]["translatedText"]
            except Exception:
                out = None
        if not out:
            _MT_DISABLED["off"] = True         # no working backend — stop trying this session
            return None
        yield out


@lru_cache(maxsize=8192)
def _tr_cached(s, lang):
    """Full pipeline with an in-memory cache layer (instant on repeat renders)."""
    s = tchain(s, lang)                        # instant, offline, hand-tuned phrases
    if not _re.search(r"[A-Za-z]{2,}", s):
        return s                               # already fully translated
    key = _hashlib.md5((lang + "|" + s).encode()).hexdigest()
    cached = _cache_get(key)
    if cached is not None:
        return cached
    pieces = list(_machine(s, lang))
    if len(pieces) == len(_chunk(s)) and pieces:
        out = " ".join(pieces)
        _cache_put(key, lang, out)
        return out
    return s                                   # graceful fallback — never breaks


def tr(text, lang="en"):
    """Translate ANY string automatically — manual phrases first, then machine."""
    if lang == "en" or text is None:
        return text
    s = str(text)
    if not s.strip():
        return s
    return _tr_cached(s, lang)


def prefetch(langs=("ar", "ur")):
    """Background warm-up: translate every stored string once, silently.

    Runs in a daemon thread so the UI never blocks — by the time the CISO
    clicks through the pages, the cache is already filled and everything
    renders instantly.
    """
    import threading

    def _worker():
        try:
            from database import get_connection
            conn = get_connection()
            texts = []
            for sql in (
                "SELECT subject, body FROM emails",
                "SELECT details FROM audit_logs",
                "SELECT observed, reasoning, decision, action, learned FROM agent_reasoning",
                "SELECT description, action_type FROM approvals",
                "SELECT details, decoy_type FROM honeypot_alerts",
                "SELECT message, status FROM whatsapp_outbox",
                "SELECT risk_description FROM accounts",
            ):
                try:
                    for row in conn.execute(sql).fetchall():
                        for v in dict(row).values():
                            if isinstance(v, str) and len(v.strip()) > 3:
                                texts.append(v)
                except Exception:
                    continue
            conn.close()
            seen = set()
            for lg in langs:
                for txt in texts:
                    if (lg, txt) in seen:
                        continue
                    seen.add((lg, txt))
                    tr(txt, lg)
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()
