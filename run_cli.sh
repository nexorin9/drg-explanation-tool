#!/bin/bash
cd "$(dirname "$0")" || exit 1
python -m src.cli.main explain --rules data/drg_rules_sample.yaml "$@"