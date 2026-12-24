from database import get_connection

class AuditAndAlertManager:
    @staticmethod
    def get_audit_logs(limit: int = 30):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_whatsapp_outbox():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM whatsapp_outbox ORDER BY sent_at DESC LIMIT 20")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]