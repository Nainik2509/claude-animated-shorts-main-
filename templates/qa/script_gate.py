#!/usr/bin/env python3
"""Check a script.md before production (GROWTH-RULES.md and CRAFT-CARD.md).

Usage: python3 script_gate.py path/to/script.md
Exit 0 = nothing blocks, 1 = something blocks. It checks the file, not the film.
"""
import re
import sys
from pathlib import Path

CARD = ["Viewer and why they care", "Chosen hook", "Open question", "Answered at line",
        "Viewer takes away", "Differs from existing videos and our last two films by",
        "OWNER LINE",
        "Niche", "Target audience", "Raw idea", "Reel goal", "Top problem and score",
        "Viral angle", "Text hook", "Verbal hook", "CTA"]


def narration(text):
    """Numbered lines under a heading that mentions narration, script or voice-over."""
    lines, inside = [], False
    for raw in text.splitlines():
        if raw.startswith("#"):
            inside = bool(re.search(r"narration|script|voice-?over", raw, re.I)) and raw.startswith("##")
            continue
        match = re.match(r"\s*\d+\.\s+(.*)", raw)
        if inside and match:
            lines.append(re.sub(r"\*\*[^*]+:\*\*\s*", "", match.group(1)).strip())
    return lines


def field(text, name):
    match = re.search(r"^[-*\s]*\**" + re.escape(name) + r"\**\s*:\**[ \t]*(.*)$", text, re.M)
    value = match.group(1).strip() if match else ""
    return "" if value.startswith("<") else value


def check(text):
    block, warn = [], []
    lines = narration(text)
    if not lines:
        block.append("no numbered narration under a '## Narration' heading")
    spoken = [l for l in lines if not l.startswith("OWNER LINE")]
    if spoken:
        first = len(re.split(r"(?<=[.?!])\s", spoken[0])[0].split())
        if first > 12:
            block.append(f"first sentence has {first} words (limit 12)")
        words = sum(len(l.split()) for l in spoken)
        if not 60 <= words <= 200:
            warn.append(f"{words} spoken words; channel Shorts usually need 60-200")
        joined = " ".join(spoken)
        if re.search(r"comment\s+(1|one)\s+or\s+(2|two)|\bnext:|comment\s+yes\b", joined, re.I):
            block.append("narration has a retired formula (Comment 1 or 2, Next:, comment YES)")
        if re.search(r"^(hi|hello|hey|welcome|in this video|today)\b", spoken[0], re.I):
            block.append("hook opens with a greeting or introduction")
    asks = [l for l in spoken if re.search(r"\b(subscribe|follow (us|me|for)|comment|save this|share this)\b", l, re.I)]
    if len(asks) > 1:
        block.append(f"{len(asks)} calls to action in the narration; use exactly one")
    goal = field(text, "Reel goal")
    if goal and not re.fullmatch(r"(follow|subscribe|comment|save)\.?", goal, re.I):
        block.append("reel goal must be one of Follow, Comment, Save")
    if len(field(text, "Text hook").split()) > 8:
        block.append("text hook is longer than 8 words")
    for name in CARD:
        if not field(text, name):
            block.append(f"craft card field empty or missing: {name}")
    if any(l.startswith("OWNER LINE: <") or "<your own words" in l for l in lines):
        block.append("the owner's line is still a placeholder in the narration")
    if len(re.findall(r"https?://", text)) < 2:
        block.append("fewer than 2 source links")
    return block, warn


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    block, warn = check(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for item in block:
        print("BLOCK", item)
    for item in warn:
        print("WARN ", item)
    print("PASS" if not block else f"FAIL ({len(block)})")
    return 1 if block else 0


if __name__ == "__main__":
    sys.exit(main())
