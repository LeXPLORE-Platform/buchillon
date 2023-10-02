@echo off
setlocal enabledelayedexpansion

:: Ensure correct location
cd "C:\Users\Seatronic 1147\Documents\Data_Lexplore\git\buchillon"

:: Load input variables
call "scripts\input_batch.bat"

%pythonenv% %script% "live"

%pythonenv% %upload% -w

timeout 20

curl "https://api.datalakes-eawag.ch/update/597"
