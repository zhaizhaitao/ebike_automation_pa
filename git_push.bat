@echo off
cd /d "C:\Users\anker\Desktop\ebike-automation"

echo Initializing Git repository...
git init

echo Configuring Git user...
git config user.name "Anker Team"
git config user.email "team@anker.com"

echo Adding all files...
git add .

echo Creating initial commit...
git commit -m "Initial commit: eBike automation plugin with agent and skills"

echo Renaming branch to main...
git branch -M main

echo Adding remote origin...
git remote add origin git@github.com:zhaizhaitao/ebike_automation_pa.git

echo Pushing to remote...
git push -u origin main

echo.
echo Done! Repository pushed to GitHub.
pause
