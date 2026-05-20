import json
import re
import time
from typing import Dict, Any, Optional
from groq import Groq

try:
    from config import GROQ_API_KEYS
except ImportError:
    GROQ_API_KEYS = ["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"]

# Global index to track which key we are on across all client instances
_current_key_index = 0

class GroqClient:
    def __init__(self, api_key: Optional[str] = None) -> None:
        global _current_key_index
        # Hackathon note: Production should load from environment variables
        self.api_key: str = api_key or GROQ_API_KEYS[_current_key_index]
        self.client: Groq = Groq(api_key=self.api_key)
        self.model: str = "llama-3.3-70b-versatile"

    def rotate_key(self):
        """Switches to the next API key in the list."""
        global _current_key_index
        _current_key_index = (_current_key_index + 1) % len(GROQ_API_KEYS)
        self.api_key = GROQ_API_KEYS[_current_key_index]
        self.client = Groq(api_key=self.api_key)
        print(f"Groq API key rotated to index {_current_key_index}")

    def generate(self, prompt: str, retries: int = 5) -> str:
        """Send prompt, rotate on 429 and retry."""
        for attempt in range(retries + 1):
            try:
                completion = self.client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=self.model,
                    temperature=0.5,
                    max_tokens=1024,
                )
                return completion.choices[0].message.content
            except Exception as e:
                if "429" in str(e) and attempt < retries:
                    print(f"Groq rate limited on attempt {attempt+1}. Rotating key...")
                    self.rotate_key()
                else:
                    print(f"Groq error: {e}")
                    if attempt == retries:
                        return ""
                    else:
                        print(f"Retrying anyway in 1s...")
                        time.sleep(1)
        return ""

    def structured_call(self, prompt: str) -> Dict[str, Any]:
        text: str = self.generate(prompt)
        if not text:
            return {}
        try:
            # Find first JSON object in response
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                res: Dict[str, Any] = json.loads(match.group(0))
                return res
        except Exception as e:
            print(f"JSON parse error: {e}")
        return {}
