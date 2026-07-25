---
title: Git Worktree并行开发实践
date: '2025-11-24'
updated: '2025-11-24'
category: K3-工具平台与生态
tags:
- JavaScript
- Python
- 业务
- 前端
- 后端
- 教程
- 编程
- 进阶
- 项目管理
status: published
description: '- 仓库主目录示例路径：/Users/rocalight/同步空间/opplc/openpenpal'
---

# **一、准备与约定**

- 仓库主目录示例路径：/Users/rocalight/同步空间/opplc/openpenpal
    
- 新建的并行目录统一放在仓库同级目录，便于管理与清理
    
- 每个 worktree 内各自安装依赖与启动服务，互不影响

```
cd /Users/rocalight/同步空间/opplc/openpenpal
```

# **二、标准用法清单**

## **1. 新建并检出到新分支**

```
# 新分支 feature-a, 检出到 ../project-feature-a 目录
git worktree add ../project-feature-a -b feature-a
```

## **2. 用已有分支创建并行目录**

```
# 已存在的 bugfix-123 分支, 检出到 ../project-bugfix
git worktree add ../project-bugfix bugfix-123
```

## **3. 在各自目录内运行 Claude Code**

```
cd ../project-feature-a
claude

# 另一个会话
cd ../project-bugfix
claude
```

建议每个 worktree 启动一个独立的 Claude 进程。这样能把上下文、索引与修改范围严格限定在该目录。

## **4. 列出与检查 worktree**

```
git worktree list
```

## **5. 完成后删除 worktree**

```
# 仅移除并行目录与绑定关系, 不自动删除 Git 分支
git worktree remove ../project-feature-a
```

如果还想连分支一起删：

```
git branch -D feature-a
```

# **三、每个 Worktree 的环境初始化**

进入新目录后，按技术栈初始化。常见示例如下。

## **JavaScript 或 TypeScript 项目**

```
# 推荐独立安装依赖, 避免并行会话锁冲突
npm ci || npm install
# 或者
pnpm install
# 或者
yarn install
```

建议在每个 worktree 使用不同端口，避免服务端口占用：

```
# 示例: Next.js 前端在 feature-a 用 3001, 在 bugfix 用 3002
PORT=3001 npm run dev
```

## **Python 项目**

```
# 独立虚拟环境
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## **其他依赖**

- 若需要本地数据库或缓存，尽量给每个 worktree 配置独立数据库名与端口
    
- 如果使用 Docker Compose，可以为每个工作目录复制一份 compose 文件并改端口映射

# **四、Claude Code 配置建议**

你之前使用了项目内 .claude/settings.json 的做法。并行会话时非常合适，因为每个 worktree 都会读取自己目录下的配置。

最小示例：

```
{
  "projectName": "openpenpal-feature-a",
  "include": ["src", "apps", "packages", "services"],
  "exclude": ["node_modules", ".git", "dist", "build"],
  "indexLargeRepos": true
}
```

复制到另一个 worktree 时改个 projectName，便于区分搜索索引和对话上下文。

# **五、目录与依赖的隔离策略**

- 每个 worktree 都有独立的工作副本与 node_modules，避免并行安装时的锁冲突与缓存污染
    
- 如果磁盘压力较大，且你使用 pnpm，可以考虑复用全局内容寻址存储，仍然保持各目录有自己的 node_modules 软链接结构
    
- 不建议把依赖目录设置为共享物理目录，这在并行安装与编译时容易出现难以排查的问题

# **六、端口与进程的并行管理**

- Web 服务端口：为每个 worktree 指定不同的 PORT
    
- 后端服务端口：在每个 worktree 的 .env 中分配不同端口
    
- WebSocket 端口与 Redis 等中间件端口同理
    
- 建议在仓库根目录提供一个示例 .env.example，每个 worktree 复制为 .env 并按需修改

# **七、常见问题与处理**

## **1. 报错：某分支已在某目录检出**

```
fatal: '<branch>' is already checked out at '<path>'
```

说明该分支已经被某个 worktree 使用。解决方案二选一：

- 进入对应路径继续开发
    
- 移除旧的 worktree，再在目标路径重新添加

```
git worktree remove <旧路径>
git worktree add <新路径> <分支名>
```

## **2. 想把刚创建的 Worktree 删掉**

```
git worktree remove ../project-feature-a
# 如需连同分支一起删除
git branch -D feature-a
```

## **3. Worktree 目录中有未提交改动**

git worktree remove 会拒绝移除。先提交或丢弃改动：

```
git add -A && git commit -m "WIP"
# 或者
git restore --staged . && git checkout -- .
```

再执行移除。

## **4. 依赖安装冲突或锁文件占用**

并行安装时避免在同一目录装包。若遇到锁占用，逐一进入各 worktree 单独执行安装。

## **5. 索引或搜索范围不准**

检查各 worktree 的 .claude/settings.json 的 include 与 exclude 列表，确保不索引 .git 与大型构建产物。

# **八、便捷脚本与别名**

可以在 shell 中加两个别名，快速新建与移除。

```
# 新建：使用分支名与目录名同名
wtnew () { \
  local name="$1"; \
  [ -z "$name" ] && echo "用法: wtnew <name>" && return 1; \
  git worktree add "../$name" -b "$name"; \
  echo "已创建 ../$name"; \
}

# 移除：按目录名移除 worktree 并可选删除同名分支
wtrm () { \
  local name="$1"; \
  [ -z "$name" ] && echo "用法: wtrm <name>" && return 1; \
  git worktree remove "../$name" && echo "已移除 ../$name"; \
  read -p "是否删除分支 $name? [y/N] " ans; \
  if [[ "$ans" == "y" || "$ans" == "Y" ]]; then git branch -D "$name"; fi; \
}
```

使用示例：

```
wtnew project-feature-a
cd ../project-feature-a
claude
```

# **九、推荐的协作流**

1. 为每个并行任务创建独立 worktree，命名含模块与目的，示例：feature-courier-map，bugfix-ws-auth
    
2. 在对应 worktree 内独立提交与推送
    
3. 完成后发起 Pull Request
    
4. 合并后移除 worktree，并视情况删除分支

# **十、快速核对清单**

- 新任务，先 git worktree add ../task-name -b task-name
    
- 进入目录，复制 .env 并改端口
    
- 安装依赖
    
- 运行 claude 与服务进程
    
- 提交并推送
    
- 任务完成，git worktree remove ../task-name，可选删除分支
