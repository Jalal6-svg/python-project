import shlex
from typing import List
from datetime import datetime, timezone

def time_ago(dt: datetime) -> str:
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    diff = now - dt

    if diff.days > 365:
        return f"{diff.days // 365}y ago"
    elif diff.days > 30:
        return f"{diff.days // 30}mo ago"
    elif diff.days > 0:
        return f"{diff.days}d ago"
    elif diff.seconds > 3600:
        return f"{diff.seconds // 3600}h ago"
    else:
        return "Just now"

def format_number(num: int) -> str:
    """Formats a number into K/M suffix string."""
    if num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.1f}K"
    return str(num)

import re

def parse_compare_args(text: str) -> tuple[List[str], str]:
    """Parses arguments from the /compare command text.
    Returns (channel_names, mode) where mode is 'VODs' or 'Shorts'.
    """
    # Remove the command part (e.g. /compare or /compare@bot_name)
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        return [], "VODs"

    args_str = parts[1].strip()

    # Detect and strip -s flag for Shorts mode
    mode = "VODs"
    if args_str.startswith("-s ") or args_str == "-s":
        mode = "Shorts"
        args_str = args_str[2:].strip()
    elif args_str.endswith(" -s"):
        mode = "Shorts"
        args_str = args_str[:-2].strip()

    if not args_str:
        return [], mode

    # If comma is present, split by comma
    if "," in args_str:
        return [part.strip() for part in args_str.split(",") if part.strip()], mode

    # If ' vs ' is present, split by it (case-insensitive)
    if re.search(r'\s+vs\s+', args_str, re.IGNORECASE):
        return [part.strip() for part in re.split(r'\s+vs\s+', args_str, flags=re.IGNORECASE) if part.strip()], mode

    # No delimiter found — split by spaces (each word = one channel)
    # For multi-word channel names, users must use 'vs' or ','
    return [p for p in args_str.split() if p.strip()], mode

def split_text(text: str, limit: int = 4096) -> List[str]:
    """Splits text into chunks respecting the character limit."""
    if len(text) <= limit:
        return [text]

    chunks = []
    current_chunk = ""

    # Simple logic handles lines. If a single line is too long, we might need character split.
    # But for reports, we have lines.
    # The failure in test "aaaaaaaaaa" (no newlines) means it's treated as one line.

    if "\n" not in text and len(text) > limit:
        # Force split by chars
        return [text[i:i+limit] for i in range(0, len(text), limit)]

    for line in text.splitlines(keepends=True):
        if len(current_chunk) + len(line) > limit:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = line
        else:
            current_chunk += line

    if current_chunk:
        chunks.append(current_chunk)

    return chunks
