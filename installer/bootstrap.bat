@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "rc=1"
set "stage=.setup.%RANDOM%.%RANDOM%"
mkdir "%stage%" || goto finish
powershell.exe -NoProfile -Command "if ((Get-FileHash -LiteralPath 'cache\windows.tar.gz' -Algorithm SHA256).Hash -ne '@SHA@') { throw 'Python SHA-256 mismatch' }" || goto cleanup
tar.exe -xzf cache\windows.tar.gz -C "%stage%" || goto cleanup
"%stage%\python\python.exe" -I -B -X utf8 install.py @ACTION@
set "rc=%errorlevel%"
:cleanup
rmdir /s /q "%stage%"
:finish
popd
if not defined CI pause
exit /b %rc%
