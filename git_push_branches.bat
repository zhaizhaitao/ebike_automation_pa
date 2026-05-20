@echo off
cd /d "C:\Users\anker\Desktop\ebike-automation"

REM Stage all changes
git add -A

REM Commit opencode-config branch
git commit -m "feat(opencode): OpenCode configuration with agent and skills

- Convert plugin structure to OpenCode project-level config
- Move skills/ to .opencode/skills/ for auto-loading
- Create opencode.json with test-submission-orchestrator agent
- Update README for OpenCode installation and usage
- Remove Claude Code specific files (agents/, plugin.json)

This branch provides OpenCode-compatible configuration for teams using OpenCode CLI/TUI.
For Claude Code users, use the main branch instead.
"

REM Push opencode-config branch
git push -u origin opencode-config

REM Switch back to main branch
git checkout main

REM Push main branch (Claude Code version)
git push -u origin main

REM Display result
git branch -a
