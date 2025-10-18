"""
Unified LLM Client for OpenAI and Anthropic APIs
Handles both text and multimodal (text + image) requests
"""

import os
import base64
from typing import Optional, Tuple
from dotenv import load_dotenv
from openai import OpenAI
from anthropic import Anthropic

# Load environment variables
load_dotenv()


class LLMClient:
    """Unified client for multiple LLM providers"""
    
    def __init__(self):
        """Initialize API clients"""
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        
        # Initialize clients
        self.openai_client = OpenAI(api_key=self.openai_api_key) if self.openai_api_key else None
        self.anthropic_client = Anthropic(api_key=self.anthropic_api_key) if self.anthropic_api_key else None
        
        # Token tracker
        try:
            from .token_tracker import get_token_tracker  # local import to avoid cycles
            self._token_tracker = get_token_tracker()
        except Exception:
            self._token_tracker = None

    def _extract_usage_tokens(self, usage_obj):
        """Return (input_tokens, output_tokens, total_tokens) from a usage object or dict."""
        if not usage_obj:
            return None, None, None
        # Object-style
        in_tok = getattr(usage_obj, "input_tokens", None)
        out_tok = getattr(usage_obj, "output_tokens", None)
        total_tok = getattr(usage_obj, "total_tokens", None)
        # Dict-style fallback
        try:
            if in_tok is None:
                in_tok = usage_obj.get("input_tokens")  # type: ignore[attr-defined]
            if out_tok is None:
                out_tok = usage_obj.get("output_tokens")  # type: ignore[attr-defined]
            if total_tok is None:
                total_tok = usage_obj.get("total_tokens")  # type: ignore[attr-defined]
        except Exception:
            pass
        if total_tok is None and (in_tok is not None or out_tok is not None):
            total_tok = (in_tok or 0) + (out_tok or 0)
        return in_tok, out_tok, total_tok

    def _is_anthropic(self, model: str) -> bool:
        """Check if model is from Anthropic"""
        return "claude" in model.lower() or "anthropic" in model.lower()

    def call_text(self, model: str, prompt: str, max_tokens: int = 2000, context: Optional[str] = None) -> str:
        """
        Call LLM with text-only input
        
        Args:
            model: Model name (e.g., "gpt-4o-mini", "claude-3-5-sonnet")
            prompt: Text prompt
            max_tokens: Maximum tokens in response
            
        Returns:
            Model response as string
        """
        if self._is_anthropic(model):
            if not self.anthropic_client:
                raise ValueError("Anthropic API key not found")
            
            message = self.anthropic_client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=[{
                    "role": "user",
                    "content": [{"type": "text", "text": prompt}]
                }]
            )
            # Track tokens (Anthropic)
            usage = getattr(message, "usage", None)
            in_tok, out_tok, total_tok = self._extract_usage_tokens(usage)
            if self._token_tracker:
                self._token_tracker.record(
                    provider="anthropic",
                    model=model,
                    call_type="text",
                    context=context,
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    total_tokens=total_tok,
                )
            return message.content[0].text
        
        else:
            if not self.openai_client:
                raise ValueError("OpenAI API key not found")
            
            response = self.openai_client.responses.create(
                model=model,
                input=prompt
            )
            # Track tokens (OpenAI)
            usage = getattr(response, "usage", None)
            in_tok, out_tok, total_tok = self._extract_usage_tokens(usage)
            if self._token_tracker:
                self._token_tracker.record(
                    provider="openai",
                    model=model,
                    call_type="text",
                    context=context,
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    total_tokens=total_tok,
                )
            return response.output_text

    def call_with_image(
        self, 
        model: str, 
        prompt: str, 
        image_path: str,
        max_tokens: int = 2000,
        context: Optional[str] = None
    ) -> str:
        """
        Call LLM with text + image input (multimodal)
        
        Args:
            model: Model name
            prompt: Text prompt
            image_path: Path to image file
            max_tokens: Maximum tokens in response
            
        Returns:
            Model response as string
        """
        # Encode image to base64
        media_type, b64_data = self._encode_image(image_path)
        
        if self._is_anthropic(model):
            if not self.anthropic_client:
                raise ValueError("Anthropic API key not found")
            
            message = self.anthropic_client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=0,
                system=(
                    "You are a careful assistant. Respond with a single valid JSON object only. "
                    "Do not include markdown, code fences, or commentary outside JSON."
                ),
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": b64_data
                            }
                        }
                    ]
                }]
            )
            
            # Collect all text blocks
            parts = []
            for block in message.content:
                if getattr(block, "type", None) == "text":
                    parts.append(block.text)
            # Track tokens (Anthropic)
            usage = getattr(message, "usage", None)
            in_tok, out_tok, total_tok = self._extract_usage_tokens(usage)
            if self._token_tracker:
                self._token_tracker.record(
                    provider="anthropic",
                    model=model,
                    call_type="image",
                    context=context,
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    total_tokens=total_tok,
                )
            return "".join(parts).strip()
        
        else:
            if not self.openai_client:
                raise ValueError("OpenAI API key not found")
            
            data_url = f"data:{media_type};base64,{b64_data}"
            response = self.openai_client.responses.create(
                model=model,
                input=[{
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        {"type": "input_image", "image_url": data_url}
                    ]
                }]
            )
            # Track tokens (OpenAI)
            usage = getattr(response, "usage", None)
            in_tok, out_tok, total_tok = self._extract_usage_tokens(usage)
            if self._token_tracker:
                self._token_tracker.record(
                    provider="openai",
                    model=model,
                    call_type="image",
                    context=context,
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    total_tokens=total_tok,
                )
            return (response.output_text or "").strip()

    def _encode_image(self, image_path: str) -> Tuple[str, str]:
        """
        Encode image file to base64
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (media_type, base64_string)
        """
        import mimetypes
        
        mime, _ = mimetypes.guess_type(image_path)
        media_type = mime or "image/png"
        
        with open(image_path, "rb") as f:
            b64_data = base64.b64encode(f.read()).decode("utf-8")
        
        return media_type, b64_data

