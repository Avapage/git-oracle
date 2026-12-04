# git-oracle

[![CI](https://github.com/Avapage/git-oracle/actions/workflows/ci.yml/badge.svg)](https://github.com/Avapage/git-oracle/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Avapage/git-oracle)](https://github.com/Avapage/git-oracle/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Fortunes](https://img.shields.io/badge/fortunes-deterministic-purple)](https://github.com/Avapage/git-oracle)

**Your repository knows things about you.** git-oracle reads a git
history and divines the habits hiding inside it: your peak commit
hour and the persona it makes you, your mantra word, the file you
cannot leave alone, your chaos index, a gentle roast, and one
fortune. The fortune is deterministic per repository, so your repo's
fortune belongs to your repo alone.

## Install

```bash
pip install git+https://github.com/Avapage/git-oracle
```

## Use

```bash
git-oracle ~/any/repo
git-oracle . --json
```

Real output, from a real project:

```text
  THE GIT ORACLE HAS SPOKEN
  Commits read: 354 across 19 active days (longest streak 19 days)
  You are a midnight oil burner, forever one commit from sleep.
  Peak hour 23:00, busiest day Tuesday, mantra word: deploy
  Nemesis file: pages.css (93 changes)
  Chaos index: 1.7% of commits are fixes
  Roast: You have changed pages.css 93 times. It is not a file,
  it is a relationship.
  Fortune: A stranger will star this repo for a reason you
  will never learn.
```

## What it reads

Commit timestamps, subjects, and file changes, all locally through
git log. Nothing is uploaded, nothing is changed. It works on any
repo you have ever kept, including the embarrassing ones. Especially
the embarrassing ones.

## License

MIT
