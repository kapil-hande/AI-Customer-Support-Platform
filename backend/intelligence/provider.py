import json
import os
import urllib.request
import urllib.error


class ProviderUnavailable(Exception):
    pass


class AIProvider:
    def analyze(self, title, description):
        api_key = os.getenv("AI_API_KEY", "")
        base_url = os.getenv("AI_API_BASE_URL", "")
        model = os.getenv("AI_MODEL", "")
        if not api_key or not base_url:
            raise ProviderUnavailable("AI provider is not configured.")
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "Return JSON with keys summary, suggested_category, suggested_priority, suggested_response."},
                {"role": "user", "content": f"Title: {title}\nDescription: {description}"},
            ],
            "temperature": 0,
        }
        request = urllib.request.Request(
            base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=12) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                raise ProviderUnavailable("AI provider rate limit reached.") from exc
            raise ProviderUnavailable("AI provider request failed.") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise ProviderUnavailable("AI provider timed out or is unavailable.") from exc
        try:
            content = data["choices"][0]["message"]["content"]
            return json.loads(content)
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            raise ProviderUnavailable("AI provider returned invalid analysis.") from exc
