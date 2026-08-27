"""
llm/groq_client.py
Resilient Groq API Client with Environment & Streamlit Secrets Loading,
Timeout Handling, Structured JSON Extraction, and Deterministic Fallback.
"""

import os
import json
import re
from typing import Optional, Dict, Any, Tuple
from dotenv import load_dotenv

# Load local .env if present
load_dotenv()

try:
    from groq import Groq
except ImportError:
    Groq = None


def get_groq_api_key(user_provided_key: Optional[str] = None) -> Optional[str]:
    """
    Retrieves Groq API key in priority order:
    1. User explicitly passed key (from Streamlit sidebar input)
    2. Environment variable GROQ_API_KEY
    3. Streamlit secrets (`st.secrets["GROQ_API_KEY"]`)
    """
    if user_provided_key and user_provided_key.strip():
        return user_provided_key.strip()

    env_key = os.getenv("GROQ_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()

    try:
        import streamlit as st
        if hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"].strip()
    except Exception:
        pass

    return None


class GroqClient:
    """
    Wrapper around the Groq API with robust error handling and fallback logic.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "llama-3.3-70b-versatile"):
        self.api_key = get_groq_api_key(api_key)
        self.model = model
        self._client = None

        if self.api_key and Groq is not None:
            try:
                self._client = Groq(api_key=self.api_key)
            except Exception as e:
                self._client = None

    def is_available(self) -> bool:
        """Returns True if Groq client is configured and initialized."""
        return self._client is not None

    def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 1500
    ) -> Tuple[bool, str]:
        """
        Sends a completion request to Groq LLM.
        Returns: (success_bool, response_text_or_error_message)
        """
        if not self.is_available():
            return False, "Groq API key not configured or client unavailable."

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            content = response.choices[0].message.content.strip()
            return True, content
        except Exception as e:
            return False, f"Groq API Error: {str(e)}"

    def complete_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 2000
    ) -> Tuple[bool, Any]:
        """
        Sends request and parses guaranteed JSON response from Groq LLM.
        """
        json_sys_prompt = (
            (system_prompt or "") +
            "\nIMPORTANT: You must return ONLY valid, parseable JSON. Do not include markdown code blocks or conversational commentary."
        ).strip()

        success, raw_text = self.complete(
            prompt=prompt,
            system_prompt=json_sys_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )

        if not success:
            return False, raw_text

        # Extract JSON from potential code fences or raw text
        cleaned_json = raw_text.strip()
        if "```json" in cleaned_json:
            cleaned_json = cleaned_json.split("```json", 1)[1].split("```", 1)[0].strip()
        elif "```" in cleaned_json:
            cleaned_json = cleaned_json.split("```", 1)[1].split("```", 1)[0].strip()

        try:
            parsed = json.loads(cleaned_json)
            return True, parsed
        except Exception as parse_err:
            # Fallback: try finding first { and last }
            try:
                start_idx = cleaned_json.find('{')
                end_idx = cleaned_json.rfind('}')
                if start_idx != -1 and end_idx != -1:
                    sub_json = cleaned_json[start_idx:end_idx+1]
                    parsed = json.loads(sub_json)
                    return True, parsed
            except Exception:
                pass
            return False, f"Failed to parse JSON response: {str(parse_err)}"
