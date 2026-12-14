@echo off
setlocal
cd /d "%~dp0"

:menu
cls
echo ============================================================
echo   Hotel Booking and Cancellation Analysis - Launcher
echo   (Synthetic Dataset, seed=42)
echo ============================================================
echo.
echo   [1] Open Streamlit Dashboard (Default - press Enter)
echo   [2] Open Jupyter Notebook (EDA)
echo   [3] Run Full Pipeline + Pytest Suite
echo   [4] Open Charts and Reports Folder
echo   [5] Open Power BI Build Guide
echo   [6] Exit
echo.
set "choice="
set /p "choice=Select an option (1-6) [1]: "
if "%choice%"=="" set "choice=1"

if "%choice%"=="1" goto streamlit
if "%choice%"=="2" goto notebook
if "%choice%"=="3" goto pipeline
if "%choice%"=="4" goto reports
if "%choice%"=="5" goto powerbi
if "%choice%"=="6" goto end

echo Invalid choice. Please enter 1 to 6.
pause
goto menu

:streamlit
echo.
if not exist "data\clean\fact_bookings.csv" (
    echo Clean data not found. Running data generation and cleaning first...
    python src\generate_data.py
    python src\clean_data.py
)
echo Starting Streamlit Dashboard... (Press Ctrl+C to stop)
python -m streamlit run app\streamlit_app.py
pause
goto menu

:notebook
echo.
echo Starting Jupyter Notebook... (Press Ctrl+C to stop)
python -m jupyter notebook notebooks\01_hotel_booking_analysis.ipynb
pause
goto menu

:pipeline
echo.
echo Running full pipeline...
python src\generate_data.py && python src\clean_data.py && python src\run_sqlite_pipeline.py && python src\analyze_bookings.py && python src\excel_crosscheck.py && python -m pytest -v -p no:cacheprovider tests\test_pipeline.py
echo.
echo Pipeline and tests finished!
pause
goto menu

:reports
start "" "%~dp0reports\figures"
start "" "%~dp0reports"
goto menu

:powerbi
start "" "%~dp0powerbi\POWERBI_BUILD_GUIDE.md"
start "" "%~dp0powerbi"
goto menu

:end
endlocal
exit /b 0
