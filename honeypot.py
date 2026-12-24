import uuid
import requests
from database import get_connection

class HoneypotManager:
    @staticmethod
    def get_active_ngrok_url() -> str:
        try:
            res = requests.get("http://127.0.0.1:4040/api/tunnels", timeout=2)
            if res.status_code == 200:
                tunnels = res.json().get("tunnels", [])
                for t in tunnels:
                    public_url = t.get("public_url", "")
                    if public_url.startswith("https://"):
                        return public_url
                if tunnels:
                    return tunnels[0].get("public_url", "")
        except Exception:
            pass
        return ""

    @staticmethod
    def create_canary_trap(trap_name: str) -> dict:
        base_url = HoneypotManager.get_active_ngrok_url()
        if not base_url:
            base_url = "https://bedar-soc-shield.ngrok-free.app" # Fallback secure URL

        token = uuid.uuid4().hex[:10].upper()
        canary_url = f"{base_url.rstrip('/')}/canary/{token}"
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO audit_logs (event_type, details)
                VALUES (?, ?)
            """, ("CANARY_ARMED", f"Auto-armed Canary Trap '{trap_name}' -> {canary_url}"))
            conn.commit()
            conn.close()
        except Exception:
            pass
            
        return {"success": True, "url": canary_url, "token": token}

    @staticmethod
    def trigger_decoy_intrusion(decoy_type: str, account_used: str, ip_address: str, details: str):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO honeypot_alerts (decoy_type, account_used, ip_address, details)
            VALUES (?, ?, ?, ?)
        """, (decoy_type, account_used, ip_address, details))
        
        cursor.execute("""
            INSERT INTO audit_logs (event_type, details)
            VALUES (?, ?)
        """, ("HONEYPOT_BREACH", f"Canary tripped! Trap: {decoy_type} | IP: {ip_address} | {details}"))
        
        conn.commit()
        conn.close()

    @staticmethod
    def get_honeypot_alerts():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM honeypot_alerts ORDER BY timestamp DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]