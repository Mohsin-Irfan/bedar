import os
import time
import imaplib
import email
from email.header import decode_header
from database import init_db
from detector import PhishingDetector
from ai_reviewer import AIRatingReviewer
from quarantine import QuarantineManager
from whatsapp_bridge import MetaWhatsAppCISO
from account_audit import AccountSecurityAuditor
from attachment_scanner import AttachmentThreatScanner
from self_trainer import RedTeamSelfTrainer

def run_manual_scan():
    agent = AutonomousGmailAgent(check_interval=0)
    agent.fetch_and_scan_unread()
    try:
        RedTeamSelfTrainer().run_single_background_simulation()
    except Exception as e:
        print(f"[!] Auto-training background error: {e}")
    AccountSecurityAuditor.audit_accounts()
    return "Manual scan + Threat Intel lookup + Auto-Training cycle completed!"

class AutonomousGmailAgent:
    def __init__(self, check_interval=15):
        init_db()
        self.gmail_user = os.environ.get("BEDAR_GMAIL_USER")
        self.gmail_app_password = os.environ.get("BEDAR_GMAIL_APP_PASSWORD")
        self.check_interval = check_interval

        self.detector = PhishingDetector()
        self.reviewer = AIRatingReviewer()
        self.qm = QuarantineManager()
        self.whatsapp = MetaWhatsAppCISO()
        self.att_scanner = AttachmentThreatScanner()
        self.trainer = RedTeamSelfTrainer()
        AccountSecurityAuditor.seed_sample_accounts()

    def _decode_str(self, raw_header):
        if not raw_header: return ""
        decoded = decode_header(raw_header)
        res = ""
        for part, encoding in decoded:
            if isinstance(part, bytes):
                res += part.decode(encoding or "utf-8", errors="ignore")
            else:
                res += part
        return res

    def _extract_body_and_attachments(self, msg):
        body = ""
        attachments = []
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                disposition = str(part.get("Content-Disposition"))
                filename = part.get_filename()
                if filename:
                    decoded_name = self._decode_str(filename)
                    payload = part.get_payload(decode=True)
                    if payload: attachments.append((decoded_name, payload))
                elif content_type == "text/plain" and "attachment" not in disposition:
                    payload = part.get_payload(decode=True)
                    if payload: body += payload.decode(errors="ignore")
        else:
            payload = msg.get_payload(decode=True)
            if payload: body = payload.decode(errors="ignore")
        return body, attachments

    def fetch_and_scan_unread(self):
        if not self.gmail_user or not self.gmail_app_password:
            return
        try:
            mail = imaplib.IMAP4_SSL("imap.gmail.com")
            mail.login(self.gmail_user, self.gmail_app_password)
            mail.select("inbox")
            status, messages = mail.search(None, "UNSEEN")
            if status != "OK":
                mail.logout()
                return
            
            email_ids = messages[0].split()
            if email_ids:
                for eid in email_ids:
                    res, msg_data = mail.fetch(eid, "(RFC822)")
                    if res != "OK": continue
                    for response_part in msg_data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            sender = self._decode_str(msg.get("From"))
                            subject = self._decode_str(msg.get("Subject"))
                            body, attachments = self._extract_body_and_attachments(msg)
                            self.process_email(sender, subject, body, attachments)
            mail.logout()
        except Exception as e:
            print(f"[!] IMAP Connection/Sync Error: {e}")

    def process_email(self, sender: str, subject: str, body: str, attachments: list):
        analysis = self.detector.analyze_email(sender, subject, body)
        score = analysis["risk_score"]
        classification = analysis["classification"]
        signals = analysis["triggered_signals"]

        for filename, file_bytes in attachments:
            att_res = self.att_scanner.scan_attachment(filename, file_bytes)
            if att_res["risk_boost"] > 0:
                score = min(score + att_res["risk_boost"], 0.99)
                signals.extend(att_res["signals"])
                classification = "Phishing"

        if classification in ["Phishing", "Suspicious"]:
            q_id = self.qm.quarantine_email(sender, subject, body, score, classification)
            self.whatsapp.send_alert(f"🚨 *BEDAR THREAT QUARANTINED*\nFrom: {sender}\nSubject: {subject}")

    def run_forever(self):
        print("🛡️ Bedar 24/7 Autonomous Agent + Continuous Auto-Trainer Active...")
        cycle_counter = 0
        while True:
            try:
                self.fetch_and_scan_unread()
            except Exception as e:
                print(f"[!] Worker email scan exception: {e}")
            
            # Run continuous background adversarial simulation every 3 cycles (~45 seconds)
            cycle_counter += 1
            if cycle_counter >= 3:
                try:
                    self.trainer.run_single_background_simulation()
                except Exception as e:
                    print(f"[!] Auto-training background error: {e}")
                cycle_counter = 0

            time.sleep(self.check_interval if hasattr(self, 'check_interval') else 15)

if __name__ == "__main__":
    agent = AutonomousGmailAgent(check_interval=15)
    agent.run_forever()