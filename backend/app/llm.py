# ...existing code...
import os
import requests
import json
from typing import Dict, Any

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_URL = os.getenv("LLM_PROVIDER_URL", "https://api.openai.com/v1/chat/completions")
MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

def _rule_based_classify(title: str, description: str) -> Dict[str, Any]:
    text = (title + " " + description).lower()
    if any(k in text for k in ("billing", "invoice", "charge")):
        category = "Billing"
    elif any(k in text for k in ("login", "password", "account")):
        category = "Account"
    elif any(k in text for k in ("feature", "request", "enhancement")):
        category = "FeatureRequest"
    elif any(k in text for k in ("error", "bug", "exception", "fail")):
        category = "Technical"
    else:
        category = "Other"

    if any(k in text for k in ("urgent", "asap", "immediately", "critical")):
        priority = "High"
    elif any(k in text for k in ("low", "whenever")):
        priority = "Low"
    else:
        priority = "Medium"

    return {"category": category, "priority": priority, "justification": "rule-based fallback"}

def _extract_json_from_text(text: str) -> Dict[str, Any]:
    try:
        return json.loads(text)
    except Exception:
        # try to find a JSON object substring
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start:end+1])
            except Exception:
                pass
    raise ValueError("No valid JSON found")

def call_llm_for_classification(title: str, description: str) -> Dict[str, Any]:
    if not LLM_API_KEY:
        return _rule_based_classify(title, description)

    headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
    prompt = (
        "Classify this support ticket and return JSON with keys: category, priority, justification.\n"
        f"Title: {title}\nDescription: {description}\n"
        "Categories: Billing, Technical, Account, FeatureRequest, Other\n"
        "Priority: High, Medium, Low\n"
        "Return JSON only."
    )
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a ticket triage assistant."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0,
    }

    try:
        resp = requests.post(LLM_URL, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        # support both chat-style and text-style responses
        content = None
        if isinstance(data, dict) and "choices" in data and len(data["choices"]) > 0:
            choice = data["choices"][0]
            if isinstance(choice, dict):
                content = (
                    choice.get("message", {}).get("content")
                    or choice.get("text")
                    or choice.get("output")
                )
        if not content:
            content = resp.text

        try:
            result = _extract_json_from_text(content)
        except Exception:
            result = {"category": "Other", "priority": "Medium", "justification": content.strip()}

        result["_raw"] = data
        return result
    except Exception as e:
        fb = _rule_based_classify(title, description)
        fb["justification"] = f"fallback due to error: {str(e)}"
        return fb
# ...existing code...