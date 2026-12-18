@echo off
setlocal DisableDelayedExpansion
where.exe /q node.exe || (echo Node.js is required 1>&2 & exit /b 127)
node.exe "%~dp0worktree-audit.mjs" %*
exit /b %errorlevel%
