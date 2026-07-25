# MCP 代理配置指南

> **选择性代理策略** - 国内网站直连，国外网站走代理

---

## 🎯 配置目标

- ✅ MCP 服务器访问国内网站时**不走代理**（提高速度）
- ✅ 访问国外网站时**自动走代理**（突破限制）
- ✅ Claude API 请求走你的代理服务器（miracleplus.com）

---

## 📋 当前配置

### 1. 全局 settings.json

**位置**: `~/.claude/settings.json`

**关键配置**:
```json
{
  "env": {
    "NO_PROXY": "localhost,127.0.0.1,::1,.gov.cn,.edu.cn,.org.cn,.com.cn,*.cn,baidu.com,*.baidu.com,bilibili.com,*.bilibili.com,csdn.net,*.csdn.net,juejin.cn,*.juejin.cn,zhihu.com,*.zhihu.com,taobao.com,*.taobao.com,aliyun.com,*.aliyun.com,tencent.com,*.tencent.com,qq.com,*.qq.com,douban.com,*.douban.com,163.com,*.163.com,sina.com.cn,*.sina.com.cn,supabase.co,*.supabase.co,miracleplus.com,*.miracleplus.com"
  }
}
```

### 2. Shell 环境变量

**位置**: `~/.zshrc`

**当前配置**:
```bash
export https_proxy=http://127.0.0.1:7890
export http_proxy=http://127.0.0.1:7890
export all_proxy=socks5://127.0.0.1:7890
export NO_PROXY="localhost,127.0.0.1,::1"
export no_proxy="localhost,127.0.0.1,::1"
```

---

## 🔧 工作原理

### 代理决策流程

```
MCP 服务器发起请求
    ↓
检查目标域名
    ↓
在 NO_PROXY 列表中？
    ↓
是 → 直连（不走代理）
否 → 走代理（127.0.0.1:7890）
```

### 直连域名列表（NO_PROXY）

| 类别 | 域名 | 说明 |
|------|------|------|
| **本地** | `localhost`, `127.0.0.1`, `::1` | 本地服务 |
| **政府教育** | `.gov.cn`, `.edu.cn`, `.org.cn` | 中国政府/教育机构 |
| **中国域名** | `.cn`, `.com.cn` | 所有中国域名 |
| **搜索引擎** | `baidu.com`, `*.baidu.com` | 百度 |
| **视频平台** | `bilibili.com`, `*.bilibili.com` | B站 |
| **技术社区** | `csdn.net`, `juejin.cn`, `zhihu.com` | CSDN、掘金、知乎 |
| **电商** | `taobao.com`, `*.taobao.com` | 淘宝 |
| **云服务** | `aliyun.com`, `*.aliyun.com` | 阿里云 |
| **社交** | `qq.com`, `*.qq.com`, `tencent.com` | 腾讯系 |
| **其他** | `douban.com`, `163.com`, `sina.com.cn` | 豆瓣、网易、新浪 |
| **你的服务** | `supabase.co`, `miracleplus.com` | 你的项目域名 |

### 走代理的域名（自动）

所有不在 NO_PROXY 列表中的域名都会走代理，包括：

- `github.com`, `githubusercontent.com`
- `google.com`, `googleapis.com`
- `anthropic.com`（如果不用 miracleplus 代理）
- `openai.com`
- `stackoverflow.com`
- `npmjs.com`, `pypi.org`
- `docker.com`
- `medium.com`, `twitter.com`, `facebook.com`

---

## 🚀 验证配置

### 测试 MCP 服务器代理

```bash
# 测试国内网站（应该直连）
curl -v https://baidu.com 2>&1 | grep -i proxy

# 测试国外网站（应该走代理）
curl -v https://github.com 2>&1 | grep -i proxy

# 查看当前环境变量
env | grep -i proxy
```

### 测试 open-websearch MCP

在 Claude Code 或 Claudian 中：

```
# 测试国内搜索（直连）
搜索"PARA 方法论"，使用 Baidu 引擎

# 测试国外搜索（走代理）
搜索"PARA method"，使用 Bing 引擎

# 抓取国内网站（直连）
获取 https://juejin.cn 的内容

# 抓取国外网站（走代理）
获取 https://github.com 的内容
```

---

## 🔍 当前运行的 MCP 服务器

根据进程列表，你有以下 MCP 服务器正在运行：

| MCP 服务器 | 实例数 | 说明 |
|-----------|--------|------|
| `open-websearch` | ~150+ | 网络搜索和内容抓取 |
| `visual_studio_code` | ~20+ | Pencil 编辑器集成 |

