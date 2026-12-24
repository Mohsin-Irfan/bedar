from database import get_connection

class ApprovalManager:
    @staticmethod
    def get_pending_approvals():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM approvals WHERE status = 'Pending' ORDER BY requested_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def handle_approval(approval_id: int, decision: str) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM approvals WHERE id = ? AND status = 'Pending'", (approval_id,))
        approval = cursor.fetchone()
        
        if not approval:
            conn.close()
            return False
            
        cursor.execute("UPDATE approvals SET status = ? WHERE id = ?", (decision, approval_id))
        
        log_details = f"Owner executed '{decision}' for action '{approval['action_type']}' on target '{approval['target_entity']}'."
        cursor.execute("""
            INSERT INTO audit_logs (event_type, details)
            VALUES (?, ?)
        """, (f"OWNER_{decision.upper()}", log_details))
        
        conn.commit()
        conn.close()
        return True