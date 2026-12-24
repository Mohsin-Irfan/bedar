import re
import socket
import datetime

class ThreatIntelligence:
    @staticmethod
    def extract_domains(text: str) -> list:
        pattern = r'https?://([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        return list(set(re.findall(pattern, text)))

    @staticmethod
    def lookup_domain(domain: str) -> dict:
        # Heuristic / Simulated live lookup for fast SOC telemetry
        suspicious_keywords = ["secure", "login", "verify", "update", "account", "bank", "portal"]
        is_suspicious = any(kw in domain.lower() for kw in suspicious_keywords)
        
        try:
            ip = socket.gethostbyname(domain)
        except Exception:
            ip = "Unresolved / Dead IP"

        return {
            "domain": domain,
            "ip": ip,
            "reputation": "Malicious / Lookalike" if is_suspicious else "Clean / Verified",
            "risk_score": 0.85 if is_suspicious else 0.05
        }