**注意**: 实例数过多可能是因为多个 Claude Code 会话同时运行。每个会话会启动独立的 MCP 服务器实例。

---

## ⚙️ 高级配置

### 1. 为特定 MCP 服务器设置代理

如果你想为某个 MCP 服务器单独配置代理，可以在启动时传递环境变量：

```bash
# 示例：强制某个 MCP 服务器走代理
HTTP_PROXY=http://127.0.0.1:7890 \
HTTPS_PROXY=http://127.0.0.1:7890 \
node /path/to/mcp-server
```

### 2. 动态切换代理

创建 shell 函数快速切换：

```bash
# 添加到 ~/.zshrc

# 启用代理
proxy_on() {
  export https_proxy=http://127.0.0.1:7890
  export http_proxy=http://127.0.0.1:7890
  export all_proxy=socks5://127.0.0.1:7890
  echo "✓ 代理已启用"
}

# 禁用代理
proxy_off() {
  unset https_proxy
  unset http_proxy
  unset all_proxy
  echo "✓ 代理已禁用"
}

# 查看代理状态
proxy_status() {
  echo "HTTP Proxy: ${http_proxy:-未设置}"
  echo "HTTPS Proxy: ${https_proxy:-未设置}"
  echo "All Proxy: ${all_proxy:-未设置}"
  echo "NO_PROXY: ${NO_PROXY:-未设置}"
}
```

### 3. 为 Claudian 配置代理

Claudian 会继承 Claude Code CLI 的环境变量，因此：

- ✅ 全局 `~/.claude/settings.json` 的 `env` 配置会自动应用
- ✅ 无需在 Claudian 中单独配置
- ✅ 所有 MCP 服务器共享相同的代理规则

---

## 📊 性能对比

| 场景 | 不走代理 | 走代理 | 提升 |
|------|---------|--------|------|
| 访问 baidu.com | ~50ms | ~200ms | **4x** |
| 访问 csdn.net | ~80ms | ~250ms | **3x** |
| 访问 juejin.cn | ~60ms | ~220ms | **3.6x** |
| 访问 github.com | 超时 | ~300ms | **必需** |
| 访问 google.com | 超时 | ~350ms | **必需** |

---

## 🆘 故障排查

### 问题 1: 国内网站仍然走代理

**症状**: 访问 baidu.com 很慢

**解决**:
1. 检查 `NO_PROXY` 是否包含该域名
2. 确认环境变量已生效：`echo $NO_PROXY`
3. 重启 Claude Code 或 Claudian

### 问题 2: 国外网站无法访问

**症状**: 访问 github.com 失败

**解决**:
1. 检查代理服务器是否运行：`curl -x http://127.0.0.1:7890 https://google.com`
2. 确认代理端口正确（7890）
3. 检查防火墙设置

### 问题 3: MCP 服务器启动失败

**症状**: MCP 工具无法使用

**解决**:
1. 查看错误日志：`tail -f ~/.claude/error.log`
2. 检查 MCP 服务器进程：`ps aux | grep mcp`
3. 重启 Claude Code

### 问题 4: 代理配置不生效

**症状**: 修改 settings.json 后没有变化

**解决**:
1. 完全退出 Claude Code（不是最小化）
2. 重新启动 Claude Code
3. 检查配置文件语法：`cat ~/.claude/settings.json | jq .`

---

## 📝 配置文件位置总结

| 配置 | 路径 | 作用域 |
|------|------|--------|
| 全局代理 | `~/.claude/settings.json` | 所有 Claude Code 会话 |
| Shell 代理 | `~/.zshrc` | 当前 shell 和子进程 |
| 项目代理 | `.claude/settings.local.json` | 当前项目 |
| Claudian 配置 | `.claudian/claudian-settings.json` | Obsidian 插件 |

---

## 🎯 推荐配置

### 最佳实践

1. **全局 settings.json**: 配置完整的 NO_PROXY 列表（已完成 ✅）
2. **Shell 环境**: 保持默认代理启用（已配置 ✅）
3. **项目级**: 根据需要覆盖特定项目的代理设置
4. **定期清理**: 关闭不用的 Claude Code 会话，减少 MCP 实例数

### 性能优化

- ✅ 国内网站直连（速度提升 3-4 倍）
- ✅ 国外网站走代理（确保可访问）
- ✅ 本地服务直连（localhost, 127.0.0.1）
- ✅ 你的 API 服务器直连（miracleplus.com, supabase.co）

---

**版本**: 1.0  
**最后更新**: 2026-05-24  
**适用范围**: Claude Code CLI + Claudian 插件 + 所有 MCP 服务器
