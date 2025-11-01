@echo off
echo ============================================================
echo Windows Camera Permission Checker
echo ============================================================
echo.

echo [1] Checking if camera privacy settings allow desktop apps...
echo.
echo Please manually check:
echo   1. Press Win + I (Settings)
echo   2. Go to: Privacy ^& Security ^> Camera
echo   3. Ensure "Let desktop apps access your camera" is ON
echo   4. Check if Python is listed and allowed
echo.
pause

echo.
echo [2] Testing camera with PowerShell...
powershell -Command "Get-PnpDevice -Class Camera"
echo.
pause

echo.
echo [3] Testing Python camera access...
python -c "import cv2; cap = cv2.VideoCapture(0, cv2.CAP_DSHOW); print('Camera opened:', cap.isOpened()); ret, frame = cap.read(); print('Frame captured:', ret and frame is not None); cap.release()"
echo.
pause

echo.
echo [4] Full camera diagnostic...
python test_camera.py
echo.
pause

echo.
echo ============================================================
echo Diagnostic complete!
echo ============================================================
pause
