@echo off
cd /d "C:\Users\anker\Desktop\ebike-automation"

REM Stage all changes
git add -A

REM Commit opencode-config branch
git commit -m "feat(opencode): OpenCode configuration with agent and skills"

REM Push opencode-config branch
git push -u origin opencode-config

REM Switch back to main branch
git checkout main

REM Push main branch
git push -u origin main

REM Display result
git branch -a
