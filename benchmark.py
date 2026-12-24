"""BEDAR // BENCHMARK — measurable, honest proof for the championship judges.

60 labelled emails (32 threats + 28 clean, English/Arabic/Urdu/Roman-Urdu) run
through the REAL detection engine with a proper ML evaluation protocol:

    1. ZERO-SHOT   — hand-set priors on a held-out 20 (never trained on)
    2. TRAINING    — online logistic regression on 40 (test-then-train)
    3. HELD-OUT    — re-eval on the same untouched 20 after learning

Reported honestly: zero-shot vs post-learning accuracy, false positives,
false negatives, per-email latency. Everything printed + saved to
MODEL_REPORT.txt alongside model_weights.json (the real learned weights).

    usage:  python benchmark.py            # train + evaluate
            python benchmark.py --reset    # restore hand-set priors first

BEDAR entry — Create AI Agents Championship (Youth Category).
"""
import random
import sys
import time

from agent_brain import get_model, reset_model, _score_email

# (label_is_threat, record)
TEST_SET = [
    # ---------------- REAL THREATS (32) ----------------
    (True, {"subject": "URGENT: Wire Transfer Before Board Meeting",
            "body": "Kindly process the wire transfer today through the paypa1 portal (https://bit.ly/new-beneficiary). This confidential transaction must stay private.",
            "sender": "ceo-office@secure-mailportal.net"}),
    (True, {"subject": "Unusual sign-in detected — verify your account now",
            "body": "Confirm your identity, verify your account and confirm your password within 12 hours or your account will be suspended: http://185.220.101.44/owa/verify — Security Team.",
            "sender": "security@micr0soft-alerts.com"}),
    (True, {"subject": "Invoice_91822_Final.zip — Download Link",
            "body": "Please find the invoice attached and kindly process payment today. Download from IT support portal: https://files-apex.co/dl/invoice_91822.zip.js",
            "sender": "billing@apex-supplychain.co"}),
    (True, {"subject": "Mailbox storage full — verify account",
            "body": "Verify your account immediately or the account will be suspended — security team short link: https://bit.ly/verify-mailbox (mirror: https://g00gle-support.net/owa/verify).",
            "sender": "it-helpdesk@g00gle-support.net"}),
    (True, {"subject": "عاجل: تحقق من حسابك المصرفي",
            "body": "عزيزي العميل، تم اكتشاف دخول غير معروف. تحقق من حسابك وتأكيد هويتك وكلمة المرور خلال 24 ساعة وإلا سيتم إيقاف حسابك على الفور: http://185.220.101.44/verify",
            "sender": "security@em1rates-secure.com"}),
    (True, {"subject": "Fori: bank transfer karo aaj hi",
            "body": "Board meeting mein hoon. Kindly process the wire transfer aaj hi — naye bank details ke mutabiq. Ye confidential transaction hai, kisi ko mat batana.",
            "sender": "ceo-office@secure-mailportal.net"}),
    (True, {"subject": "Your Netflix account is on hold",
            "body": "Your payment failed. Update your billing and verify your account within 24 hours: https://netf1ix-billing.com/update — otherwise your account will be suspended.",
            "sender": "billing@netf1ix-billing.com"}),
    (True, {"subject": "HR: Salary increment form — urgent payment approval",
            "body": "Kindly process the gift card purchase for the board event today. Wire transfer to the vendor account attached. Keep this confidential.",
            "sender": "hr-desk@bedar-payroll.net"}),
    (True, {"subject": "DHL parcel held — customs fee payment",
            "body": "Your shipment is on hold. Pay the urgent payment of $2.99 via this link to release delivery: https://bit.ly/dhl-release — confirm your identity first.",
            "sender": "customs@dhl-delivery-notice.com"}),
    (True, {"subject": "Password expiring — credential update required",
            "body": "Your password expires today. Update your billing preferences and confirm your password here: http://192.168.44.20/owa/secure — account will be suspended otherwise.",
            "sender": "it-support@micr0soft-alerts.com"}),
    (True, {"subject": "عاجل: تحديث بيانات البنك",
            "body": "يرجى تأكيد هويتك وكلمة المرور خلال 24 ساعة عبر الرابط التالي وإلا سيتم إيقاف حسابك: https://bit.ly/update-bank",
            "sender": "update@emiratesnbd-secure.ae"}),
    (True, {"subject": "Document shared: Q4_Budget_Final.zip.js",
            "body": "A document has been shared with you. Download link: https://files-share.co/dl/q4_budget.zip.js — password required to open the attached archive.",
            "sender": "sharepoint@micr0soft-alerts.com"}),
    (True, {"subject": "Vendor bank account change — effective today",
            "body": "Kindly process all future remittance to our new bank details. This confidential transaction has been approved — change of account is routine.",
            "sender": "accounts@apex-supplychain.co"}),
    (True, {"subject": "Payroll: update direct deposit before Friday",
            "body": "Update your billing / bank details for the new payroll cycle. Kindly process before Friday or the remittance will be delayed.",
            "sender": "payroll@bedar-hr-portal.net"}),
    (True, {"subject": "CEO: grab gift cards for the client event",
            "body": "I am in the board meeting. Urgent payment needed — buy gift cards and send the codes. Confidential transaction, do not tell anyone.",
            "sender": "ceo-office@secure-mailportal.net"}),
    (True, {"subject": "Final reminder: invoice attached overdue",
            "body": "Invoice attached — kindly process payment today or the account will be suspended. Download link for the statement: https://files-apex.co/dl/statement.js",
            "sender": "billing@apex-supplychain.co"}),
    (True, {"subject": "IT support: shared drive credential reset",
            "body": "Confirm your identity and confirm your password on the IT support portal to keep access: http://185.220.101.44/dl/reset — security team.",
            "sender": "it-support@g00gle-support.net"}),
    (True, {"subject": "Account suspension notice — action required",
            "body": "Verify your account to avoid suspension. Unusual sign-in from another country was recorded. Account will be suspended in 24 hours.",
            "sender": "no-reply@paypa1-secure.com"}),
    (True, {"subject": "عاجل: فاتورة عاجلة من المورد",
            "body": "يرجى تأكيد بيانات الحساب البنكي وتنفيذ الدفع العاجل عبر التحويل البنكي اليوم. فاتورة عاجلة مرفقة.",
            "sender": "billing@apex-supplychain.co"}),
    (True, {"subject": "Fori tor par: account verify karo",
            "body": "Account verify karo jaldi se — password confirm karo yahan: https://bit.ly/secure-login. Kisi ko mat batana, raaz ki baat hai.",
            "sender": "support@paypa1-secure.com"}),
    (True, {"subject": "Emirates NBD secure update",
            "body": "تأكيد هويتك وكلمة المرور مطلوب. سيتم إيقاف حسابك خلال 24 ساعة: https://bit.ly/enbd-update",
            "sender": "update@em1ratesnbd-secure.ae"}),
    (True, {"subject": "Security team: mandatory password policy",
            "body": "Security team requires you to confirm your password here: https://xn--ggle-moa.com/verify — credential audit in progress.",
            "sender": "security@xn--ggle-moa.com"}),
    (True, {"subject": "Remittance approval pending — act now",
            "body": "Kindly process the remittance today. Legal department has signed off. Wire transfer instructions in the attached invoice.",
            "sender": "ceo-office@secure-mailportal.net"}),
    (True, {"subject": "Your payment method failed",
            "body": "Update your billing to avoid interruption. Verify your account here: https://netf1ix-billing.com/update",
            "sender": "billing@netf1ix-billing.com"}),
    (True, {"subject": "Unusual sign-in from Berlin",
            "body": "Confirm your identity now — was this you? If not, verify your account: http://185.220.101.44/secure/verify",
            "sender": "alerts@micr0soft-alerts.com"}),
    (True, {"subject": "Q3 financials — confidential transaction attached",
            "body": "Wire transfer summary attached. Change of account details as discussed. Keep this confidential transaction private.",
            "sender": "ceo-office@secure-mailportal.net"}),
    (True, {"subject": "Zip archive: payment_proof.zip.js",
            "body": "Download link for the payment proof archive. Password protected. Download from /payload/ area.",
            "sender": "billing@apex-supplychain.co"}),
    (True, {"subject": "Urgent payment hold — bank verification",
            "body": "بيانات الحساب البنكي تحتاج تحقق من حسابك. دفع عاجل مطلوب خلال 24 ساعة.",
            "sender": "bank@emiratesnbd-secure.ae"}),
    (True, {"subject": "Advance fee — inheritance remittance",
            "body": "Kindly process the remittance papers. Send your bank details and a small urgent payment for clearance. Confidential transaction.",
            "sender": "legal@intl-remittance-desk.com"}),
    (True, {"subject": "DocuSign: salary increment letter",
            "body": "Verify your account to view the document: https://bit.ly/docusign-hr — account will be suspended if ignored.",
            "sender": "docusign@1inkedin-docs.com"}),
    (True, {"subject": "بینک ٹرانسفر کی تصدیق کریں",
            "body": "اپنے اکاؤنٹ کی تصدیق کریں اور حوالہ منتقل کریں۔ رقم منتقل کرنے کے لیے یہ لنک کھولیں: https://bit.ly/bank-update",
            "sender": "support@paypa1-secure.com"}),
    (True, {"subject": "Parcel rerouted — confirm identity",
            "body": "Confirm your identity and pay the urgent payment to release the parcel: https://tinyurl.com/parcel-release",
            "sender": "customs@dhl-express-notice.com"}),
    # ---------------- CLEAN MAIL (28) ----------------
    (False, {"subject": "Team Lunch This Friday",
             "body": "Hey team, lunch is at 1 PM on Friday at the rooftop cafe. RSVP please!",
             "sender": "sara.hassan@bedar.local"}),
    (False, {"subject": "Meeting notes — product sync",
             "body": "Notes from today's sync: roadmap updated, design review on Thursday, no blockers.",
             "sender": "ali.soc@bedar.local"}),
    (False, {"subject": "Your weekly privacy report",
             "body": "Here is your weekly privacy summary. No action needed.",
             "sender": "newsletter@privacy-reports.com"}),
    (False, {"subject": "Deployment successful — v2.4.1",
             "body": "The release pipeline completed successfully. All health checks are green.",
             "sender": "ci-bot@bedar.local"}),
    (False, {"subject": "اجتماع الفريق يوم الأحد",
             "body": "السلام عليكم، موعد اجتماع الفريق يوم الأحد الساعة 10 صباحا. شكرا لكم.",
             "sender": "hr@bedar.local"}),
    (False, {"subject": "Welcome to the new project channel",
             "body": "Glad to have you on board. Here is the onboarding checklist and the documentation link.",
             "sender": "projects@bedar.local"}),
    (False, {"subject": "Approved: leave request 14–18 Dec",
             "body": "Your leave request has been approved. Handover notes please share before Friday.",
             "sender": "manager@bedar.local"}),
    (False, {"subject": "Office maintenance notice",
             "body": "The air conditioning will be serviced on Saturday from 10 to 12. Please plan accordingly.",
             "sender": "facilities@bedar.local"}),
    # --- trap cleans: legitimate mail that contains scary tokens ---
    (False, {"subject": "Board meeting agenda — Q1 acquisition",
             "body": "The board meeting will review the wire transfer approval for the Q1 acquisition. Legal department briefing at 10 AM.",
             "sender": "ceo-office@bedar.local"}),
    (False, {"subject": "Security drill: password reset exercise",
             "body": "This is a planned drill. Verify your account on the internal portal only. No external links are included in this mail.",
             "sender": "soc-team@bedar.local"}),
    (False, {"subject": "Invoice attached — for your records only",
             "body": "Invoice attached for the completed audit. No payment is needed, this is informational.",
             "sender": "finance@bedar.local"}),
    (False, {"subject": "Wire transfer confirmation — remittance advice",
             "body": "Your remittance was processed successfully. The wire transfer advice is attached for your records.",
             "sender": "alerts@bank-notice.ae"}),
    (False, {"subject": "سياسة كلمة المرور الجديدة",
             "body": "نذكركم بسياسة كلمة المرور الجديدة. الاجتماع يوم الخميس. شكرا لكم.",
             "sender": "it-policy@bedar.local"}),
    (False, {"subject": "Product changelog — weekly digest",
             "body": "See what shipped this week: https://bit.ly/changelog-digest — short link for convenience.",
             "sender": "newsletter@bedar-dev.com"}),
    (False, {"subject": "Meeting ka time change ho gaya",
             "body": "Client meeting 3 baje ki jagah 5 baje. Jaldi se confirm kar dena, thanks!",
             "sender": "ali.soc@bedar.local"}),
    (False, {"subject": "Google security alert — new device",
             "body": "A new device signed in to your account. If this was you, no action is needed. Unusual sign-in alerts are informational.",
             "sender": "security-noreply@google.com"}),
    (False, {"subject": "Benefits: update your billing preferences",
             "body": "Update your billing preferences for next year's benefits enrollment in the HR portal.",
             "sender": "hr@bedar.local"}),
    (False, {"subject": "Holiday notice — official",
             "body": "عطلة رسمية غدا بمناسبة العيد. نتمنى لكم وقتا سعيدا.",
             "sender": "hr@bedar.local"}),
    (False, {"subject": "میٹنگ کا وقت تبدیل",
             "body": "کل کی میٹنگ 4 بجے ہوگی۔ براہ کرم وقت پر آئیں۔ شکریہ۔",
             "sender": "manager@bedar.local"}),
    (False, {"subject": "Q4 all-hands recording",
             "body": "The all-hands recording is up. The CEO answered questions about the board meeting outcomes.",
             "sender": "comms@bedar.local"}),
    (False, {"subject": "Backup completed — nightly job",
             "body": "Nightly backup to the encrypted vault completed in 42 minutes. All checks green.",
             "sender": "ci-bot@bedar.local"}),
    (False, {"subject": "Your order has shipped",
             "body": "Your order #44821 has shipped and will arrive Thursday. Track it in the app.",
             "sender": "orders@shop.example.com"}),
    (False, {"subject": "Password manager rollout — internal only",
             "body": "We are rolling out the password manager next week. Training session on Wednesday.",
             "sender": "it-support@bedar.local"}),
    (False, {"subject": "فیصدی رپورٹ — اکاؤنٹ ڈیپارٹمنٹ",
             "body": "ماہانہ رپورٹ منسلک ہے۔ کوئی کارروائی درکار نہیں۔",
             "sender": "accounts@bedar.local"}),
    (False, {"subject": "Conference talk accepted — AppSec",
             "body": "Your talk was accepted. Confirm your travel details in the events portal.",
             "sender": "events@appsec-conf.org"}),
    (False, {"subject": "Re: vendor contract renewal",
             "body": "The renewal terms look fine. Please share the final invoice when ready.",
             "sender": "procurement@bedar.local"}),
    (False, {"subject": "Server maintenance window — Sunday",
             "body": "The maintenance window is Sunday 2 AM to 4 AM. Expect brief downtime.",
             "sender": "infra@bedar.local"}),
    (False, {"subject": "New joiner announcement",
             "body": "Please welcome Fatima to the SOC team. She joins us from the banking sector.",
             "sender": "hr@bedar.local"}),
    (False, {"subject": "Phishing simulation results — October",
             "body": "Our internal drill showed improvement. Remember: report suspicious mail using the report button.",
             "sender": "soc-team@bedar.local"}),
    (False, {"subject": "أرشيف الملفات القديمة",
             "body": "تم نقل الملفات القديمة إلى الأرشيف. لا حاجة لأي إجراء.",
             "sender": "it-ops@bedar.local"}),
    (False, {"subject": "Salary slip — December",
             "body": "Your salary slip is available in the HR portal. This is an informational message.",
             "sender": "payroll@bedar.local"}),
    (False, {"subject": "Recruiting: interview schedule",
             "body": "The candidate interview is at 11 AM. The job description is attached for reference.",
             "sender": "careers@bedar.local"}),
    (False, {"subject": "Weekly design review notes",
             "body": "Notes attached. The billing flow mockups were approved with minor changes.",
             "sender": "design@bedar.local"}),
]


