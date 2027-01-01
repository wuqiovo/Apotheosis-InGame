@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "rc=1"
set "stage=.setup.%RANDOM%.%RANDOM%"
mkdir "%stage%" || goto finish
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -Command "$ErrorActionPreference='Stop'; $stream=[IO.File]::OpenRead([IO.Path]::GetFullPath('cache\windows.tar.gz')); try { $hash=[Security.Cryptography.SHA256]::Create().ComputeHash($stream); if ([BitConverter]::ToString($hash).Replace('-','') -ne '@SHA@') { throw 'Python SHA-256 mismatch' } } finally { $stream.Dispose() }" || goto cleanup
"%SystemRoot%\System32\tar.exe" -xzf cache\windows.tar.gz -C "%stage%" || goto cleanup
"%stage%\python\python.exe" -I -B -X utf8 install.py @ACTION@
set "rc=%errorlevel%"
:cleanup
rmdir /s /q "%stage%"
:finish
popd
if not defined CI pause
exit /b %rc%
