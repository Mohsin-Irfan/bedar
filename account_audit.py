from database import get_connection

class AccountSecurityAuditor:
    @staticmethod
    def seed_sample_accounts():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM accounts")
        
        sample_accounts = [
            ("root_admin", "admin@company.com", 1, 0),
            ("cfo_executive", "cfo@company.com", 1, 0),
            ("sarah_hr", "hr@company.com", 0, 0),
            ("ali_dev", "dev@company.com", 0, 1),
            ("fatima_sales", "sales@company.com", 0, 0)
        ]
        
        cursor.executemany("""
            INSERT INTO accounts (username, email, is_admin, has_mfa, status)
            VALUES (?, ?, ?, ?, 'Flagged')
        """, sample_accounts)
        
        conn.commit()
        conn.close()

    @staticmethod
    def audit_accounts():
        conn = get_connection()
        cursor = conn.cursor()
        # Prioritize admins first without MFA
        cursor.execute("""
            SELECT * FROM accounts 
            WHERE has_mfa = 0 
            ORDER BY is_admin DESC, username ASC
        """)
        flagged_rows = cursor.fetchall()
        
        audit_results = []
        for row in flagged_rows:
            acc = dict(row)
            risk_desc = f"CRITICAL: Admin account '{acc['username']}' lacks Multi-Factor Authentication!" if acc['is_admin'] \
                        else f"MODERATE: User account '{acc['username']}' lacks Multi-Factor Authentication."
            
            audit_results.append({
                "username": acc["username"],
                "email": acc["email"],
                "is_admin": bool(acc["is_admin"]),
                "risk_description": risk_desc
            })

        conn.commit()
        conn.close()
        return audit_results