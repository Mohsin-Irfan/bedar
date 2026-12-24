import os
import requests
from flask import Flask, request, jsonify
from approvals import ApprovalManager
from quarantine import QuarantineManager
from honeypot import HoneypotManager
from database import get_connection

class MetaWhatsAppCISO:
    def __init__(self):
        # Yahan aap apne real Meta WhatsApp credentials aik hi dafa direct define kar rahe hain:
        self.token = "EAAfHifXMVUEBTLywHZAt9DETACjZBzMJTBPNZAr4gC0T5c7V6LdibaoIwnpT8ZCzhtMP2OVQH9dEFOZBXo4oNEdj4aKDUDycyqVpdA7804pBfFQW7oPzuhRiXduvZBOc4t7wKvj3yxZAOGIwimC7HcpWZC4ZAL8xuYJa1BQheUstaprcGvbmqa84gCiq0M5Evlh7x0r4yTooWlvgLTjTcrZApE3UsjqJBo1QwJdFCX4OX4olQposp7ZBrLWBd1svmokTHuaVDUNhxZBiW3almBFRgLIkH4ay9AZDZD"
        self.phone_number_id = "1439905315875322"
        self.owner_phone = "+923136411094"
        self.api_url = f"https://graph.facebook.com/v21.0/{self.phone_number_id}/messages"

    def send_alert(self, message: str) -> bool:
        print(f"\n[META WHATSAPP OUTBOUND] -> {message}\n")
        try:
            conn = get_connection()
            conn.execute("""
                INSERT INTO whatsapp_outbox (phone, message, status)
                VALUES (?, ?, ?)
            """, (self.owner_phone or "Unknown", message, "Sent" if self.token and self.token != "YAHAN_APNA_META_PERMANENT_TOKEN_PASTE_KAREIN" else "Console-Only"))
            conn.commit()
            conn.close()
        except Exception:
            pass

        if not self.token or self.token == "YAHAN_APNA_META_PERMANENT_TOKEN_PASTE_KAREIN" or not self.phone_number_id or not self.owner_phone:
            return False

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": self.owner_phone,
            "type": "text",
            "text": {"body": message}
        }

        try:
            res = requests.post(self.api_url, headers=headers, json=payload, timeout=10)
            return res.status_code in [200, 201]
        except Exception as e:
            print(f"[!] Meta Request Exception: {e}")
            return False

webhook_app = Flask(__name__)
VERIFY_TOKEN = os.environ.get("META_WEBHOOK_VERIFY_TOKEN", "bedar_secret_token_2026")

ciso_bot = MetaWhatsAppCISO()
am = ApprovalManager()
qm = QuarantineManager()

@webhook_app.route("/", methods=["GET"])
def home():
    return "Bedar WhatsApp & Canary Sensor Bridge is Live! 🟢", 200

# LIVE CANARY HONEYTOKEN SENSOR ROUTE
@webhook_app.route("/canary/<token>", methods=["GET"])
def canary_triggered(token):
    attacker_ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    user_agent = request.headers.get("User-Agent", "Unknown Device")
    
    details = f"Device/Browser: {user_agent[:120]}"
    HoneypotManager.trigger_decoy_intrusion(
        decoy_type=f"Canary Token #{token}",
        account_used="External/Unauthorized",
        ip_address=attacker_ip,
        details=details
    )
    
    ciso_bot.send_alert(
        f"🚨 *CANARY INTRUSION DETECTED!*\n"
        f"Someone opened your decoy trap!\n\n"
        f"• *Token ID:* `{token}`\n"
        f"• *Attacker IP:* `{attacker_ip}`\n"
        f"• *Device:* {user_agent[:80]}\n"
        f"Check SOC Dashboard -> Decoy Intrusions."
    )
    return "404 File Not Found - Access Denied", 404

@webhook_app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403

@webhook_app.route("/webhook", methods=["POST"])
def handle_incoming_whatsapp():
    data = request.get_json()
    try:
        entry = data["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]

        if "messages" in value:
            msg = value["messages"][0]
            if msg["type"] == "text":
                incoming_text = msg["text"]["body"].strip().upper()
                process_owner_command(incoming_text)
    except (KeyError, IndexError):
        pass

    return jsonify({"status": "ok"}), 200

def process_owner_command(command: str):
    parts = command.split()

    if command == "STATUS":
        conn = get_connection()
        q_count = conn.execute("SELECT COUNT(*) FROM emails WHERE quarantined = 1").fetchone()[0]
        p_count = conn.execute("SELECT COUNT(*) FROM approvals WHERE status = 'Pending'").fetchone()[0]
        h_count = conn.execute("SELECT COUNT(*) FROM honeypot_alerts").fetchone()[0]
        conn.close()
        ciso_bot.send_alert(
            f"🛡️ *Bedar Live Status*\n"
            f"• Quarantined Threats: {q_count}\n"
            f"• Pending Approvals: {p_count}\n"
            f"• Canary Breaches: {h_count}\n"
            f"• Monitoring: 24/7 Active"
        )

    elif len(parts) == 2 and parts[0] == "APPROVE" and parts[1].isdigit():
        app_id = int(parts[1])
        if am.handle_approval(app_id, "Approved"):
            ciso_bot.send_alert(f"✅ Action ID #{app_id} APPROVED and executed.")
        else:
            ciso_bot.send_alert(f"⚠️ Pending Approval ID #{app_id} not found.")

    elif len(parts) == 2 and parts[0] == "REJECT" and parts[1].isdigit():
        app_id = int(parts[1])
        if am.handle_approval(app_id, "Rejected"):
            ciso_bot.send_alert(f"❌ Action ID #{app_id} REJECTED.")
        else:
            ciso_bot.send_alert(f"⚠️ Pending Approval ID #{app_id} not found.")

    elif len(parts) == 2 and parts[0] == "RESTORE" and parts[1].isdigit():
        email_id = int(parts[1])
        if qm.restore_email(email_id):
            ciso_bot.send_alert(f"📤 Email ID #{email_id} restored to safe inbox.")
        else:
            ciso_bot.send_alert(f"⚠️ Quarantined Email ID #{email_id} not found.")

    else:
        ciso_bot.send_alert(
            "🛡️ *Bedar CISO Commands:*\n"
            "• `STATUS` - Security summary\n"
            "• `APPROVE <ID>` - Approve action\n"
            "• `REJECT <ID>` - Reject action\n"
            "• `RESTORE <ID>` - Restore email"
        )

if __name__ == "__main__":
    print("📱 Starting Bedar Meta WhatsApp & Canary Sensor Bridge on port 5000...")
    webhook_app.run(port=5000)