"""Read a git history and divine the habits hiding inside it.

Everything is computed locally from `git log`: when you commit, what
you say, which file you cannot leave alone, and how much of your
history is fixing the rest of it. The fortune is deterministic per
repository, so your repo's fortune is yours alone.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime

STOPWORDS = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "with",
             "fix", "update", "add", "wip", "merge", "branch", "into", "from", "by"}

FORTUNES = [
    "A file you have not touched in a year will soon need you. Greet it kindly.",
    "Your next big refactor begins as a one line change on a Friday. Resist.",
    "The bug is in the code you were most sure about. It always is.",
    "A dependency you forgot you had will remind you it exists.",
    "Commit smaller. Your future self is already grateful.",
    "The test you skip writing today files a bug report next month.",
    "Somewhere in your history is a commit that solved this exact problem.",
    "Your streak is impressive. Your sleep schedule is not. The repo worries.",
    "A stranger will star this repo for a reason you will never learn.",
    "The README you write this week saves a question every month forever.",
]


@dataclass
class Oracle:
    repo: str
    commits: int = 0
    active_days: int = 0
    longest_streak: int = 0
    peak_hour: int = 0
    persona: str = ""
    mantra: str = ""
    busiest_weekday: str = ""
    nemesis_file: str = ""
    nemesis_count: int = 0
    fix_ratio: float = 0.0
    biggest_commit: str = ""
    biggest_lines: int = 0
    avg_subject_len: float = 0.0
    fortune: str = ""
    roasts: list[str] = field(default_factory=list)


def _git(root: str, *args: str) -> str:
    out = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=120)
    return out.stdout if out.returncode == 0 else ""


def _persona(hour: int) -> str:
    if hour < 5:
        return "a true night owl, the commits land when the world sleeps"
    if hour < 9:
        return "an early bird, shipping before most people wake"
    if hour < 18:
        return "an office hours professional, at least on paper"
    if hour < 23:
        return "an evening tinkerer, one more commit after dinner"
    return "a midnight oil burner, forever one commit from sleep"


def consult(root: str) -> Oracle:
    root = os.path.abspath(root)
    o = Oracle(repo=root)
    raw = _git(root, "log", "--pretty=format:%H%x09%aI%x09%s")
    lines = [ln for ln in raw.splitlines() if "\t" in ln]
    o.commits = len(lines)
    if not lines:
        o.fortune = "This repo has no past, so its future is unwritten. Lucky thing."
        return o
    dates, hours, weekdays, subjects = [], Counter(), Counter(), []
    fix_count = 0
    for ln in lines:
        _sha, iso, subject = ln.split("\t", 2)
        dt = datetime.fromisoformat(iso)
        dates.append(dt.date())
        hours[dt.hour] += 1
        weekdays[dt.strftime("%A")] += 1
        subjects.append(subject)
        if subject.lower().startswith(("fix", "hotfix", "bugfix")):
            fix_count += 1
    o.active_days = len(set(dates))
    streak, run, prev = 0, 0, None
    for d in sorted(set(dates)):
        run = run + 1 if prev and (d - prev).days == 1 else 1
        streak = max(streak, run)
        prev = d
    o.longest_streak = streak
    o.peak_hour = hours.most_common(1)[0][0]
    o.persona = _persona(o.peak_hour)
    o.busiest_weekday = weekdays.most_common(1)[0][0]
    words = Counter()
    for s in subjects:
        for w in re.findall(r"[a-z]{3,}", s.lower()):
            if w not in STOPWORDS:
                words[w] += 1
    o.mantra = words.most_common(1)[0][0] if words else ""
    o.fix_ratio = round(100 * fix_count / o.commits, 1) if o.commits else 0.0
    o.avg_subject_len = round(sum(len(s) for s in subjects) / len(subjects), 1)
    files = Counter()
    for ln in _git(root, "log", "--pretty=format:", "--name-only").splitlines():
        if ln.strip():
            files[ln.strip()] += 1
    if files:
        o.nemesis_file, o.nemesis_count = files.most_common(1)[0]
    stats = _git(root, "log", "--pretty=format:%H%x09%s", "--numstat")
    best_sha, best_lines, subjects_by_sha = "", 0, {}
    for ln in lines:
        sha, _iso, subject = ln.split("\t", 2)
        subjects_by_sha[sha] = subject
    current, total = "", 0
    for ln in stats.splitlines():
        if "\t" in ln and re.match(r"^[0-9a-f]{40}\t", ln):
            if total > best_lines:
                best_sha, best_lines = current, total
            current, total = ln.split("\t", 1)[0], 0
        elif "\t" in ln:
            parts = ln.split("\t")
            if parts[0].isdigit():
                total += int(parts[0]) + (int(parts[1]) if parts[1].isdigit() else 0)
    if total > best_lines:
        best_sha, best_lines = current, total
    o.biggest_commit = subjects_by_sha.get(best_sha, "")
    o.biggest_lines = best_lines
    seed = int(hashlib.sha256(root.encode()).hexdigest(), 16)
    o.fortune = FORTUNES[seed % len(FORTUNES)]
    if o.fix_ratio >= 30:
        o.roasts.append(f"{o.fix_ratio}% of your commits are fixes. You do not write code, you negotiate with it.")
    if o.peak_hour < 5 or o.peak_hour >= 23:
        o.roasts.append(f"Your peak commit hour is {o.peak_hour:02d}:00. The repo has seen your 3 AM face and kept the receipts.")
    if o.nemesis_count >= 20:
        o.roasts.append(f"You have changed {o.nemesis_file} {o.nemesis_count} times. It is not a file, it is a relationship.")
    if o.avg_subject_len < 15:
        o.roasts.append(f"Your average commit message is {o.avg_subject_len} characters. Future you is squinting.")
    if o.longest_streak >= 14:
        o.roasts.append(f"A {o.longest_streak} day commit streak. Impressive. Slightly alarming. Mostly impressive.")
    return o


def card(o: Oracle) -> str:
    lines = [
        "  THE GIT ORACLE HAS SPOKEN",
        f"  Repo: {o.repo}",
        f"  Commits read: {o.commits} across {o.active_days} active days (longest streak {o.longest_streak} days)",
        f"  You are {o.persona}.",
        f"  Peak hour {o.peak_hour:02d}:00, busiest day {o.busiest_weekday}, mantra word: {o.mantra or 'silence'}",
        f"  Nemesis file: {o.nemesis_file or 'none yet'} ({o.nemesis_count} changes)",
        f"  Biggest commit: {o.biggest_lines} lines, '{o.biggest_commit}'",
        f"  Chaos index: {o.fix_ratio}% of commits are fixes",
    ]
    for r in o.roasts:
        lines.append(f"  Roast: {r}")
    lines.append(f"  Fortune: {o.fortune}")
    width = max(len(ln) for ln in lines) + 2
    top = "+" + "-" * width + "+"
    body = "\n".join("| " + ln.ljust(width - 2) + " |" for ln in lines)
    return f"{top}\n{body}\n{top}"
