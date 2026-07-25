---
title: Claude-Code环境变量排查指南
date: '2025-11-24'
updated: '2025-11-24'
category: K3-工具平台与生态
tags:
- 教程
status: published
description: 【一句话总结】
---

【一句话总结】  
把 Claude Code 的“代理 / 自定义 Key”彻底关掉，只需两步：  
① 清掉一切 **环境变量**（`CLAUDE_API_KEY` / `ANTHROPIC_API_KEY` / `ANTHROPIC_BASE_URL` 等）；  
② 保证 **~/.claude/settings.json** 是合法 JSON 且不再硬编码代理。  

---

【可复用的完整排查清单】  
1. **看当前生效配置**  
   ```bash
   claude config list              # 文件层
   env | grep -iE 'claude|anthropic'  # 环境层
   ```
   若出现 “Overrides (via env)” 说明变量优先级最高 → 必清变量。

2. **清变量**  
   - 临时：`unset CLAUDE_API_KEY ANTHROPIC_API_KEY ANTHROPIC_BASE_URL`  
   - 永久：  
     ```bash
     nano ~/.zshrc   # 删掉或注释掉对应 export 行
     source ~/.zshrc
     # macOS 全局
     launchctl unsetenv CLAUDE_API_KEY
     launchctl unsetenv ANTHROPIC_BASE_URL
     ```

3. **修/删 settings.json**  
   路径固定：`~/.claude/settings.json`  
   合法模板（别漏逗号，别留尾空格）：
   ```json
   {
     "model": "sonnet",
     "env": {}
   }
   ```
   不想手写就直接删，让 Claude Code 下次启动自动生成：
   ```bash
   rm ~/.claude/settings.json
   ```

4. **验证**  
   重新运行 `claude`，欢迎界面里  
   - “Overrides (via env)” 整行消失  
   - 不再提示 “invalid settings file”  
   即表示配置全部回退到**文件层**，问题解决。

---

【速查表：优先级从高到低】  
1. 环境变量（`CLAUDE_*` / `ANTHROPIC_*`）  
2. `~/.claude/settings.json` 里的 `"env"` 字段  
3. `~/.claude/config.json` 里的 `"claudeApiKey"` / `"apiBaseUrl"`  
4. 内置默认值

以后只要记得：**环境变量 > settings.json > config.json**，想彻底关掉代理或自定义 Key，从顶层向下清即可。