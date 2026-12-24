class PhishingDetector:
    @staticmethod
    def analyze_email(sender: str, subject: str, body: str) -> dict:
        signals = []
        risk_score = 0.1
        
        lower_body = body.lower()
        lower_subject = subject.lower()
        sender_lower = sender.lower()
        
        # 1. Fake Domain & Executive Impersonation Checks
        executive_keywords = ["ceo", "cfo", "director", "admin", "hr_manager", "security_team"]
        if any(exec_kw in sender_lower for exec_kw in executive_keywords):
            if "@gmail.com" in sender_lower or "@yahoo.com" in sender_lower or "@outlook.com" in sender_lower:
                signals.append("Executive impersonation via free public email domain")
                risk_score += 0.35
            elif "-" in sender_lower or "support-" in sender_lower:
                signals.append("Typosquatting / Lookalike sender domain detected")
                risk_score += 0.30

        # 2. SPF / DKIM / DMARC Failure Simulation Headers
        if "spf=fail" in lower_body or "dkim=fail" in lower_body or "dmarc=fail" in lower_body:
            signals.append("Email Authentication Failure (SPF/DKIM/DMARC mismatch)")
            risk_score += 0.45

        # 3. Urgency & Coercion Patterns
        urgency_words = ["urgent", "immediate action", "account suspension", "verify credentials", "action required within 24 hours"]
        if any(w in lower_subject or w in lower_body for w in urgency_words):
            signals.append("High-pressure urgency language detected")
            risk_score += 0.25

        # 4. Malicious Links & Financial Coercion
        financial_terms = ["gift card", "bitcoin", "wire transfer", "crypto", "itunes card", "update billing"]
        if any(f in lower_body for f in financial_terms):
            signals.append("Financial coercion / gift card / crypto payment request")
            risk_score += 0.40

        risk_score = min(risk_score, 0.99)
        
        classification = "Clean"
        if risk_score >= 0.7:
            classification = "Phishing"
        elif risk_score >= 0.4:
            classification = "Suspicious"
            
        return {
            "risk_score": round(risk_score, 2),
            "classification": classification,
            "triggered_signals": signals
        }