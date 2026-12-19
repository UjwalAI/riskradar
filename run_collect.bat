@echo off
cd /d C:\Users\Ujwal\riskradar
C:\Users\Ujwal\anaconda3\envs\riskradar\python.exe collect.py >> data\run_log.txt 2>&1
C:\Users\Ujwal\anaconda3\envs\riskradar\python.exe freshness_check.py >> data\run_log.txt 2>&1
