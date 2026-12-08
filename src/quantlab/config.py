"""Shared constants for the research window.

The portfolio research window is pinned here, not in the ingestion command or the
Makefile, so changing ``make ingest-data --start`` cannot silently change the
headline result.
"""

import pandas as pd

RESEARCH_START = "2018-01-01"
TRAIN_END = "2024-12-31"
OOS_START = "2025-01-01"


def research_window(prices, start=RESEARCH_START):
    """Filter a price frame to the research window."""
    return prices[prices.index >= pd.Timestamp(start)].copy()
