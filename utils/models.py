from dataclasses import dataclass
from typing import List

@dataclass
class SignalResult:
    """
    A strict data model representing a detected business signal.
    This ensures our output always has the exact fields
    """
    company: str
    signal_type: str
    source_url: str
    matched_keywords: List[str]
    signal_score: int
    detected_at: str
    reason: str
