from database import get_connection

class QuarantineManager:
    @staticmethod
    def quarantine_email(sender: str, subject: str, body: str, risk_score: float, classification: str) -> int:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO emails (sender, subject, body, risk_score, classification, quarantined)
            VALUES (?, ?, ?, ?, ?, 1)
        """, (sender, subject, body, risk_score, classification))
        
        email_id = cursor.lastrowid
        
        cursor.execute("""
            INSERT INTO audit_logs (event_type, details)
            VALUES (?, ?)
        """, ("QUARANTINE", f"Email ID #{email_id} from '{sender}' quarantined (Risk: {risk_score}, Class: {classification}))"))
        
        conn.commit()
        conn.close()
        return email_id

    @staticmethod
    def restore_email(email_id: int) -> bool:
        """Restores (un-quarantines) an email back to the safe inbox view."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE emails SET quarantined = 0 WHERE id = ?", (email_id,))
        if cursor.rowcount > 0:
            cursor.execute("""
                INSERT INTO audit_logs (event_type, details)
                VALUES (?, ?)
            """, ("RESTORE_EMAIL", f"Quarantined Email ID #{email_id} restored to inbox by owner."))
            conn.commit()
            conn.close()
            return True
        conn.close()
        return False

    @staticmethod
    def get_quarantined_emails():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM emails WHERE quarantined = 1 ORDER BY scanned_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]