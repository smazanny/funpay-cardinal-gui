@echo off
chcp 65001 >nul
echo Устанавливаю библиотеки для FunPay Cardinal GUI...
python -m pip install --upgrade pywebview pystray pillow
echo.
echo Готово! Теперь можно запускать Start_GUI.bat
pause
