@echo off
cd /d "%~dp0"
python -m src.cli.main explain --rules data/drg_rules_sample.yaml %*