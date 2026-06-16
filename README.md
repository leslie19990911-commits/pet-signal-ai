# PetSignal 宠物异常行为早筛助手

PetSignal 是一个面向养猫用户的宠物异常行为早筛 MVP。它通过每日选择题问卷记录猫的进食、饮水、猫砂盆、尿团、精神状态和呕吐等情况，生成今日观察报告和问诊前摘要，帮助主人判断下一步是继续观察、线上问诊，还是尽快就医。

> 说明：本项目只做异常行为早筛和记录整理，不做疾病诊断，不能替代宠物医生。

## 项目亮点

- 每日首次进入页面弹出记录提醒。
- 独立问卷页面，全部为选择题，降低用户记录成本。
- 支持宠物档案创建、选择和删除。
- 根据每日记录生成风险等级和今日观察报告。
- 自动生成适合发给宠物医生的问诊前摘要。
- 支持 Docker 本地运行。
- 可选接入 OpenAI 兼容的大模型接口，例如 DeepSeek。

## 当前 MVP 流程

```text
进入页面
→ 每日提醒弹窗
→ 选择“现在填”
→ 进入今日宠物情况问卷
→ 提交选择题记录
→ 生成今日异常早筛日报
→ 生成问诊前报告
```

## 技术架构

```text
Frontend: 原生 HTML / CSS / JavaScript
Backend: Python 标准库 HTTP Server
Database: SQLite
AI: OpenAI 兼容 Chat Completions API，可选
Container: Docker / Docker Compose
```

项目没有依赖 npm 包，也没有依赖 FastAPI、Flask 等后端框架，方便作为轻量 MVP 演示和二次开发。

## 目录结构

```text
pet-signal-local/
  backend/
    app/
      ai_report.py      # 报告生成，大模型调用和规则模板 fallback
      database.py       # SQLite 数据访问
      main.py           # 本地 HTTP 服务和 API
      risk_engine.py    # 风险判断规则
  frontend/
    index.html          # H5 页面
    styles.css          # 页面样式
    app.js              # 前端交互
    pet-hero.svg        # 本地宠物插画
  tests/                # 单元测试和接口测试
  Dockerfile
  docker-compose.yml
  run_local.py
  start.bat
```

## 本地启动

Windows 下可以直接双击：

```text
start.bat
```

然后打开：

```text
http://127.0.0.1:8765
```

也可以使用命令行：

```powershell
python run_local.py
```

## Docker 运行

复制环境变量模板：

```powershell
Copy-Item .env.docker.example .env
```

编辑 `.env`：

```text
PET_SIGNAL_AI_API_KEY=你的 API Key
PET_SIGNAL_AI_ENDPOINT=https://api.deepseek.com/chat/completions
PET_SIGNAL_AI_MODEL=deepseek-chat
```

启动：

```powershell
docker compose up -d --build
```

访问：

```text
http://127.0.0.1:8765
```

停止：

```powershell
docker compose down
```

Docker 数据默认保存在：

```text
data/petsignal.db
```

## AI 密钥配置

不配置密钥也能运行，系统会使用规则模板生成报告。

配置密钥后，后端会把宠物档案、最近记录、今日问卷和风险判断结果发送给大模型，生成更自然的日报和问诊前摘要。

环境变量：

```text
PET_SIGNAL_AI_API_KEY=你的 API Key
PET_SIGNAL_AI_ENDPOINT=https://api.deepseek.com/chat/completions
PET_SIGNAL_AI_MODEL=deepseek-chat
```

## 主要 API

```text
GET    /api/health
GET    /api/pets
POST   /api/pets
DELETE /api/pets/{id}
GET    /api/records?pet_id={id}
POST   /api/records
```

## 测试

```powershell
python -m unittest discover -s tests
```

测试覆盖：

- 风险判断规则。
- 创建宠物和提交记录的端到端流程。
- 删除宠物时同步删除记录。
- 前端页面基础结构。
- 问卷是否保持选择题为主。

## 产品定位

PetSignal 的核心不是“宠物翻译器”，而是帮助主人判断“什么时候该行动”。

当前 MVP 验证三个问题：

```text
1. 用户是否愿意每天用 30 秒记录宠物状态。
2. 风险提示和问诊摘要是否能缓解焦虑。
3. 用户是否愿意为异常提醒和问诊报告付费。
```

## 后续路线

### V1：线上软件产品

- 用户登录。
- 多宠物管理。
- 历史趋势图。
- 报告历史。
- 用户反馈和付费意愿收集。
- 订阅支付。

### V2：半自动数据采集

- 接入旧手机或摄像头。
- 标记猫砂盆、饮水区、进食区。
- 自动识别区域出现次数和停留时间。
- 接入智能猫砂盆、喂食器、饮水机数据。

### V3：软硬件一体

- 猫砂盆摄像头。
- 压力传感垫。
- 饮水和进食传感器。
- 宠物医院问诊入口。
- 宠物保险和智能硬件厂商合作。

## 上传 GitHub 前注意

不要提交真实密钥和本地用户数据。建议确认以下文件未被提交：

```text
.env
data/
petsignal.db
server.out.log
server.err.log
__pycache__/
```

如果还没有 `.gitignore`，建议创建后再提交。
