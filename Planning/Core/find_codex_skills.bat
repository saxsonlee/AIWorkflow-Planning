@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "START=%CD%"
set "PARENT=%START%\.."
set "PROJECT_CODEX_DIR="
set "USER_CODEX_DIR=%USERPROFILE%\.codex"
set "SKILL_NAME=planning-trigger"

for %%I in ("%PARENT%") do set "PARENT=%%~fI"

:search
if exist "%PARENT%\.codex\" (
  set "PROJECT_CODEX_DIR=%PARENT%\.codex"
  goto found
)

for %%I in ("%PARENT%\..") do set "NEXT=%%~fI"
if /I "%NEXT%"=="%PARENT%" goto found
set "PARENT=%NEXT%"
goto search

:found
echo Planning skill source:
echo %START%\%SKILL_NAME%
echo.
echo Detected install environments:
echo.
if defined PROJECT_CODEX_DIR (
  set "PROJECT_SKILLS_DIR=%PROJECT_CODEX_DIR%\skills"
  if not exist "!PROJECT_SKILLS_DIR!\" mkdir "!PROJECT_SKILLS_DIR!"
  echo [project] !PROJECT_SKILLS_DIR!
  if exist "!PROJECT_SKILLS_DIR!\%SKILL_NAME%\SKILL.md" (
    echo Installed:
    echo !PROJECT_SKILLS_DIR!\%SKILL_NAME%\SKILL.md
  ) else (
    echo Not installed yet.
  )
  echo Command:
  echo xcopy /E /I /Y "%START%\%SKILL_NAME%" "!PROJECT_SKILLS_DIR!\%SKILL_NAME%"
  echo.
) else (
  echo [project] not found
  echo.
)

if exist "%USER_CODEX_DIR%\" (
  set "USER_SKILLS_DIR=%USER_CODEX_DIR%\skills"
  if not exist "!USER_SKILLS_DIR!\" mkdir "!USER_SKILLS_DIR!"
  echo [user] !USER_SKILLS_DIR!
  if exist "!USER_SKILLS_DIR!\%SKILL_NAME%\SKILL.md" (
    echo Installed:
    echo !USER_SKILLS_DIR!\%SKILL_NAME%\SKILL.md
  ) else (
    echo Not installed yet.
  )
  echo Command:
  echo xcopy /E /I /Y "%START%\%SKILL_NAME%" "!USER_SKILLS_DIR!\%SKILL_NAME%"
  echo.
) else (
  echo [user] not found: %USER_CODEX_DIR%
  echo.
)

echo Recommendation:
echo Use [project] for project-specific planning behavior.
echo Use [user] only when every project should share the same planning trigger.
exit /b 0
