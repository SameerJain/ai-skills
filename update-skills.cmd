@echo off
rem Weekly skill update, run by the Windows task "AI skills weekly update".
rem Updates every globally installed skill (~/.agents/skills and its copies in
rem ~/.claude/skills). update-skills.log next to this file holds the last run only.
cd /d "%~dp0"
echo ===== %date% %time% > update-skills.log
call npx -y skills update -g < nul >> update-skills.log 2>&1
echo exit code %errorlevel% >> update-skills.log
