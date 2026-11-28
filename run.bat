@echo off

cd /d "%~dp0"

python src\main.py ^
    --source programs\test_program.yaml ^
    --output program.bin ^
    --test-mode

pause