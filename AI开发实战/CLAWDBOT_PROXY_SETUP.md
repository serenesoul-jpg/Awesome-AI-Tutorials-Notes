# Clawdbot 代理 API 配置指南

本文档说明如何配置 Clawdbot 使用 MiraclePlus OpenAI 兼容代理服务。

## 前置条件

- Node.js >= 22
- 已安装 clawdbot: `npm install -g clawdbot@latest`
- MiraclePlus API Key（格式：`sk-xxx`）

## 配置步骤

### 1. 设置代理 Base URL

Clawdbot 默认使用 Anthropic 官方 API。要使用 MiraclePlus 代理，需要修改 `baseUrl`：

```bash
clawdbot config set models.providers.anthropic --json '{"baseUrl":"https://openai-proxy.miracleplus.com","models":[]}'
```

**注意**：不要在 URL 末尾添加 `/v1`，clawdbot 会自动拼接。

### 2. 设置 API Key

#### 方法一：环境变量（推荐）

```bash
# Windows PowerShell
$env:ANTHROPIC_API_KEY = "sk-your-api-key"

# Windows CMD
set ANTHROPIC_API_KEY=sk-your-api-key

# Linux/macOS
export ANTHROPIC_API_KEY="sk-your-api-key"
```

永久设置（Windows）：
```bash
setx ANTHROPIC_API_KEY "sk-your-api-key"
```

#### 方法二：交互式配置

```bash
clawdbot models auth paste-token --provider anthropic
# 然后粘贴你的 API Key
```

#### 方法三：直接编辑配置文件

编辑 `~/.clawdbot/agents/main/agent/auth-profiles.json`：

```json
{
  "version": 1,
  "profiles": {
    "anthropic:manual": {
      "type": "api-key",
      "provider": "anthropic",
      "apiKey": "sk-your-api-key"
    }
  }
}
```

### 3. 启动 Gateway

```bash
clawdbot gateway --port 18789
```

### 4. 验证配置

```bash
# 检查模型状态
clawdbot models status

# 检查整体状态
clawdbot status
```

## 配置文件位置

| 文件 | 路径 | 说明 |
|------|------|------|
| 主配置 | `~/.clawdbot/clawdbot.json` | Gateway、模型提供商配置 |
| 认证配置 | `~/.clawdbot/agents/main/agent/auth-profiles.json` | API Key 存储 |
| 日志 | `/tmp/clawdbot/clawdbot-YYYY-MM-DD.log` | 运行日志 |

## 配置示例

### clawdbot.json 关键配置

```json
{
  "models": {
    "providers": {
      "anthropic": {
        "baseUrl": "https://openai-proxy.miracleplus.com",
        "models": []
      }
    }
  },
  "gateway": {
    "mode": "local"
  }
}
```

## 使用方法

### 命令行

```bash
# 发送消息给 agent
clawdbot agent --agent main --message "你好"

# 高级思考模式
clawdbot agent --agent main --message "分析这段代码" --thinking high
```

### Web UI

启动 Gateway 后访问：
- Dashboard: http://127.0.0.1:18789/
- Canvas UI: http://127.0.0.1:18789/__clawdbot__/canvas/

## 常用命令

```bash
# 启动 Gateway
clawdbot gateway --port 18789

# 停止 Gateway（需要手动终止进程）
taskkill //F //PID <pid>  # Windows
kill <pid>                 # Linux/macOS

# 查看状态
clawdbot status

# 诊断问题
clawdbot doctor

# 查看模型配置
clawdbot models status

# 查看所有可用模型
clawdbot models list --all
```

## 故障排查

### 错误：HTTP 401 authentication_error

**原因**：API Key 无效或未配置

**解决**：
1. 检查环境变量 `ANTHROPIC_API_KEY` 是否设置
2. 检查 `auth-profiles.json` 中的 API Key 是否正确

### 错误：HTTP 403 pre_consume_token_quota_failed

**原因**：API Key 额度不足

**解决**：联系 MiraclePlus 管理员充值或获取新的 API Key

### 错误：HTTP 404 Invalid URL (POST /v1/v1/messages)

**原因**：baseUrl 配置错误，包含了多余的 `/v1`

**解决**：
```bash
clawdbot config set models.providers.anthropic --json '{"baseUrl":"https://openai-proxy.miracleplus.com","models":[]}'
```

### Gateway 无法启动：端口被占用

**解决**：
```bash
# 查找占用端口的进程
netstat -ano | findstr "18789"

# 终止进程
taskkill //F //PID <pid>
```

### 终端窗口不断弹出

**原因**：后台任务或自动重启机制

**解决**：
1. 终止所有 node.exe 进程
2. 重新启动单个 Gateway 实例

## 支持的模型

通过 MiraclePlus 代理可使用以下模型：

| 模型 | 说明 |
|------|------|
| `claude-opus-4-5` | Claude Opus 4.5，最强推理 |
| `claude-sonnet-4-5-20250929` | Claude Sonnet 4.5，平衡性能 |
| `claude-haiku-4-5-20251001` | Claude Haiku 4.5，快速响应 |
| `google/gemini-3-flash-preview` | Gemini 3 Flash 预览版 |
| `gpt-4o` | GPT-4 Optimized |

完整模型列表请参考 [PROXY_USAGE.md](./PROXY_USAGE.md)。

## 相关文档

- [MiraclePlus 代理使用文档](./PROXY_USAGE.md)
- [Clawdbot 官方文档](https://docs.clawd.bot/)
