import os
import hashlib
import requests

class AttachmentThreatScanner:
    DANGEROUS_EXTENSIONS = {".exe", ".scr", ".bat", ".cmd", ".vbs", ".js", ".ps1", ".iso", ".dll"}

    def __init__(self):
        self.vt_api_key = os.environ.get("VIRUSTOTAL_API_KEY")

    def scan_attachment(self, filename: str, file_bytes: bytes) -> dict:
        ext = os.path.splitext(filename)[1].lower()
        sha256_hash = hashlib.sha256(file_bytes).hexdigest()
        signals = []
        risk_boost = 0.0

        # 1. Executable / Script Extension Check
        if ext in self.DANGEROUS_EXTENSIONS:
            signals.append(f"High-risk executable/script attachment detected ({filename})")
            risk_boost += 0.50

        # 2. VirusTotal Hash Lookup (if API key provided)
        if self.vt_api_key:
            headers = {"x-apikey": self.vt_api_key}
            url = f"https://www.virustotal.com/api/v3/files/{sha256_hash}"
            try:
                res = requests.get(url, headers=headers, timeout=8)
                if res.status_code == 200:
                    stats = res.json()["data"]["attributes"]["last_analysis_stats"]
                    malicious_count = stats.get("malicious", 0)
                    if malicious_count > 0:
                        signals.append(f"VirusTotal Sandbox Flagged: {malicious_count} engines detected malware in '{filename}'")
                        risk_boost += 0.70
            except Exception as e:
                print(f"[!] VirusTotal lookup warning: {e}")

        return {
            "filename": filename,
            "sha256": sha256_hash,
            "risk_boost": risk_boost,
            "signals": signals
        }