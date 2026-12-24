import os
import json
from groq import Groq

class AIRatingReviewer:
    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            self.client = None
        else:
            try:
                self.client = Groq(api_key=api_key)
            except Exception:
                self.client = None

    def _get_best_available_model(self) -> str:
        if not self.client:
            return "llama-3.3-70b-versatile"
        try:
            models_response = self.client.models.list()
            model_ids = [m.id for m in models_response.data if "llama" in m.id.lower() and "embed" not in m.id.lower()]
            priorities = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "llama3-70b-8192", "llama3-8b-8192"]
            for p in priorities:
                if p in model_ids:
                    return p
            if model_ids:
                return model_ids[0]
        except Exception:
            pass
        return "llama-3.3-70b-versatile"

    def get_second_opinion(self, sender: str, subject: str, body: str, rule_signals: list) -> dict:
        if not self.client:
            return {
                "ai_verdict": "Suspicious",
                "confidence_score": 0.5,
                "reasoning": "AI review skipped because GROQ_API_KEY is not set."
            }

        active_model = self._get_best_available_model()
        trimmed_body = body[:1000]
        
        combined_prompt = f"""[INSTRUCTION]: You are a precise cybersecurity analyst assistant. Output pure JSON only without markdown backticks.

[TASK]: Analyze this email for a small business owner.
- Sender: {sender}
- Subject: {subject}
- Body: {trimmed_body}
- Rule Signals: {', '.join(rule_signals)}

Return valid JSON with keys:
1. "ai_verdict": "Phishing" or "Suspicious" or "Clean"
2. "confidence_score": float between 0.0 and 1.0
3. "reasoning": 1-2 sentence plain-language explanation."""

        try:
            chat_completion = self.client.completions.create if hasattr(self.client, 'completions') else None
            # Standard chat completion with single user message
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "user", "content": combined_prompt}
                ],
                model=active_model
            )
            raw_content = chat_completion.choices[0].message.content.strip()
            if raw_content.startswith("```json"):
                raw_content = raw_content[7:]
            if raw_content.startswith("```"):
                raw_content = raw_content[3:]
            if raw_content.endswith("```"):
                raw_content = raw_content[:-3]
                
            return json.loads(raw_content.strip())
        except Exception as e:
            return {
                "ai_verdict": "Suspicious",
                "confidence_score": 0.6,
                "reasoning": f"Flagged by heuristic rules (AI review fallback due to: {str(e)[:40]})."
            }