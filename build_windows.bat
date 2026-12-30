@echo off
REM ====================================================================
REM  lock_prank.py 를 더블클릭용 .exe 로 만드는 윈도우 빌드 스크립트
REM  사용법: 이 파일(build_windows.bat)을 더블클릭하면 끝.
REM  결과물: dist\lock_prank.exe
REM ====================================================================
chcp 65001 >nul
echo [1/2] PyInstaller 설치 확인 중...
python -m pip install --upgrade pyinstaller || (echo 파이썬이 설치돼 있는지 확인하세요. & pause & exit /b 1)

echo [2/2] exe 빌드 중...
python -m PyInstaller --onefile --noconsole --name lock_prank lock_prank.py

echo.
echo 완료! dist\lock_prank.exe 를 확인하세요.
pause
