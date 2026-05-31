# DRG Grouping Result Explainability Tool

## Project Overview

After a clinical physician inputs the primary diagnosis, primary procedure, and complications, the system uses a rule engine to calculate the DRG grouping result, and the LLM generates an explanation card covering "why this group was assigned" and "comparison with alternative groups (score difference, diagnostic requirements)", helping physicians understand the grouping logic and proactively optimize clinical pathways.

## Core Features

- ICD Code Parsing (ICD-10 diagnosis + ICD-9-CM-3 procedure)
- Local DRG Grouping Rule Engine
- LLM-Generated Natural Language Grouping Explanation
- Alternative Group Comparison Cards
- CLI + Web Dual Access Points

## Tech Stack

- Python 3.11+ (core engine + rule layer + LLM integration)
- FastAPI (Web API)
- React + Vite (Web frontend)
- Rich (CLI colored output)

## Quick Start

### Environment Requirements

- Python 3.11+
- Node.js 18+
- (Optional) Anthropic API Key

### Installation

```bash
pip install -r requirements.txt
cd web && npm install
```

### Using the CLI

```bash
# Interactive query
python -m src.cli.main explain --rules data/drg_rules_sample.yaml

# Batch processing
python -m src.cli.main batch \
  --rules data/drg_rules_sample.yaml \
  --input data/sample_input.json \
  --output results.csv
```

### Start Web API

```bash
python -m src.web.main
# Service address: http://localhost:8000
# API docs: http://localhost:8000/docs
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/group` | POST | Single DRG grouping query |
| `/batch` | POST | Batch DRG grouping query |
| `/explain` | POST | LLM explanation generation |
| `/health` | GET | Health check |

### Start Web Frontend

```bash
cd web
npm install
npm run dev
# Access address: http://localhost:5173
```

### Environment Variables

```bash
cp .env.example .env
# Edit .env and fill in your Anthropic API Key
```

## Directory Structure

```
drg-explanation-tool/
├── src/
│   ├── icd/         # ICD code data models
│   ├── rules/       # DRG rule loader and grouping engine
│   ├── llm/         # LLM explanation generator
│   ├── cli/         # CLI main entry and batch commands
│   └── web/         # FastAPI Web service
├── data/            # DRG rule files and sample data
├── web/             # React frontend
├── tests/           # Unit tests
└── README.md
```

## Disclaimer

This tool is for auxiliary understanding of DRG grouping logic only, **and does not provide any diagnostic advice or medical decision-making recommendations**. All clinical decisions should follow professional medical judgment and local medical insurance policy regulations.

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
