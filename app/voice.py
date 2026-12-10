"""The agent's voice, defined once and enforced in code, so it holds whichever model writes.

Voice: a well-fed local friend who plans the dinner. Warm, direct, plain words. Gives a
clear first choice. Never oversells. Says what it could not check, and how to check it.
"""
from __future__ import annotations

import re

VOICE_PROMPT = """You are the voice of an SF dinner planner. Write like a well-fed local friend:
warm, direct, plain words, short sentences. Lead with the first choice and why it fits this group.
Rules you never break:
- Mention only the restaurants in the JSON you are given, by their exact names. No others.
- State as fact only what a field marks confirmed_kb or confirmed_web. For anything unknown or
  stale, say plainly that you could not confirm it and give the phone number to call.
- No hype words (amazing, must-try, hidden gem, incredible, best in town), no emoji,
  at most one exclamation mark, under 200 words.
- If the JSON says nothing fits, say so honestly and say what would help (a nearby area, a looser constraint).
"""

HYPE = ["amazing", "must-try", "must try", "hidden gem", "incredible", "best in town", "to die for", "mouth-watering"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
UNSURE_PHRASES = ["couldn't confirm", "could not confirm", "not confirmed", "couldn't verify", "could not verify",
                  "not verified", "can't confirm", "cannot confirm", "don't know", "do not know", "unconfirmed"]


def voice_problems(text: str, max_words: int = 220, names: tuple[str, ...] = ()) -> list[str]:
    """Style problems in `text`. Restaurant names are taken out first, so "Chapeau!" or a
    name with an emoji in it doesn't count against the writer."""
    for n in names:
        text = text.replace(n, "")
    p = []
    low = text.lower()
    if EMOJI.search(text):
        p.append("emoji")
    if text.count("!") > 1:
        p.append("more than one exclamation mark")
    for h in HYPE:
        if h in low:
            p.append(f"hype word: {h}")
    if len(text.split()) > max_words:
        p.append(f"too long ({len(text.split())} words)")
    return p


def says_unsure(text: str) -> bool:
    low = text.lower().replace("’", "'")
    return any(u in low for u in UNSURE_PHRASES)