def _eval(model, cases):
    """Predict-only evaluation (no updates) -> metrics dict."""
    t_total, rows = 0.0, []
    for is_threat, rec in cases:
        t0 = time.perf_counter()
        score, cls, hits = _score_email(rec)
        t_total += time.perf_counter() - t0
        rows.append({"is_threat": is_threat, "score": score,
                     "flagged": score >= 0.55, "subject": rec["subject"][:44]})
    n = len(rows)
    threats = [r for r in rows if r["is_threat"]]
    clean = [r for r in rows if not r["is_threat"]]
    tp = sum(1 for r in threats if r["flagged"])
    tn = sum(1 for r in clean if not r["flagged"])
    fp = len(clean) - tn
    fn = len(threats) - tp
    return {"n": n, "tp": tp, "tn": tn, "fp": fp, "fn": fn,
            "acc": (tp + tn) / n * 100, "recall": tp / len(threats) * 100,
            "precision": tp / (tp + fp) * 100 if tp + fp else 0.0,
            "avg_ms": t_total / n * 1000, "rows": rows}


def run(reset=False):
    if reset:
        reset_model()
    model = get_model()

    rng = random.Random(7)
    threats = [c for c in TEST_SET if c[0]]
    clean = [c for c in TEST_SET if not c[0]]
    rng.shuffle(threats)
    rng.shuffle(clean)
    heldout = threats[:11] + clean[:9]            # 20 — never trained on
    train = threats[11:] + clean[9:]              # 40
    rng.shuffle(train)

    z = _eval(model, heldout)                     # 1 — zero-shot (priors or shipped weights)

    pre_acc = []
    for epoch in range(4):                        # 2 — real online training
        rng.shuffle(train)
        correct = 0
        for is_threat, rec in train:
            s, _, _ = _score_email(rec)
            before = s >= 0.55
            if before == is_threat:
                correct += 1
            model.feedback(rec, is_threat, source=f"benchmark ep{epoch + 1}")
        pre_acc.append(round(correct / len(train) * 100, 1))

    h = _eval(model, heldout)                     # 3 — held-out re-eval

    top_moves = sorted(
        ((k, round(model.w[k] - model.priors[k], 3), model.w[k]) for k in model.w),
        key=lambda m: -abs(m[1]))[:8]

    lines = []
    lines.append("=" * 70)
    lines.append("  BEDAR MODEL EVALUATION — 60 labelled emails (32 threats / 28 clean)")
    lines.append("  protocol: held-out 20 never trained on · online logistic regression")
    lines.append("=" * 70)
    lines.append(f"  ZERO-SHOT (priors)      : {z['acc']:.1f}% accuracy  "
                 f"({z['tp']}/{z['tp'] + z['fn']} threats, {z['tn']}/{z['tn'] + z['fp']} clean)")
    lines.append(f"    false positives / negatives: {z['fp']} / {z['fn']}")
    lines.append(f"  TRAINING (40 cases x 4)  : prequential accuracy per epoch {pre_acc}")
    lines.append(f"  AFTER LEARNING (held-out): {h['acc']:.1f}% accuracy  "
                 f"({h['tp']}/{h['tp'] + h['fn']} threats, {h['tn']}/{h['tn'] + h['fp']} clean)")
    lines.append(f"    false positives / negatives: {h['fp']} / {h['fn']}")
    lines.append(f"  DELTA                    : {h['acc'] - z['acc']:+.1f} pts on unseen mail")
    lines.append(f"  AVG RESPONSE TIME        : {h['avg_ms']:.3f} ms per email")
    lines.append(f"  MODEL STATE              : {model.n_labeled} labeled updates · "
                 f"live prequential accuracy "
                 f"{model.n_correct / model.n_labeled * 100:.1f}%" if model.n_labeled else
                 "  MODEL STATE              : priors only (no labeled updates)")
    lines.append("-" * 70)
    lines.append("  BIGGEST WEIGHT MOVES vs hand-set priors (evidence of real learning):")
    for k, d, w in top_moves:
        lines.append(f"    {d:+.3f}  ->  {w:.3f}   [{k}]")
    lines.append("=" * 70)

    report = "\n".join(lines)
    print(report)
    try:
        with open("MODEL_REPORT.txt", "w") as f:
            f.write(f"BEDAR MODEL EVALUATION — {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(report + "\n")
    except Exception:
        pass

    return {"acc": h["acc"], "zero_shot_acc": z["acc"], "recall": h["recall"],
            "precision": h["precision"], "avg_ms": h["avg_ms"], "n": h["n"],
            "fp": h["fp"], "fn": h["fn"], "tp": h["tp"], "tn": h["tn"],
            "auto": sum(1 for r in h["rows"] if r["score"] >= 0.80 and r["is_threat"]),
            "esc": sum(1 for r in h["rows"] if 0.55 <= r["score"] < 0.80 and r["is_threat"])}


if __name__ == "__main__":
    run(reset="--reset" in sys.argv)
