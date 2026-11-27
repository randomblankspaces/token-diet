# Token discipline (drop into ~/.claude/CLAUDE.md)

Usage is spent by context size per turn, not by message count. Every turn re-sends
the whole conversation, so a 300k-token session costs ~30x a 10k one per message.

- Never Read images, video, PDFs or archives "to take a look." Only when the task needs the pixels, downscaled first.
- Never Read a large file whole: Grep for the part you need, then Read with offset+limit.
- One task per session. When the topic changes, say "new task, /clear first?"
- At a phase boundary of a big build, write a handoff note (task, files, commands, decisions, open questions) to disk and /compact.
- Prefer CLI tools (git, gh, curl) over MCP servers for the same job; MCP tool schemas sit in context every turn.
- Subagents only for broad searches whose raw output you don't need; ask for a short brief back.
- Don't paste long logs. Tail or grep them.
- Before reading a whole directory tree, list it and pick.

## Compact instructions
When compacting, keep: the current task and acceptance criteria, every file modified (full paths),
build/test/deploy commands, decisions made and why, open questions. Drop raw tool output and dead ends.
