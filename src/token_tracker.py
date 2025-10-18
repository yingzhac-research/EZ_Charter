"""
Token usage tracking utility.

Records token usage per LLM call, logs each step, and writes a timestamped
summary file to outputs/logs/ with estimated cost (USD) using Standard tier
per‑1M token prices.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from .logging_config import get_logger


@dataclass
class TokenRecord:
    timestamp: str
    provider: str  # "openai" | "anthropic" | other
    model: str
    call_type: str  # "text" | "image"
    context: Optional[str]
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    total_tokens: Optional[int]


class TokenTracker:
    """In-memory token usage tracker (singleton via get_token_tracker)."""

    def __init__(self) -> None:
        self._records: List[TokenRecord] = []

    def reset(self) -> None:
        self._records.clear()

    def record(
        self,
        *,
        provider: str,
        model: str,
        call_type: str,
        context: Optional[str],
        input_tokens: Optional[int],
        output_tokens: Optional[int],
        total_tokens: Optional[int],
    ) -> None:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._records.append(
            TokenRecord(
                timestamp=ts,
                provider=provider,
                model=model,
                call_type=call_type,
                context=context,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
            )
        )

        # Log immediately
        logger = get_logger()
        logger.info(
            f"[TOKENS] step={context or '-'} provider={provider} model={model} "
            f"type={call_type} in={input_tokens} out={output_tokens} total={total_tokens}"
        )

    def to_dict(self) -> Dict[str, Any]:
        # Pricing table (Standard tier, USD per 1M tokens)
        pricing = {
            # OpenAI
            "gpt-5": {"input": 1.25, "output": 10.0, "cached_input": 0.125},
            "gpt-5-mini": {"input": 0.25, "output": 2.0, "cached_input": 0.025},
            "gpt-5-nano": {"input": 0.05, "output": 0.4, "cached_input": 0.005},
            "gpt-4o": {"input": 2.50, "output": 10.0, "cached_input": 1.25},
            "gpt-4o-mini": {"input": 0.15, "output": 0.60, "cached_input": 0.075},
        }

        def normalize_model(m: Optional[str]) -> Optional[str]:
            if not m:
                return m
            m = m.strip()
            return m

        enriched_records: List[Dict[str, Any]] = []

        totals = {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "cost_input_usd": 0.0,
            "cost_output_usd": 0.0,
            "cost_total_usd": 0.0,
        }

        for r in self._records:
            rec = asdict(r)
            model_key = normalize_model(r.model)
            rate = pricing.get(model_key or "", {})
            rate_in = rate.get("input")
            rate_out = rate.get("output")

            in_tok = r.input_tokens or 0
            out_tok = r.output_tokens or 0
            tot_tok = r.total_tokens
            if tot_tok is None:
                tot_tok = in_tok + out_tok

            # Costs (if rate known)
            cost_in = (in_tok / 1_000_000) * rate_in if rate_in is not None else None
            cost_out = (out_tok / 1_000_000) * rate_out if rate_out is not None else None
            cost_total = None
            if cost_in is not None or cost_out is not None:
                cost_total = (cost_in or 0.0) + (cost_out or 0.0)

            rec.update({
                "cost_input_usd": round(cost_in, 6) if cost_in is not None else None,
                "cost_output_usd": round(cost_out, 6) if cost_out is not None else None,
                "cost_total_usd": round(cost_total, 6) if cost_total is not None else None,
                "unit_prices_per_1M": {
                    "input_usd": rate_in,
                    "output_usd": rate_out,
                } if rate else None,
            })

            enriched_records.append(rec)

            # Update totals
            totals["input_tokens"] += in_tok
            totals["output_tokens"] += out_tok
            totals["total_tokens"] += tot_tok or 0
            if cost_in is not None:
                totals["cost_input_usd"] += cost_in
            if cost_out is not None:
                totals["cost_output_usd"] += cost_out

        totals["cost_total_usd"] = round(totals["cost_input_usd"] + totals["cost_output_usd"], 6)
        totals["cost_input_usd"] = round(totals["cost_input_usd"], 6)
        totals["cost_output_usd"] = round(totals["cost_output_usd"], 6)

        return {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "records": enriched_records,
            "totals": totals,
            "pricing_tier": "standard",
            "currency": "USD",
        }

    def write_summary(self, logs_dir: str = "outputs/logs") -> Path:
        """Write a timestamped JSON summary file and return its path."""
        data = self.to_dict()
        out_dir = Path(logs_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = out_dir / f"token_summary_{stamp}.json"

        import json

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # Log location
        logger = get_logger()
        logger.info(f"[TOKENS] Summary written: {out_path}")
        return out_path


_singleton: Optional[TokenTracker] = None


def get_token_tracker() -> TokenTracker:
    global _singleton
    if _singleton is None:
        _singleton = TokenTracker()
    return _singleton

