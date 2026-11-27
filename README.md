# token-diet

Find out which Claude Code sessions are burning your plan's usage, and stop it.

Usage is spent by **context size per turn**, not message count. Every turn re-sends the whole
conversation, so a session that drifts to 300k context costs ~30x per message what a fresh one does.

## 1. See where it went

```bash
curl -O https://raw.githubusercontent.com/randomblankspaces/token-diet/main/session_cost.py
python3 session_cost.py --days 7
```

```
38 sessions in the last 7 days, 1327.3M tokens total

  tokens turns  avg ctx peak ctx  first message
  299.7M  1285     233k     367k  refactor the auth flow...
```

Reads only your local `~/.claude/projects` transcripts. Nothing leaves your machine. No dependencies.

## 2. Stop the bleed

Copy [CLAUDE.md](CLAUDE.md) into `~/.claude/CLAUDE.md`. It tells Claude to grep before reading,
skip media, keep one task per session and compact with a handoff note.

## Pro pack

The Pro pack adds a `PreToolUse` hook that **blocks** whole-file reads of big files and media,
so it enforces the rules above instead of hoping Claude follows them. It also comes with the
long-session playbook and monthly updates as Claude Code changes. Launching soon: watch this repo.

MIT licensed. Not affiliated with Anthropic.
