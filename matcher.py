"""
matcher.py — keyword detection engine
Loads triggers.json at startup and finds best-matching category for a message.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path
from typing import Optional


def _normalize(text: str) -> str:
    """Lowercase, strip accents, collapse whitespace."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def _typo_similar(a: str, b: str) -> bool:
    """
    Very lightweight Levenshtein ≤ 1 for short strings (≤ 6 chars).
    For longer strings we skip — accuracy not worth the CPU cost.
    """
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > 6 or len(b) > 6:
        return False
    # One-char delete / replace
    for i in range(len(a)):
        if a[:i] + a[i + 1:] == b:
            return True
    for i in range(len(b)):
        if b[:i] + b[i + 1:] == a:
            return True
    return False


class TriggerMatcher:
    def __init__(self, triggers_path: str = "triggers.json") -> None:
        path = Path(triggers_path)
        if not path.exists():
            raise FileNotFoundError(
                f"triggers.json not found at {triggers_path}. "
                "Run `python generator.py` first."
            )

        with open(path, encoding="utf-8") as f:
            raw: dict[str, list[str]] = json.load(f)

        # Build a flat lookup: normalized_trigger → category
        self._lookup: dict[str, str] = {}
        # Also keep per-category trigger lists for partial matching
        self._category_triggers: dict[str, list[str]] = {}

        for category, trigger_list in raw.items():
            normalized_list: list[str] = []
            for trigger in trigger_list:
                norm = _normalize(trigger)
                self._lookup[norm] = category
                normalized_list.append(norm)
            self._category_triggers[category] = normalized_list

    def match(self, message: str) -> Optional[str]:
        """
        Return the best-matching category string or None.
        Priority: exact → contains → typo → None
        """
        norm = _normalize(message)

        # 1. Exact match
        if norm in self._lookup:
            return self._lookup[norm]

        # 2. Message contains a trigger (whole-word or phrase match)
        for trigger, category in self._lookup.items():
            # Use word boundary check for single words
            if " " in trigger:
                if trigger in norm:
                    return category
            else:
                pattern = r"\b" + re.escape(trigger) + r"\b"
                if re.search(pattern, norm):
                    return category

        # 3. Typo tolerance — only for short messages
        words = norm.split()
        if len(words) <= 3:
            for word in words:
                for trigger, category in self._lookup.items():
                    if " " not in trigger and _typo_similar(word, trigger):
                        return category

        return None

    def categories(self) -> list[str]:
        return list(self._category_triggers.keys())
