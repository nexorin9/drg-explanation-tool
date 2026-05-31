# DRG 分组结果可解释性工具

## 项目简介

临床医生输入主诊断、主手术和并发症后，系统用规则引擎计算 DRG 分组结果，LLM 生成「为什么进这个组」「备选组对比（分数差、诊断要求）」的说明卡，帮助医生理解分组逻辑并主动优化临床路径。

## 核心功能

- ICD 编码解析（ICD-10 诊断 + ICD-9-CM-3 手术操作）
- 本地 DRG 分组规则引擎
- LLM 生成自然语言分组解释
- 备选组对比卡片
- CLI + Web 双触点

## 技术栈

- Python 3.11+（核心引擎 + 规则层 + LLM 调用）
- FastAPI（Web API）
- React + Vite（Web 前端）
- Rich（CLI 彩色输出）

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- （可选）Anthropic API Key

### 安装

```bash
pip install -r requirements.txt
cd web && npm install
```

### 使用 CLI

```bash
# 交互式查询
python -m src.cli.main explain --rules data/drg_rules_sample.yaml

# 批量处理
python -m src.cli.main batch \
  --rules data/drg_rules_sample.yaml \
  --input data/sample_input.json \
  --output results.csv
```

### 启动 Web API

```bash
python -m src.web.main
# 服务地址：http://localhost:8000
# API 文档：http://localhost:8000/docs
```

### API 端点清单

| 端点 | 方法 | 说明 |
|------|------|------|
| `/group` | POST | 单条 DRG 分组查询 |
| `/batch` | POST | 批量 DRG 分组查询 |
| `/explain` | POST | LLM 解释生成 |
| `/health` | GET | 健康检查 |

### 启动 Web 前端

```bash
cd web
npm install
npm run dev
# 访问地址：http://localhost:5173
```

### 环境变量

```bash
cp .env.example .env
# 编辑 .env 填入您的 Anthropic API Key
```

## 目录结构

```
drg-explanation-tool/
├── src/
│   ├── icd/         # ICD 编码数据模型
│   ├── rules/       # DRG 规则加载器与分组引擎
│   ├── llm/         # LLM 解释生成器
│   ├── cli/         # CLI 主入口和批量命令
│   └── web/         # FastAPI Web 服务
├── data/            # DRG 规则文件和示例数据
├── web/             # React 前端
├── tests/           # 单元测试
└── README.md
```

## 免责声明

本工具仅用于辅助理解 DRG 分组逻辑，**不提供任何诊断建议或医疗决策建议**。所有临床决策应遵循专业医学判断和当地医保政策规定。

## License

MIT License

---

## 支持作者
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |