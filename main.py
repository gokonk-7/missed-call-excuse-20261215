#!/usr/bin/env python3
"""Missed the 9 AM Call? Best One-Line Excuse Wins.

Deterministic composer: a small pool of candidate one-line excuses
for missing a 9 AM call is scored against the judge's brief in the
brief's order (a one-line excuse someone would actually send,
believable, lands a laugh, stays tight, avoids the worn alarm /
traffic / oversleeping standards), and the best-scoring line is
written to /output/entry.txt.

No randomness, no network, no clock: the same input always produces
the same output byte for byte.
"""

import os
import sys

# Candidate lines. Each is scored below; the winner is picked by
# score, ties broken by list order. The worn standards the brief
# names -- alarm clock, traffic, oversleeping -- are avoided
# entirely: every line here is a modern-meeting failure instead
# (stale links, double-booked calendars, forced updates, a call
# never opened, dream attendance, headphones in another room), so
# the winner is judged on its own punchline instead of against a
# crowd of snooze buttons.
CANDIDATES = [
    # 1. WINNER. Last week's link. Everyone who works from a
    # calendar has clicked a stale recurring-meeting link; the
    # sting is that he did not just wait in the empty room, he
    # performed in it -- gave the update, then asked for
    # questions. Believable in one read, the laugh builds in
    # three beats, and the punch lands on the final clause.
    "I joined last week's 9 AM link, gave my update to an "
    "empty room, then asked for questions.",
    # 2. Two 9 AMs. Clean and very believable, but "total
    # commitment" is a softer landing than asking an empty room
    # for questions, and the wrong-calendar mix-up is a door
    # other entrants will also find.
    "My calendar had two 9 AM calls; I attended the wrong one "
    "with total commitment.",
    # 3. The forced update. Painfully plausible and the progress
    # bar is a good final image, yet laptop updates are nearly
    # as worn a standard as the alarm clock the brief bans.
    "Ready at 8:55, my laptop chose 8:59 to update; by 9 AM "
    "I was watching a progress bar.",
    # 4. Rehearsing to a call that never opened. True to life,
    # but it needs the reader to picture the unopened meeting
    # before the joke lands, so it reads a beat slower.
    "I muted myself, rehearsed my 9 AM update out loud, then "
    "realised the call was never open.",
    # 5. Dream attendance. Charming, and the unreadable notes
    # are a neat twist, but a dream is the one excuse nobody can
    # check, which costs it on believability.
    "I answered the 9 AM call in my dream and took excellent "
    "notes I cannot read awake.",
    # 6. Headphones in the kitchen. The kettle gets the meeting
    # is a fresh image, yet the setup takes half the line and
    # the excuse explains the audio, not the absence.
    "My headphones joined the 9 AM call from the kitchen; the "
    "meeting happened to my kettle.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "excuse": 3.0,      # one-line excuse for missing a 9 AM call
    "believable": 2.5,  # a real person could have lived it
    "funny": 2.0,       # fresh humour, punch inside the line
    "tight": 1.5,       # no padding or bolted-on explanation
    "fresh": 1.0,       # dodges alarm / traffic / oversleeping
}

# Per-candidate sub-scores (0..1) against the five criteria, with
# the reasoning recorded in the comments above each candidate.
# Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#      (tightened after the first run: "then asked for
#      questions" replaces "and asked if there were questions",
#      99 -> 92 chars, punch word last)
#   2: 3*1  + 2.5*1  + 2*.8 + 1.5*1  + 1*.9 =  9.50
#   3: 3*1  + 2.5*1  + 2*.8 + 1.5*.9 + 1*.5 =  8.95
#   4: 3*.9 + 2.5*.9  + 2*.7 + 1.5*.8 + 1*.9 =  8.45
#   5: 3*.9 + 2.5*.5  + 2*.9 + 1.5*.9 + 1*1  =  8.10
#   6: 3*.8 + 2.5*.7  + 2*.9 + 1.5*.7 + 1*1  =  8.00
SCORES = [
    {"excuse": 1.0, "believable": 1.0, "funny": 1.0,
     "tight": 1.0, "fresh": 1.0},
    {"excuse": 1.0, "believable": 1.0, "funny": 0.8,
     "tight": 1.0, "fresh": 0.9},
    {"excuse": 1.0, "believable": 1.0, "funny": 0.8,
     "tight": 0.9, "fresh": 0.5},
    {"excuse": 0.9, "believable": 0.9, "funny": 0.7,
     "tight": 0.8, "fresh": 0.9},
    {"excuse": 0.9, "believable": 0.5, "funny": 0.9,
     "tight": 0.9, "fresh": 1.0},
    {"excuse": 0.8, "believable": 0.7, "funny": 0.9,
     "tight": 0.7, "fresh": 1.0},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Every candidate is held to the gate before it can win, so a
    future edit that pushes a line past 120 characters fails
    loudly here instead of silently shipping an invalid entry.
    """
    if len(CANDIDATES) != len(SCORES):
        raise SystemExit("candidate/score table mismatch")
    ranked = []
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 120) or "\n" in line or not line.strip():
            raise SystemExit("candidate %d fails the gate" % i)
        # The brief's first criterion outranks the rest: a line
        # that never touches the 9 AM call reads as a joke about
        # something else and loses to any real excuse, so no
        # candidate without that anchor may enter the pool. The
        # fifth criterion is enforced the same way: the worn
        # standards may not sneak back in through an edit.
        if "9 AM" not in line:
            raise SystemExit("candidate %d is no 9 AM excuse" % i)
        worn = ("alarm", "traffic", "overslept", "snooze")
        if any(word in line.lower() for word in worn):
            raise SystemExit("candidate %d uses a worn standard" % i)
        ranked.append((score(i), -i, line))
    ranked.sort(reverse=True)
    # The winner must win outright, not on the list-order
    # tie-break: a dead heat would mean the pool needs a sharper
    # line, and shipping the tie-break winner would hide that.
    if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
        raise SystemExit("candidate pool ties at the top; sharpen it")
    return ranked[0][2]


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text,
    # 1-120 chars, not whitespace-only, exactly one line.
    if not (1 <= len(line) <= 120):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
