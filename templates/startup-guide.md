# DRG 分组结果可解释性工具 — 启动说明

## 环境要求

- Python 3.11+
- Node.js 18+
- （可选）Anthropic API Key

## 快速启动

### Step 1：安装 Python 依赖

```bash
cd drg-explanation-tool
pip install -r requirements.txt
```

### Step 2：配置 API Key（可选）

```bash
cp .env.example .env
# 编辑 .env 填入 Anthropic API Key
```

### Step 3：启动 Web API

```bash
python -m src.web.main
```

### Step 4：启动 Web 前端

```bash
cd web
npm install
npm run dev
```

### 或使用 CLI

```bash
python -m src.cli.main explain
```


## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/group` | POST | 单条 DRG 分组查询 |
| `/batch` | POST | 批量 DRG 分组查询 |
| `/explain` | POST | LLM 解释生成 |
| `/health` | GET | 健康检查 |

## 技术支持

如有问题，请提交 Issue。