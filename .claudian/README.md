# Claudian 配置指南

> **Obsidian AI Coding Agent** - 将 Claude Code 集成到你的 PARA vault

---

## ✅ 安装状态

- ✅ 插件文件已安装：`.obsidian/plugins/claudian/`
- ✅ Claude CLI 已配置：`/Users/rocalight/.npm-global/bin/claude`
- ✅ 系统提示词已创建：`.claudian/system-prompt.md`

---

## 🚀 启用步骤

### 1. 启用插件

1. 重启 Obsidian（如果正在运行）
2. 设置 → 社区插件 → 找到 "Claudian"
3. 点击启用开关

### 2. 验证配置

打开 Claudian 设置页面，确认：
- **Claude CLI Path**: 应自动检测为 `/Users/rocalight/.npm-global/bin/claude`
- **System Prompt**: 应自动加载 `.claudian/system-prompt.md`

如果自动检测失败：
- 设置 → Claudian → Advanced
- 手动填入 CLI 路径

---

## 🎯 核心功能

### 1. Inline Edit（内联编辑）
- 选中文本 → 按快捷键 → AI 直接编辑
- 支持 word-level diff 预览

### 2. @mention 系统
```
@文件名.md          # 引用 vault 中的文件
@01_PROJECTS/MCM/  # 引用整个目录
```

### 3. Slash Commands（斜杠命令）
```
/commit            # 提交 Git 更改
/simplify          # 优化代码
/review-pr         # 代码审查
```

### 4. Plan Mode（规划模式）
- 按 `Shift+Tab` 切换
- AI 先设计方案，再执行实现

### 5. Instruction Mode（指令模式）
```
#使用中文回复
#不要创建额外文件
#编译 LaTeX 文档
```

---

## 💡 使用场景示例

### 场景 1：编译 LaTeX 论文
```
@01_PROJECTS/MCM/论文撰写/中文版/mcm_paper_template_cn.tex
帮我编译这个论文，检查是否有错误
```

### 场景 2：整理项目文件
```
@01_PROJECTS/三角洲/
帮我整理这个项目的目录结构，归档不需要的文件
```

### 场景 3：代码调试
```
@01_PROJECTS/MCM/代码实现/battery_model.py
运行这个脚本，如果有错误帮我修复
```

### 场景 4：创建笔记
```
使用 @90_SYSTEM/Templates/Daily-Note-Template.md 
为今天创建日记
```

### 场景 5：搜索知识库
```
在整个 vault 中搜索关于"电池建模"的笔记
按 PARA 分类展示结果
```

---

## ⚙️ 系统提示词说明

系统提示词位于 `.claudian/system-prompt.md`，包含：

1. **PARA 架构理解**：完整的目录结构和语义
2. **技术栈配置**：LaTeX、Python、React、Git 子模块
3. **文件操作策略**：命名规范、创建原则、写入策略
4. **智能推荐场景**：常见任务的自动化处理
5. **安全边界**：禁止操作和需要确认的操作

### 自定义提示词

你可以编辑 `system-prompt.md` 来：
- 添加新的项目信息
- 修改文件操作规则
- 定义特定的工作流
- 调整 AI 的响应风格

---

## 🔧 高级配置

### 环境变量

如果需要配置代理或认证：
- 设置 → Claudian → Environment
- 添加自定义环境变量

### MCP Server 集成

Claudian 支持 Model Context Protocol 服务器：
- 可以连接外部工具和 API
- 扩展 AI 的能力边界

### 多标签管理

- 支持多个对话标签
- 可以 fork 对话历史
- 可以恢复之前的会话

---

## 📊 与 Claude Code CLI 的区别

| 特性 | Claude Code CLI | Claudian 插件 |
|------|----------------|--------------|
| 工作目录 | 任意目录 | Obsidian vault |
| 文件操作 | 系统文件 | Vault 文件 |
| 上下文 | 命令行 | Obsidian 笔记 |
| @mention | 支持 | 支持（vault 内） |
| 快捷键 | 无 | 支持 |
| 内联编辑 | 无 | 支持 |

---

## 🆘 常见问题

### Q1: 插件无法启动？
**A**: 
1. 检查 Claude CLI 是否安装：`claude --version`
2. 检查路径配置是否正确
3. 查看 Obsidian 控制台错误信息（Ctrl/Cmd + Shift + I）

### Q2: AI 不理解 PARA 架构？
**A**: 
1. 确认 `system-prompt.md` 已加载
2. 在对话中明确提到文件路径
3. 使用 @mention 引用具体文件

### Q3: 如何更新系统提示词？
**A**: 
1. 编辑 `.claudian/system-prompt.md`
2. 重启 Claudian 插件或重新加载 Obsidian
3. 新对话会自动使用更新后的提示词

### Q4: 性能问题？
**A**: 
- 避免一次性 @mention 大量文件
- 使用具体的文件路径而非整个目录
- 定期清理对话历史

---

## 📚 相关资源

- [Claudian GitHub](https://github.com/YishenTu/claudian)
- [Claude Code 文档](https://docs.anthropic.com/claude-code)
- [PARA 方法论](https://fortelabs.com/blog/para/)
- [Obsidian 官方文档](https://help.obsidian.md/)

---

## 🎉 开始使用

1. 启用 Claudian 插件
2. 打开任意笔记
3. 按快捷键打开 Claudian 对话框
4. 输入你的第一个指令：
   ```
   你好！请介绍一下这个 vault 的 PARA 架构
   ```

---

**版本**: 1.0  
**最后更新**: 2026-05-23  
**维护者**: rocalight
