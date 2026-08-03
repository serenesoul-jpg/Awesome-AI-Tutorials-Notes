#!/usr/bin/env python3
"""Local dashboard for reviewing and publishing selected Git changes.

Run from the repository root:

    python tools/git_publish_dashboard.py

The tool starts a local-only web UI at http://127.0.0.1:8765.
"""

from __future__ import annotations

import argparse
import html
import json
import mimetypes
import os
import posixpath
import re
import subprocess
import sys
import time
import webbrowser
from dataclasses import dataclass
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse


REPO_ROOT = Path(__file__).resolve().parents[1]
MAX_PREVIEW_BYTES = 220_000


@dataclass
class GitResult:
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


def run_git(args: list[str], check: bool = False) -> GitResult:
    process = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    result = GitResult(process.returncode, process.stdout, process.stderr)
    if check and not result.ok:
        raise RuntimeError(result.stderr or result.stdout or f"git {' '.join(args)} failed")
    return result


def json_response(handler: BaseHTTPRequestHandler, payload: dict[str, Any], status: int = 200) -> None:
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def text_response(handler: BaseHTTPRequestHandler, body: str, content_type: str = "text/html") -> None:
    data = body.encode("utf-8")
    handler.send_response(HTTPStatus.OK)
    handler.send_header("Content-Type", f"{content_type}; charset=utf-8")
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


def read_json_body(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0:
        return {}
    raw = handler.rfile.read(length)
    return json.loads(raw.decode("utf-8"))


def validate_path(path: str) -> str:
    if not isinstance(path, str) or not path.strip():
        raise ValueError("Invalid empty path.")
    if "\x00" in path:
        raise ValueError("Invalid path containing NUL byte.")
    normalized = posixpath.normpath(path.replace("\\", "/"))
    if normalized == "." or normalized.startswith("../") or posixpath.isabs(normalized):
        raise ValueError(f"Path escapes the repository: {path}")
    resolved = (REPO_ROOT / normalized).resolve()
    try:
        resolved.relative_to(REPO_ROOT.resolve())
    except ValueError as exc:
        raise ValueError(f"Path escapes the repository: {path}") from exc
    return normalized


def validate_paths(paths: Any) -> list[str]:
    if not isinstance(paths, list) or not paths:
        raise ValueError("Please select at least one file.")
    return [validate_path(path) for path in paths]


def split_z(output: str) -> list[str]:
    return [item for item in output.split("\x00") if item]


def get_staged_paths() -> set[str]:
    result = run_git(["diff", "--cached", "--name-only", "-z"])
    if not result.ok:
        return set()
    return {validate_path(path) for path in split_z(result.stdout)}


def get_tracked_paths(paths: list[str]) -> set[str]:
    result = run_git(["ls-files", "-z", "--", *paths])
    if not result.ok:
        return set()
    return {validate_path(path) for path in split_z(result.stdout)}


def exclude_pattern_for(path: str) -> str:
    full_path = REPO_ROOT / path
    if full_path.exists() and full_path.is_dir() and not path.endswith("/"):
        return f"{path}/"
    return path


def append_local_excludes(paths: list[str]) -> list[str]:
    exclude_path = REPO_ROOT / ".git" / "info" / "exclude"
    existing = ""
    if exclude_path.exists():
        existing = exclude_path.read_text(encoding="utf-8", errors="replace")
    existing_lines = {line.strip() for line in existing.splitlines() if line.strip() and not line.startswith("#")}

    added = []
    for path in paths:
        pattern = exclude_pattern_for(path)
        if pattern not in existing_lines:
            added.append(pattern)
            existing_lines.add(pattern)

    if added:
        prefix = "" if existing.endswith(("\n", "\r")) or not existing else "\n"
        block = "\n".join(added) + "\n"
        exclude_path.write_text(existing + prefix + block, encoding="utf-8")
    return added


def classify_status(x: str, y: str) -> tuple[str, str]:
    code = f"{x}{y}"
    if code == "??":
        return "untracked", "未跟踪"
    if "U" in code or code in {"AA", "DD"}:
        return "conflicted", "冲突"
    if "D" in code:
        return "deleted", "删除"
    if "R" in code:
        return "renamed", "重命名"
    if "A" in code:
        return "added", "新增"
    if "M" in code:
        return "modified", "修改"
    return "changed", "变更"


def file_metadata(path: str) -> dict[str, Any]:
    full_path = REPO_ROOT / path
    exists = full_path.exists()
    is_dir = full_path.is_dir() if exists else False
    size = 0
    mtime = None
    mime = mimetypes.guess_type(path)[0] or ""
    if exists:
        try:
            stat = full_path.stat()
            size = stat.st_size if full_path.is_file() else 0
            mtime = stat.st_mtime
        except OSError:
            pass
    return {
        "exists": exists,
        "isDir": is_dir,
        "size": size,
        "sizeLabel": human_size(size),
        "mtime": mtime,
        "date": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d") if mtime else "",
        "time": datetime.fromtimestamp(mtime).strftime("%H:%M") if mtime else "",
        "mime": mime,
    }


def human_size(size: int) -> str:
    units = ["B", "KB", "MB", "GB"]
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"


def current_branch() -> str:
    result = run_git(["branch", "--show-current"])
    return result.stdout.strip() if result.ok else ""


def remote_summary() -> dict[str, str]:
    branch = current_branch()
    upstream = ""
    ahead_behind = ""
    if branch:
        upstream_result = run_git(["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"])
        if upstream_result.ok:
            upstream = upstream_result.stdout.strip()
            count_result = run_git(["rev-list", "--left-right", "--count", f"{upstream}...HEAD"])
            if count_result.ok:
                parts = count_result.stdout.strip().split()
                if len(parts) == 2:
                    ahead_behind = f"落后 {parts[0]} / 领先 {parts[1]}"
    head = run_git(["log", "-1", "--pretty=%h %s"])
    return {
        "branch": branch,
        "upstream": upstream,
        "aheadBehind": ahead_behind,
        "head": head.stdout.strip() if head.ok else "",
    }


def git_status() -> dict[str, Any]:
    result = run_git(["status", "--porcelain=v1", "--untracked-files=all", "-z"])
    if not result.ok:
        return {"ok": False, "error": result.stderr or result.stdout}

    records = []
    items = split_z(result.stdout)
    index = 0
    while index < len(items):
        item = items[index]
        if len(item) < 4:
            index += 1
            continue
        x, y = item[0], item[1]
        path = validate_path(item[3:])
        original_path = ""
        if x in {"R", "C"} or y in {"R", "C"}:
            index += 1
            if index < len(items):
                original_path = validate_path(items[index])
        kind, label = classify_status(x, y)
        meta = file_metadata(path)
        records.append(
            {
                "path": path,
                "originalPath": original_path,
                "x": x,
                "y": y,
                "status": f"{x}{y}",
                "kind": kind,
                "label": label,
                "staged": x != " " and x != "?",
                "unstaged": y != " " and y != "?",
                **meta,
            }
        )
        index += 1

    records.sort(key=lambda row: (row.get("mtime") or 0, row["path"]), reverse=True)
    ignored_hint = run_git(["status", "--ignored", "--short"])
    return {
        "ok": True,
        "repoRoot": str(REPO_ROOT),
        "remote": remote_summary(),
        "items": records,
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ignoredVisible": ignored_hint.ok and "!!" in ignored_hint.stdout,
    }


def git_history() -> dict[str, Any]:
    result = run_git(
        [
            "log",
            "--all",
            "--date=iso-strict",
            "--pretty=format:%H%x00%h%x00%an%x00%aI%x00%s%x00%D%x1e",
        ]
    )
    if not result.ok:
        return {"ok": False, "error": result.stderr or result.stdout}

    refs_result = run_git(
        ["for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes"]
    )
    refs = [ref for ref in refs_result.stdout.splitlines() if ref] if refs_result.ok else []
    branch_membership: dict[str, list[str]] = {}
    for ref in refs:
        ref_result = run_git(["rev-list", ref])
        if not ref_result.ok:
            continue
        for commit_hash in ref_result.stdout.splitlines():
            branch_membership.setdefault(commit_hash, []).append(ref)

    commits = []
    for raw_record in result.stdout.split("\x1e"):
        fields = raw_record.strip("\r\n").split("\x00")
        if len(fields) < 6 or not fields[0]:
            continue
        commit_hash, short_hash, author, authored_at, subject, decorations = fields[:6]
        files_result = run_git(
            ["diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "-z", commit_hash]
        )
        paths = []
        if files_result.ok:
            paths = sorted(
                {validate_path(path) for path in split_z(files_result.stdout) if path}
            )
        refs_for_commit = branch_membership.get(commit_hash, [])
        if not refs_for_commit and decorations:
            refs_for_commit = [part.strip() for part in decorations.split(",") if part.strip()]
        try:
            committed_at = datetime.fromisoformat(authored_at).timestamp()
        except ValueError:
            committed_at = 0
        commits.append(
            {
                "hash": commit_hash,
                "shortHash": short_hash,
                "author": author,
                "subject": subject,
                "decorations": decorations,
                "branches": refs_for_commit,
                "paths": paths,
                "date": authored_at[:10],
                "time": authored_at[11:16],
                "mtime": committed_at,
            }
        )

    return {
        "ok": True,
        "items": commits,
        "branches": refs,
        "count": len(commits),
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def git_tracked_files() -> dict[str, Any]:
    result = run_git(["ls-files", "-z"])
    if not result.ok:
        return {"ok": False, "error": result.stderr or result.stdout}
    paths = [validate_path(p) for p in split_z(result.stdout) if p]
    records = []
    for path in paths:
        meta = file_metadata(path)
        records.append({"path": path, **meta})
    records.sort(key=lambda row: (row.get("mtime") or 0, row["path"]), reverse=True)
    return {"ok": True, "items": records, "count": len(records)}


def validate_commit_hash(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-fA-F]{4,64}", value):
        raise ValueError("Invalid commit hash.")
    result = run_git(["rev-parse", "--verify", f"{value}^{{commit}}"])
    if not result.ok:
        raise ValueError("Commit not found in this repository.")
    return result.stdout.strip()


def preview_commit(commit_hash: str) -> dict[str, Any]:
    commit_hash = validate_commit_hash(commit_hash)
    result = run_git(["show", "--no-ext-diff", "--no-textconv", "--format=fuller", "--stat", "--patch", commit_hash])
    if not result.ok:
        result = run_git(["show", "--no-ext-diff", "--no-textconv", "--format=fuller", "--stat", commit_hash])
    if not result.ok:
        return {"ok": False, "error": result.stderr or result.stdout}
    content = result.stdout
    if len(content) > MAX_PREVIEW_BYTES:
        content = content[:MAX_PREVIEW_BYTES] + "\n\n... 预览已截断 ..."
    return {"ok": True, "hash": commit_hash, "mode": "commit", "content": content}

def preview_diff(path: str) -> dict[str, Any]:
    path = validate_path(path)
    full_path = REPO_ROOT / path
    normal = run_git(["diff", "--", path])
    cached = run_git(["diff", "--cached", "--", path])
    content = ""
    mode = "diff"
    if normal.stdout or cached.stdout:
        content = (cached.stdout + ("\n" if cached.stdout and normal.stdout else "") + normal.stdout).strip()
    elif full_path.exists() and full_path.is_file():
        size = full_path.stat().st_size
        if size > MAX_PREVIEW_BYTES:
            mode = "large"
            content = f"文件较大（{human_size(size)}），未直接预览。"
        else:
            raw = full_path.read_bytes()
            if b"\x00" in raw[:4096]:
                mode = "binary"
                content = f"二进制文件（{human_size(size)}），未直接预览。"
            else:
                mode = "file"
                content = raw.decode("utf-8", errors="replace")
    else:
        mode = "missing"
        content = "文件不存在，可能是删除项或路径已移动。"
    if len(content) > MAX_PREVIEW_BYTES:
        content = content[:MAX_PREVIEW_BYTES] + "\n\n... 预览已截断 ..."
    return {"ok": True, "path": path, "mode": mode, "content": content}


def git_add(paths: list[str]) -> GitResult:
    return run_git(["add", "--", *paths])


def git_unstage(paths: list[str]) -> GitResult:
    return run_git(["restore", "--staged", "--", *paths])


def git_commit(paths: list[str], message: str, push: bool) -> dict[str, Any]:
    message = message.strip()
    if not message:
        raise ValueError("Please enter a commit message.")
    add_result = git_add(paths)
    if not add_result.ok:
        # "Make private local" stages a deletion via git rm --cached and
        # then adds the path to .git/info/exclude, so git add refuses it
        # as ignored. If every selected path is already staged, skip
        # re-adding and commit the staged changes (e.g. the deletion).
        if not set(paths).issubset(get_staged_paths()):
            return {"ok": False, "error": add_result.stderr or add_result.stdout}

    staged = get_staged_paths()
    selected = set(paths)
    extra = sorted(staged - selected)
    if extra:
        return {
            "ok": False,
            "error": "暂存区里还有未勾选的文件。为了避免误提交，请先取消暂存，或把它们也勾选上。",
            "extraStaged": extra,
        }
    if not staged:
        return {"ok": False, "error": "没有可提交的暂存变更。"}

    commit_result = run_git(["commit", "-m", message])
    if not commit_result.ok:
        return {"ok": False, "error": commit_result.stderr or commit_result.stdout}

    payload = {"ok": True, "commit": commit_result.stdout.strip(), "pushed": False, "pushOutput": ""}
    if push:
        push_result = git_push()
        payload["pushed"] = push_result.ok
        payload["pushOutput"] = (push_result.stdout + push_result.stderr).strip()
        if not push_result.ok:
            payload["ok"] = False
            payload["error"] = payload["pushOutput"] or "Push failed."
    return payload


def git_make_private_local(paths: list[str]) -> dict[str, Any]:
    tracked = get_tracked_paths(paths)
    selected = set(paths)
    untracked = sorted(selected - tracked)
    if untracked:
        return {
            "ok": False,
            "error": "只能将已经被 Git 跟踪的文件转为本地私有。未跟踪文件本来就没有进入 Git，请直接保持不勾选或加入本地忽略。",
            "untracked": untracked,
        }

    if not tracked:
        return {"ok": False, "error": "没有找到已跟踪的选中文件。"}

    added_excludes = append_local_excludes(sorted(selected))
    rm_result = run_git(["rm", "--cached", "-r", "-f", "--", *paths])
    if not rm_result.ok:
        return {"ok": False, "error": rm_result.stderr or rm_result.stdout, "excludeAdded": added_excludes}

    return {
        "ok": True,
        "output": rm_result.stdout.strip(),
        "excludeAdded": added_excludes,
        "message": "已保留本地文件并停止 Git 跟踪。现在需要提交并推送这个删除变更，GitHub 当前分支才会移除这些文件。注意：已 push 过的历史提交里仍然保留旧内容；敏感信息需要单独重写历史。",
    }

def git_ignore_untracked(paths: list[str]) -> dict[str, Any]:
    """Add selected untracked paths to .git/info/exclude so they stay local-only."""
    tracked = get_tracked_paths(paths)
    untracked = sorted(set(paths) - tracked)
    if not untracked:
        return {
            "ok": False,
            "error": "没有可忽略的未跟踪文件。已跟踪文件请使用「转为本地私有」。",
            "tracked": sorted(tracked),
        }
    added = append_local_excludes(untracked)
    skipped = sorted(tracked) if tracked else []
    note = f" 跳过 {len(skipped)} 个已跟踪文件。" if skipped else ""
    return {
        "ok": True,
        "output": f"已将 {len(added)} 个未跟踪路径加入本地忽略（.git/info/exclude）。{note}",
        "added": added,
        "skipped": skipped,
    }


def git_push() -> GitResult:
    branch = current_branch()
    if not branch:
        return GitResult(1, "", "当前不在命名分支上，无法推送。")
    return run_git(["push", "origin", branch])


class DashboardHandler(BaseHTTPRequestHandler):
    server_version = "GitPublishDashboard/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("[%s] %s\n" % (datetime.now().strftime("%H:%M:%S"), fmt % args))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/":
                text_response(self, DASHBOARD_HTML)
            elif parsed.path == "/api/status":
                json_response(self, git_status())
            elif parsed.path == "/api/diff":
                path = parse_qs(parsed.query).get("path", [""])[0]
                json_response(self, preview_diff(path))
            elif parsed.path == "/api/history":
                json_response(self, git_history())
            elif parsed.path == "/api/commit-detail":
                commit_hash = parse_qs(parsed.query).get("hash", [""])[0]
                json_response(self, preview_commit(commit_hash))
            elif parsed.path == "/api/tracked-files":
                json_response(self, git_tracked_files())
            else:
                json_response(self, {"ok": False, "error": "Not found"}, 404)
        except Exception as exc:  # noqa: BLE001 - return errors to local UI
            json_response(self, {"ok": False, "error": str(exc)}, 500)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = read_json_body(self)
            if parsed.path == "/api/stage":
                paths = validate_paths(body.get("paths"))
                result = git_add(paths)
                json_response(self, {"ok": result.ok, "output": result.stdout, "error": result.stderr})
            elif parsed.path == "/api/unstage":
                paths = validate_paths(body.get("paths"))
                result = git_unstage(paths)
                json_response(self, {"ok": result.ok, "output": result.stdout, "error": result.stderr})
            elif parsed.path == "/api/commit":
                paths = validate_paths(body.get("paths"))
                message = str(body.get("message", ""))
                push = bool(body.get("push"))
                json_response(self, git_commit(paths, message, push))
            elif parsed.path == "/api/private-local":
                paths = validate_paths(body.get("paths"))
                json_response(self, git_make_private_local(paths))
            elif parsed.path == "/api/ignore":
                paths = validate_paths(body.get("paths"))
                json_response(self, git_ignore_untracked(paths))
            elif parsed.path == "/api/push":
                result = git_push()
                json_response(self, {"ok": result.ok, "output": result.stdout, "error": result.stderr})
            else:
                json_response(self, {"ok": False, "error": "Not found"}, 404)
        except Exception as exc:  # noqa: BLE001 - return errors to local UI
            json_response(self, {"ok": False, "error": str(exc)}, 500)


DASHBOARD_HTML = r"""
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>知识库发布台</title>
  <style>
    :root {
      color-scheme: light dark;
      --bg: light-dark(#f4f6f1, #111417);
      --panel: light-dark(#fbfbf7, #181b1f);
      --panel-2: light-dark(#eef2eb, #20242a);
      --panel-3: light-dark(#fffaf0, #24221b);
      --text: light-dark(#202424, #eef1ee);
      --muted: light-dark(#69716d, #9ea8a3);
      --line: light-dark(#d8ded2, #343b38);
      --line-strong: light-dark(#b9c5b5, #4a5450);
      --accent: light-dark(#286f66, #64c3b4);
      --accent-strong: light-dark(#174d47, #8bd9cf);
      --primary-text: light-dark(#ffffff, #0b1716);
      --danger: light-dark(#a43f37, #ff9a8f);
      --ok: light-dark(#287a4d, #7ccc9a);
      --warn: light-dark(#9b6415, #f0ba64);
      --violet: light-dark(#62517c, #b9a7db);
      --shadow: light-dark(0 18px 48px rgba(54, 68, 55, .12), 0 18px 48px rgba(0, 0, 0, .28));
      --mono: "Cascadia Mono", "JetBrains Mono", ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace;
      font-family: Inter, "Segoe UI", "Microsoft YaHei", system-ui, sans-serif;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-width: 320px;
      background: var(--bg);
      color: var(--text);
    }
    header {
      position: sticky;
      top: 0;
      z-index: 5;
      background: color-mix(in srgb, var(--bg) 90%, transparent);
      backdrop-filter: blur(18px);
      border-bottom: 1px solid color-mix(in srgb, var(--line) 82%, transparent);
    }
    .topbar {
      max-width: 1480px;
      margin: 0 auto;
      padding: 14px 20px;
      display: grid;
      grid-template-columns: minmax(260px, 1fr) auto auto;
      gap: 14px;
      align-items: center;
    }
    .brand {
      min-width: 0;
      display: grid;
      gap: 4px;
    }
    .eyebrow {
      color: var(--accent);
      font-family: var(--mono);
      font-size: 11px;
      letter-spacing: .08em;
      text-transform: uppercase;
    }
    h1 {
      margin: 0;
      font-size: 22px;
      font-weight: 680;
      letter-spacing: 0;
    }
    .sub {
      color: var(--muted);
      font-family: var(--mono);
      font-size: 12px;
      word-break: break-all;
    }
    .top-metrics, .actions, .filters {
      display: flex;
      gap: 8px;
      align-items: center;
      flex-wrap: wrap;
    }
    .top-metrics {
      justify-content: flex-end;
    }
    .metric {
      min-width: 112px;
      padding: 8px 10px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: color-mix(in srgb, var(--panel) 72%, transparent);
    }
    .metric-label {
      display: block;
      color: var(--muted);
      font-size: 11px;
      line-height: 1.2;
    }
    .metric-value {
      display: block;
      margin-top: 3px;
      font-family: var(--mono);
      font-size: 13px;
      color: var(--text);
      white-space: nowrap;
    }
    main {
      max-width: 1480px;
      margin: 0 auto;
      padding: 20px;
    }
    .view {
      display: grid;
      grid-template-columns: minmax(430px, 1fr) minmax(390px, .88fr);
      gap: 16px;
    }
    .viewnav {
      max-width: 1480px;
      margin: 0 auto;
      padding: 12px 20px 0;
    }
    .seg-group {
      display: inline-flex;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      background: var(--panel);
    }
    .seg {
      padding: 8px 18px;
      border: none;
      background: transparent;
      color: var(--muted);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      border-radius: 0;
      min-height: 36px;
      transition: background .12s ease, color .12s ease;
    }
    .seg + .seg {
      border-left: 1px solid var(--line);
    }
    .seg:hover {
      background: color-mix(in srgb, var(--accent) 8%, transparent);
      color: var(--text);
    }
    .seg.active {
      background: var(--accent);
      color: var(--primary-text);
    }
    .commit-hash {
      font-family: var(--mono);
      font-size: 12px;
      color: var(--accent-strong);
    }
    .branch-tag {
      display: inline-block;
      font-family: var(--mono);
      font-size: 10px;
      padding: 2px 6px;
      border-radius: 4px;
      background: color-mix(in srgb, var(--violet) 14%, var(--panel));
      color: var(--violet);
      border: 1px solid color-mix(in srgb, var(--violet) 28%, var(--line));
      margin: 1px 2px 1px 0;
      white-space: nowrap;
    }
    .branch-tag.head {
      background: color-mix(in srgb, var(--accent) 14%, var(--panel));
      color: var(--accent-strong);
      border-color: color-mix(in srgb, var(--accent) 28%, var(--line));
    }
    .subject {
      word-break: break-word;
      line-height: 1.4;
    }
    .file-count {
      font-family: var(--mono);
      font-size: 12px;
      color: var(--muted);
      text-align: right;
      white-space: nowrap;
    }
    table.history-table td:first-child,
    table.history-table th:first-child {
      width: auto;
      text-align: left;
    }
    .panel {
      min-width: 0;
      overflow: hidden;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
    }
    .panel-head {
      padding: 13px 14px;
      border-bottom: 1px solid var(--line);
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      background: color-mix(in srgb, var(--panel-2) 48%, transparent);
    }
    .panel-title {
      display: grid;
      gap: 2px;
      min-width: 170px;
    }
    .panel-title strong {
      font-size: 14px;
      font-weight: 650;
    }
    .panel-title span {
      color: var(--muted);
      font-size: 12px;
    }
    .pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 1px solid var(--line);
      background: var(--panel);
      color: var(--muted);
      padding: 5px 9px;
      border-radius: 999px;
      font-family: var(--mono);
      font-size: 11px;
      white-space: nowrap;
    }
    button, select, input {
      font: inherit;
    }
    button, select, .search, .commit-row input[type="text"] {
      border: 1px solid var(--line);
      background: var(--panel);
      color: var(--text);
      border-radius: 7px;
      padding: 8px 10px;
    }
    button {
      min-height: 36px;
      cursor: pointer;
      display: inline-flex;
      gap: 6px;
      align-items: center;
      justify-content: center;
      transition: transform .12s ease, border-color .12s ease, background .12s ease;
    }
    button:hover {
      border-color: color-mix(in srgb, var(--accent) 55%, var(--line));
      background: color-mix(in srgb, var(--accent) 8%, var(--panel));
    }
    button:active {
      transform: translateY(1px);
    }
    button.primary {
      background: var(--accent);
      border-color: var(--accent);
      color: var(--primary-text);
    }
    button.primary:hover {
      background: var(--accent-strong);
      border-color: var(--accent-strong);
    }
    button.secondary {
      color: var(--accent-strong);
    }
    button.danger {
      color: var(--danger);
    }
    button:disabled {
      cursor: not-allowed;
      opacity: .55;
      transform: none;
    }
    .search {
      width: min(100%, 310px);
    }
    .table-wrap {
      overflow-x: auto;
      max-height: calc(100vh - 178px);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    th, td {
      padding: 9px 10px;
      border-bottom: 1px solid var(--line);
      vertical-align: middle;
      text-align: left;
    }
    th {
      color: var(--muted);
      font-weight: 500;
      background: color-mix(in srgb, var(--panel-2) 80%, var(--panel));
      position: sticky;
      top: 0;
      z-index: 2;
      font-size: 12px;
    }
    td:first-child, th:first-child {
      width: 42px;
      text-align: center;
    }
    tr {
      cursor: pointer;
    }
    tr:hover td {
      background: color-mix(in srgb, var(--panel-2) 55%, transparent);
    }
    tr.selected td {
      background: color-mix(in srgb, var(--accent) 12%, var(--panel));
    }
    td.file-cell {
      border-left: 3px solid transparent;
    }
    tr.row-untracked td.file-cell {
      border-left-color: var(--ok);
      border-left-style: dashed;
    }
    tr.row-added td.file-cell {
      border-left-color: var(--ok);
    }
    tr.row-modified td.file-cell {
      border-left-color: var(--accent);
    }
    tr.row-deleted td.file-cell,
    tr.row-conflicted td.file-cell {
      border-left-color: var(--danger);
    }
    tr.row-renamed td.file-cell {
      border-left-color: var(--warn);
    }
    .path {
      font-family: var(--mono);
      word-break: break-all;
      line-height: 1.45;
      color: var(--text);
    }
    .path-dir {
      color: var(--muted);
    }
    .path-name {
      color: var(--text);
      font-weight: 620;
    }
    .kind {
      display: inline-flex;
      min-width: 48px;
      justify-content: center;
      border-radius: 999px;
      padding: 3px 7px;
      font-size: 11px;
      color: var(--text);
      background: var(--panel-2);
      border: 1px solid var(--line);
    }
    .kind.untracked {
      color: var(--ok);
      border-style: dashed;
      background: color-mix(in srgb, var(--ok) 8%, var(--panel));
    }
    .kind.added { color: var(--ok); }
    .kind.deleted, .kind.conflicted { color: var(--danger); }
    .kind.renamed { color: var(--warn); }
    .muted {
      color: var(--muted);
      font-size: 12px;
    }
    .preview {
      display: grid;
      grid-template-rows: auto 1fr auto;
      min-height: 560px;
      max-height: calc(100vh - 150px);
    }
    .preview-path {
      min-width: 0;
      font-family: var(--mono);
      word-break: break-all;
      color: var(--muted);
      font-size: 12px;
    }
    pre {
      margin: 0;
      padding: 16px;
      overflow: auto;
      white-space: pre-wrap;
      word-break: break-word;
      background:
        linear-gradient(90deg, color-mix(in srgb, var(--line) 38%, transparent) 1px, transparent 1px) 0 0 / 42px 100%,
        color-mix(in srgb, var(--panel-2) 70%, transparent);
      min-height: 360px;
      font-family: var(--mono);
      font-size: 13px;
      line-height: 1.5;
    }
    .commit-box {
      padding: 14px;
      border-top: 1px solid var(--line);
      display: grid;
      gap: 10px;
      background: var(--panel);
    }
    .commit-row {
      display: grid;
      grid-template-columns: minmax(160px, 1fr) auto auto;
      gap: 8px;
      align-items: center;
    }
    .commit-row input[type="text"] {
      min-width: 0;
      padding: 9px 10px;
    }
    .checkline {
      display: flex;
      align-items: center;
      gap: 8px;
      color: var(--muted);
      font-size: 13px;
    }
    .checkline input, td input, th input {
      accent-color: var(--accent);
    }
    .privacy-row {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 10px;
      align-items: center;
      padding: 10px;
      border: 1px solid color-mix(in srgb, var(--danger) 36%, var(--line));
      border-radius: 8px;
      background: color-mix(in srgb, var(--danger) 7%, var(--panel));
    }
    .privacy-copy {
      display: grid;
      gap: 2px;
      min-width: 0;
    }
    .privacy-copy strong {
      color: var(--danger);
      font-size: 13px;
      font-weight: 650;
    }
    .privacy-copy span {
      color: var(--muted);
      font-size: 12px;
      line-height: 1.45;
    }
    .log {
      display: none;
      white-space: pre-wrap;
      border-top: 1px solid var(--line);
      padding: 12px 14px;
      color: var(--muted);
      font-size: 13px;
      max-height: 180px;
      overflow: auto;
      background: color-mix(in srgb, var(--panel-3) 72%, var(--panel));
    }
    .log.show {
      display: block;
    }
    .empty {
      padding: 42px 20px;
      text-align: center;
      color: var(--muted);
    }
    @media (max-width: 1180px) {
      .topbar {
        grid-template-columns: 1fr;
        align-items: flex-start;
      }
      .top-metrics {
        justify-content: flex-start;
      }
      .view {
        grid-template-columns: 1fr;
      }
      .preview {
        max-height: none;
      }
    }
    @media (max-width: 640px) {
      .topbar, main, .viewnav {
        padding-left: 12px;
        padding-right: 12px;
      }
      .actions, .filters {
        width: 100%;
      }
      .actions button, .filters select, .search {
        flex: 1 1 140px;
      }
      .commit-row, .privacy-row {
        grid-template-columns: 1fr;
      }
      th:nth-child(4), td:nth-child(4),
      th:nth-child(5), td:nth-child(5) {
        display: none;
      }
    }
  </style>
</head>
<body>
  <header>
    <div class="topbar">
      <div class="brand">
        <div class="eyebrow">Local publish desk</div>
        <h1>知识库发布台</h1>
        <div class="sub" id="repoRoot">读取仓库中...</div>
      </div>
      <div class="top-metrics">
        <div class="metric">
          <span class="metric-label">分支</span>
          <span class="metric-value" id="branchPill">branch</span>
        </div>
        <div class="metric">
          <span class="metric-label">变更</span>
          <span class="metric-value" id="countPill">0</span>
        </div>
        <div class="metric">
          <span class="metric-label">已选</span>
          <span class="metric-value" id="selectedPill">0</span>
        </div>
      </div>
      <div class="actions">
        <button class="secondary" id="refreshBtn">刷新</button>
        <button class="secondary" id="stageBtn">暂存</button>
        <button class="secondary" id="unstageBtn">取消暂存</button>
        <button class="secondary" id="ignoreBtn" disabled>加入忽略</button>
        <button class="secondary" id="pushBtn">推送</button>
      </div>
    </div>
  </header>
  <nav class="viewnav">
    <div class="seg-group" role="tablist">
      <button class="seg active" data-view="changes" role="tab">工作区变更</button>
      <button class="seg" data-view="history" role="tab">提交历史</button>
      <button class="seg" data-view="tracked" role="tab">已跟踪文件</button>
    </div>
  </nav>
  <main>
    <div class="view" id="changesView">
    <section class="panel">
      <div class="panel-head">
        <div class="panel-title">
          <strong>变更收件箱</strong>
          <span id="visiblePill">0 个可见文件</span>
        </div>
        <div class="filters">
          <select id="dateFilter" aria-label="按日期筛选">
            <option value="today">今天</option>
            <option value="7">近 7 天</option>
            <option value="all">全部变更</option>
          </select>
          <select id="kindFilter" aria-label="按状态筛选">
            <option value="all">全部状态</option>
            <option value="untracked">未跟踪</option>
            <option value="modified">修改</option>
            <option value="added">新增</option>
            <option value="deleted">删除</option>
            <option value="renamed">重命名</option>
          </select>
          <input class="search" id="searchBox" placeholder="搜索路径" aria-label="搜索路径">
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th><input id="selectAll" type="checkbox" aria-label="全选"></th>
              <th>文件</th>
              <th>状态</th>
              <th>时间</th>
              <th>大小</th>
            </tr>
          </thead>
          <tbody id="changeRows"></tbody>
        </table>
      </div>
      <div class="empty" id="emptyState" hidden>当前筛选下没有变更。</div>
    </section>

    <section class="panel preview">
      <div class="panel-head">
        <div class="panel-title">
          <strong>文件预览</strong>
          <span class="preview-path" id="previewPath">选择左侧文件查看 diff 或内容</span>
        </div>
        <span class="pill" id="previewMode">idle</span>
      </div>
      <pre id="previewContent">尚未选择文件。</pre>
      <div class="commit-box">
        <div class="commit-row">
          <input id="commitMessage" type="text" value="" placeholder="提交信息，例如：8-3 学习笔记更新" aria-label="提交信息">
          <button class="secondary" id="commitBtn">提交</button>
          <button class="primary" id="commitPushBtn">提交并推送</button>
        </div>
        <label class="checkline">
          <input id="onlySelectedGuard" type="checkbox" checked disabled>
          提交时只允许包含已勾选文件；若暂存区有其他文件会自动拦截。
        </label>
        <div class="privacy-row">
          <div class="privacy-copy">
            <strong>撤下已提交内容，只保留本地</strong>
            <span>对已跟踪文件执行停止跟踪并写入本地忽略；提交并推送后，GitHub 当前分支会移除它们，但历史提交仍保留旧内容。</span>
          </div>
          <button class="danger" id="privateLocalBtn">转为本地私有</button>
        </div>
      </div>
      <div class="log" id="logBox"></div>
    </section>
    </div>

    <div class="view" id="historyView" hidden>
      <section class="panel">
        <div class="panel-head">
          <div class="panel-title">
            <strong>提交历史</strong>
            <span id="historyVisiblePill">0 条提交</span>
          </div>
          <div class="filters">
            <select id="historyDateFilter" aria-label="按日期筛选提交">
              <option value="all" selected>全部提交</option>
              <option value="7">近 7 天</option>
              <option value="30">近 30 天</option>
            </select>
            <select id="branchFilter" aria-label="按分支筛选">
              <option value="all">全部分支</option>
            </select>
            <input class="search" id="historySearch" placeholder="搜索提交信息或哈希" aria-label="搜索提交">
          </div>
        </div>
        <div class="table-wrap">
          <table class="history-table">
            <thead>
              <tr>
                <th>日期</th>
                <th>提交</th>
                <th>说明</th>
                <th>分支</th>
                <th>文件</th>
              </tr>
            </thead>
            <tbody id="historyRows"></tbody>
          </table>
        </div>
        <div class="empty" id="historyEmptyState" hidden>没有匹配的提交。</div>
      </section>

      <section class="panel preview">
        <div class="panel-head">
          <div class="panel-title">
            <strong>提交详情</strong>
            <span class="preview-path" id="commitDetailPath">选择左侧提交查看变更内容</span>
          </div>
          <span class="pill" id="commitDetailMode">idle</span>
        </div>
        <pre id="commitDetailContent">尚未选择提交。</pre>
      </section>
    </div>

    <div class="view" id="trackedView" hidden>
      <section class="panel">
        <div class="panel-head">
          <div class="panel-title">
            <strong>已跟踪文件</strong>
            <span id="trackedVisiblePill">0 个文件</span>
          </div>
          <div class="filters">
            <input class="search" id="trackedSearch" placeholder="搜索路径" aria-label="搜索已跟踪文件">
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th><input id="trackedSelectAll" type="checkbox" aria-label="全选"></th>
                <th>文件</th>
                <th>时间</th>
                <th>大小</th>
              </tr>
            </thead>
            <tbody id="trackedRows"></tbody>
          </table>
        </div>
        <div class="empty" id="trackedEmptyState" hidden>没有匹配的已跟踪文件。</div>
      </section>

      <section class="panel preview">
        <div class="panel-head">
          <div class="panel-title">
            <strong>文件预览</strong>
            <span class="preview-path" id="trackedPreviewPath">选择文件查看内容</span>
          </div>
          <span class="pill" id="trackedPreviewMode">idle</span>
        </div>
        <pre id="trackedPreviewContent">尚未选择文件。</pre>
        <div class="commit-box">
          <div class="privacy-row">
            <div class="privacy-copy">
              <strong>撤下已提交内容，只保留本地</strong>
              <span>对已跟踪文件执行停止跟踪并写入本地忽略；提交并推送后，GitHub 当前分支会移除它们，但历史提交仍保留旧内容。</span>
            </div>
            <button class="danger" id="trackedPrivateBtn" disabled>转为本地私有</button>
          </div>
        </div>
        <div class="log" id="trackedLogBox"></div>
      </section>
    </div>
  </main>

  <script>
    const state = {
      items: [],
      filtered: [],
      selected: new Set(),
      activePath: "",
      today: new Date().toISOString().slice(0, 10),
      view: "changes",
      history: [],
      historyFiltered: [],
      branches: [],
      activeCommit: "",
      trackedItems: [],
      trackedFiltered: [],
      trackedSelected: new Set(),
      trackedActivePath: "",
      trackedLoaded: false,
    };

    const el = (id) => document.getElementById(id);

    function log(message, ok = true) {
      const stamp = new Date().toLocaleTimeString();
      const text = `[${stamp}] ${ok ? "OK" : "ERROR"}\n${message || ""}`;
      document.querySelectorAll(".log").forEach((box) => {
        box.classList.add("show");
        box.textContent = text;
      });
    }

    function defaultCommitMessage() {
      const now = new Date();
      const month = now.getMonth() + 1;
      const day = now.getDate();
      return `${month}-${day} 学习笔记更新`;
    }

    function dateWithin(item, mode) {
      if (mode === "all") return true;
      if (!item.date) return mode === "all";
      if (mode === "today") return item.date === state.today;
      const days = Number(mode);
      const itemTime = item.mtime ? item.mtime * 1000 : 0;
      return Date.now() - itemTime <= days * 24 * 60 * 60 * 1000;
    }


    function commitDateWithin(item, mode) {
      if (mode === "all") return true;
      const days = Number(mode);
      const itemTime = item.mtime ? item.mtime * 1000 : 0;
      return Date.now() - itemTime <= days * 24 * 60 * 60 * 1000;
    }

    function switchView(view) {
      state.view = view;
      el("changesView").hidden = view !== "changes";
      el("historyView").hidden = view !== "history";
      el("trackedView").hidden = view !== "tracked";
      document.querySelectorAll(".seg").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.view === view);
      });
      if (view === "history" && state.history.length === 0) {
        refreshHistory();
      }
      if (view === "tracked" && !state.trackedLoaded) {
        refreshTracked();
      }
    }

    async function refreshHistory() {
      try {
        const payload = await api("/api/history");
        state.history = payload.items;
        state.branches = payload.branches || [];
        renderBranchFilter();
        applyHistoryFilters();
      } catch (error) {
        log(error.message, false);
      }
    }

    function renderBranchFilter() {
      const select = el("branchFilter");
      const current = select.value;
      select.textContent = "";
      const allOpt = document.createElement("option");
      allOpt.value = "all";
      allOpt.textContent = "全部分支";
      select.appendChild(allOpt);
      for (const branch of state.branches) {
        const opt = document.createElement("option");
        opt.value = branch;
        opt.textContent = branch;
        select.appendChild(opt);
      }
      select.value = state.branches.includes(current) ? current : "all";
    }

    function applyHistoryFilters() {
      const dateMode = el("historyDateFilter").value;
      const branchMode = el("branchFilter").value;
      const query = el("historySearch").value.trim().toLowerCase();
      state.historyFiltered = state.history.filter((item) => {
        const dateOk = commitDateWithin(item, dateMode);
        const branchOk = branchMode === "all" || (item.branches || []).includes(branchMode);
        const queryOk = !query || item.subject.toLowerCase().includes(query)
          || item.shortHash.toLowerCase().includes(query)
          || item.hash.toLowerCase().includes(query);
        return dateOk && branchOk && queryOk;
      });
      renderHistoryRows();
    }

    function renderHistoryRows() {
      const tbody = el("historyRows");
      tbody.textContent = "";
      for (const item of state.historyFiltered) {
        const tr = document.createElement("tr");
        if (state.activeCommit === item.hash) tr.classList.add("selected");
        tr.addEventListener("click", () => previewCommit(item.hash));

        const dateTd = document.createElement("td");
        dateTd.innerHTML = `<div>${item.date || "-"}</div><div class="muted">${item.time || ""}</div>`;

        const hashTd = document.createElement("td");
        const hashSpan = document.createElement("span");
        hashSpan.className = "commit-hash";
        hashSpan.textContent = item.shortHash;
        hashTd.appendChild(hashSpan);

        const subjectTd = document.createElement("td");
        const subjectDiv = document.createElement("div");
        subjectDiv.className = "subject";
        subjectDiv.textContent = item.subject;
        subjectTd.appendChild(subjectDiv);

        const branchTd = document.createElement("td");
        for (const ref of (item.branches || [])) {
          const tag = document.createElement("span");
          tag.className = "branch-tag";
          if (ref.includes("HEAD")) tag.classList.add("head");
          tag.textContent = ref;
          branchTd.appendChild(tag);
        }

        const filesTd = document.createElement("td");
        filesTd.className = "file-count";
        filesTd.textContent = `${item.paths.length}`;

        tr.append(dateTd, hashTd, subjectTd, branchTd, filesTd);
        tbody.appendChild(tr);
      }
      el("historyEmptyState").hidden = state.historyFiltered.length !== 0;
      el("historyVisiblePill").textContent = `${state.historyFiltered.length} 条提交`;
    }

    async function previewCommit(hash) {
      state.activeCommit = hash;
      renderHistoryRows();
      const item = state.history.find((c) => c.hash === hash);
      el("commitDetailPath").textContent = item ? `${item.shortHash} · ${item.subject}` : hash;
      el("commitDetailMode").textContent = "loading";
      el("commitDetailContent").textContent = "读取中...";
      try {
        const payload = await api(`/api/commit-detail?hash=${encodeURIComponent(hash)}`);
        el("commitDetailMode").textContent = payload.mode;
        el("commitDetailContent").textContent = payload.content || "没有可显示的内容。";
      } catch (error) {
        el("commitDetailMode").textContent = "error";
        el("commitDetailContent").textContent = error.message;
      }
    }

    function applyFilters() {
      const dateMode = el("dateFilter").value;
      const kindMode = el("kindFilter").value;
      const query = el("searchBox").value.trim().toLowerCase();
      state.filtered = state.items.filter((item) => {
        const kindOk = kindMode === "all" || item.kind === kindMode;
        const queryOk = !query || item.path.toLowerCase().includes(query);
        return dateWithin(item, dateMode) && kindOk && queryOk;
      });
      renderRows();
    }

    function renderRows() {
      const tbody = el("changeRows");
      tbody.textContent = "";
      for (const item of state.filtered) {
        const tr = document.createElement("tr");
        tr.classList.add(`row-${item.kind}`);
        if (state.activePath === item.path) tr.classList.add("selected");
        tr.addEventListener("click", (event) => {
          if (event.target.tagName !== "INPUT") preview(item.path);
        });

        const checkTd = document.createElement("td");
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = state.selected.has(item.path);
        checkbox.addEventListener("change", () => {
          if (checkbox.checked) state.selected.add(item.path);
          else state.selected.delete(item.path);
          updateSelected();
        });
        checkTd.appendChild(checkbox);

        const pathTd = document.createElement("td");
        pathTd.className = "file-cell";
        const pathDiv = document.createElement("div");
        pathDiv.className = "path";
        const pathParts = item.path.split("/");
        const fileName = pathParts.pop() || item.path;
        const dirName = pathParts.length ? `${pathParts.join("/")}/` : "";
        if (dirName) {
          const dirSpan = document.createElement("span");
          dirSpan.className = "path-dir";
          dirSpan.textContent = dirName;
          pathDiv.appendChild(dirSpan);
        }
        const nameSpan = document.createElement("span");
        nameSpan.className = "path-name";
        nameSpan.textContent = fileName;
        pathDiv.appendChild(nameSpan);
        const detail = document.createElement("div");
        detail.className = "muted";
        detail.textContent = item.kind === "untracked"
          ? "新文件 · 尚未被 Git 跟踪"
          : (item.staged ? "已暂存" : (item.unstaged ? "未暂存" : "工作区"));
        if (item.originalPath) detail.textContent += ` · from ${item.originalPath}`;
        pathTd.append(pathDiv, detail);

        const statusTd = document.createElement("td");
        const kind = document.createElement("span");
        kind.className = `kind ${item.kind}`;
        kind.textContent = item.label;
        statusTd.appendChild(kind);

        const timeTd = document.createElement("td");
        timeTd.innerHTML = `<div>${item.date || "-"}</div><div class="muted">${item.time || ""}</div>`;

        const sizeTd = document.createElement("td");
        sizeTd.textContent = item.sizeLabel || "-";

        tr.append(checkTd, pathTd, statusTd, timeTd, sizeTd);
        tbody.appendChild(tr);
      }
      el("emptyState").hidden = state.filtered.length !== 0;
      el("selectAll").checked = state.filtered.length > 0 && state.filtered.every((item) => state.selected.has(item.path));
      el("countPill").textContent = `${state.items.length}`;
      el("visiblePill").textContent = `${state.filtered.length} 个可见文件`;
      updateSelected();
    }

    function updateSelected() {
      el("selectedPill").textContent = `${state.selected.size}`;
      const hasSelection = state.selected.size > 0;
      const selectedItems = state.items.filter((item) => state.selected.has(item.path));
      const hasUntracked = selectedItems.some((item) => item.kind === "untracked");
      const hasTracked = selectedItems.some((item) => item.kind !== "untracked");
      el("stageBtn").disabled = !hasSelection;
      el("unstageBtn").disabled = !hasSelection;
      el("commitBtn").disabled = !hasSelection;
      el("commitPushBtn").disabled = !hasSelection;
      el("ignoreBtn").disabled = !hasSelection || !hasUntracked;
      el("privateLocalBtn").disabled = !hasSelection || !hasTracked;
      el("privateLocalBtn").title = (hasSelection && !hasTracked)
        ? "选中文件均未被 Git 跟踪，无需转为本地私有"
        : "";
    }

    async function api(path, options = {}) {
      const response = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options,
      });
      const payload = await response.json();
      if (!payload.ok) {
        const extra = payload.extraStaged ? `\n\n未勾选但已暂存：\n${payload.extraStaged.join("\n")}` : "";
        throw new Error((payload.error || "操作失败") + extra);
      }
      return payload;
    }

    async function refresh() {
      try {
        const payload = await api("/api/status");
        state.items = payload.items;
        state.selected = new Set([...state.selected].filter((path) => state.items.some((item) => item.path === path)));
        el("repoRoot").textContent = payload.repoRoot;
        const remote = payload.remote || {};
        el("branchPill").textContent = remote.branch || "no branch";
        if (!el("commitMessage").value.trim()) el("commitMessage").value = defaultCommitMessage();
        applyFilters();
      } catch (error) {
        log(error.message, false);
      }
    }

    async function preview(path) {
      state.activePath = path;
      renderRows();
      el("previewPath").textContent = path;
      el("previewMode").textContent = "loading";
      el("previewContent").textContent = "读取中...";
      try {
        const payload = await api(`/api/diff?path=${encodeURIComponent(path)}`);
        const item = state.items.find((i) => i.path === path);
        const isUntrackedFile = item && item.kind === "untracked" && payload.mode === "file";
        el("previewMode").textContent = isUntrackedFile ? "新文件" : payload.mode;
        el("previewContent").textContent = payload.content || "没有可显示的差异。";
      } catch (error) {
        el("previewMode").textContent = "error";
        el("previewContent").textContent = error.message;
      }
    }

    async function postAction(endpoint, body, successMessage) {
      try {
        const payload = await api(endpoint, {
          method: "POST",
          body: JSON.stringify(body),
        });
        log(successMessage + (payload.output ? `\n${payload.output}` : payload.commit ? `\n${payload.commit}` : ""));
        await refresh();
        if (state.trackedLoaded) await refreshTracked();
      } catch (error) {
        log(error.message, false);
      }
    }

    function selectedPaths() {
      return [...state.selected];
    }

    function makePrivateLocal() {
      const paths = selectedPaths();
      const message = `将 ${paths.length} 个已跟踪路径转为本地私有？\n\n这会保留本地文件，但会暂存 Git 删除。提交并推送后，GitHub 当前分支将不再包含它们。\n\n注意：已经推送过的历史提交仍然保留旧内容；敏感信息需要单独重写历史。`;
      if (!confirm(message)) return;
      postAction("/api/private-local", { paths }, "已转为本地私有。请检查暂存的删除变更，然后提交并推送。");
    }

    async function refreshTracked() {
      try {
        const payload = await api("/api/tracked-files");
        state.trackedItems = payload.items;
        state.trackedLoaded = true;
        state.trackedSelected = new Set([...state.trackedSelected].filter((p) => state.trackedItems.some((i) => i.path === p)));
        applyTrackedFilters();
      } catch (error) {
        log(error.message, false);
      }
    }

    function applyTrackedFilters() {
      const query = el("trackedSearch").value.trim().toLowerCase();
      state.trackedFiltered = state.trackedItems.filter((item) => {
        return !query || item.path.toLowerCase().includes(query);
      });
      renderTrackedRows();
    }

    const TRACKED_MAX_ROWS = 300;

    function renderTrackedRows() {
      const tbody = el("trackedRows");
      tbody.textContent = "";
      const visible = state.trackedFiltered.slice(0, TRACKED_MAX_ROWS);
      for (const item of visible) {
        const tr = document.createElement("tr");
        if (state.trackedActivePath === item.path) tr.classList.add("selected");

        const checkTd = document.createElement("td");
        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.checked = state.trackedSelected.has(item.path);
        checkbox.addEventListener("change", () => {
          if (checkbox.checked) state.trackedSelected.add(item.path);
          else state.trackedSelected.delete(item.path);
          updateTrackedSelected();
        });
        checkTd.appendChild(checkbox);

        const pathTd = document.createElement("td");
        pathTd.className = "file-cell";
        const pathDiv = document.createElement("div");
        pathDiv.className = "path";
        const pathParts = item.path.split("/");
        const fileName = pathParts.pop() || item.path;
        const dirName = pathParts.length ? `${pathParts.join("/")}/` : "";
        if (dirName) {
          const dirSpan = document.createElement("span");
          dirSpan.className = "path-dir";
          dirSpan.textContent = dirName;
          pathDiv.appendChild(dirSpan);
        }
        const nameSpan = document.createElement("span");
        nameSpan.className = "path-name";
        nameSpan.textContent = fileName;
        pathDiv.appendChild(nameSpan);
        pathTd.appendChild(pathDiv);
        tr.addEventListener("click", (event) => {
          if (event.target.tagName !== "INPUT") previewTracked(item.path);
        });

        const timeTd = document.createElement("td");
        timeTd.innerHTML = `<div>${item.date || "-"}</div><div class="muted">${item.time || ""}</div>`;

        const sizeTd = document.createElement("td");
        sizeTd.textContent = item.sizeLabel || "-";

        tr.append(checkTd, pathTd, timeTd, sizeTd);
        tbody.appendChild(tr);
      }
      el("trackedEmptyState").hidden = state.trackedFiltered.length !== 0;
      const total = state.trackedFiltered.length;
      el("trackedVisiblePill").textContent = total > TRACKED_MAX_ROWS
        ? `${TRACKED_MAX_ROWS} / ${total} 个文件（输入关键词筛选更多）`
        : `${total} 个文件`;
      el("trackedSelectAll").checked = visible.length > 0 && visible.every((item) => state.trackedSelected.has(item.path));
      updateTrackedSelected();
    }

    function updateTrackedSelected() {
      el("trackedPrivateBtn").disabled = state.trackedSelected.size === 0;
    }

    async function previewTracked(path) {
      state.trackedActivePath = path;
      renderTrackedRows();
      el("trackedPreviewPath").textContent = path;
      el("trackedPreviewMode").textContent = "loading";
      el("trackedPreviewContent").textContent = "读取中...";
      try {
        const payload = await api(`/api/diff?path=${encodeURIComponent(path)}`);
        el("trackedPreviewMode").textContent = payload.mode;
        el("trackedPreviewContent").textContent = payload.content || "没有可显示的内容。";
      } catch (error) {
        el("trackedPreviewMode").textContent = "error";
        el("trackedPreviewContent").textContent = error.message;
      }
    }

    async function makeTrackedPrivateLocal() {
      const paths = [...state.trackedSelected];
      if (!paths.length) return;
      const message = `将 ${paths.length} 个已跟踪路径转为本地私有？\n\n这会保留本地文件，但会暂存 Git 删除。提交并推送后，GitHub 当前分支将不再包含它们。\n\n注意：已经推送过的历史提交仍然保留旧内容；敏感信息需要单独重写历史。`;
      if (!confirm(message)) return;
      try {
        const payload = await api("/api/private-local", { paths });
        log("已转为本地私有。请检查暂存的删除变更，然后提交并推送。" + (payload.output ? `\n${payload.output}` : ""));
        state.trackedSelected.clear();
        await refreshTracked();
      } catch (error) {
        log(error.message, false);
      }
    }

    el("refreshBtn").addEventListener("click", () => {
      if (state.view === "history") refreshHistory();
      else if (state.view === "tracked") refreshTracked();
      else refresh();
    });
    document.querySelectorAll(".seg").forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.dataset.view));
    });
    for (const id of ["historyDateFilter", "branchFilter", "historySearch"]) {
      el(id).addEventListener("input", applyHistoryFilters);
    }
    el("stageBtn").addEventListener("click", () => postAction("/api/stage", { paths: selectedPaths() }, "已暂存勾选文件。"));
    el("unstageBtn").addEventListener("click", () => postAction("/api/unstage", { paths: selectedPaths() }, "已取消暂存勾选文件。"));
    el("pushBtn").addEventListener("click", () => postAction("/api/push", {}, "已尝试推送当前分支。"));
    el("privateLocalBtn").addEventListener("click", makePrivateLocal);
    el("ignoreBtn").addEventListener("click", () => {
      const paths = selectedPaths();
      if (!confirm(`将 ${paths.length} 个未跟踪路径加入本地忽略（.git/info/exclude）？\n\n加入后这些文件将不再出现在变更列表中。`)) return;
      postAction("/api/ignore", { paths }, "已加入本地忽略。");
    });
    el("trackedSearch").addEventListener("input", applyTrackedFilters);
    el("trackedSelectAll").addEventListener("change", (event) => {
      const visible = state.trackedFiltered.slice(0, TRACKED_MAX_ROWS);
      for (const item of visible) {
        if (event.target.checked) state.trackedSelected.add(item.path);
        else state.trackedSelected.delete(item.path);
      }
      renderTrackedRows();
    });
    el("trackedPrivateBtn").addEventListener("click", makeTrackedPrivateLocal);
    el("commitBtn").addEventListener("click", () => postAction("/api/commit", {
      paths: selectedPaths(),
      message: el("commitMessage").value,
      push: false,
    }, "已提交勾选文件。"));
    el("commitPushBtn").addEventListener("click", () => postAction("/api/commit", {
      paths: selectedPaths(),
      message: el("commitMessage").value,
      push: true,
    }, "已提交并尝试推送勾选文件。"));
    el("selectAll").addEventListener("change", (event) => {
      for (const item of state.filtered) {
        if (event.target.checked) state.selected.add(item.path);
        else state.selected.delete(item.path);
      }
      renderRows();
    });
    for (const id of ["dateFilter", "kindFilter", "searchBox"]) {
      el(id).addEventListener("input", applyFilters);
    }

    refresh();
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Start a local Git publish dashboard.")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind. Defaults to 127.0.0.1.")
    parser.add_argument("--port", type=int, default=8765, help="Port to bind. Defaults to 8765.")
    parser.add_argument("--no-browser", action="store_true", help="Do not open the browser automatically.")
    args = parser.parse_args()

    if not (REPO_ROOT / ".git").exists():
        raise SystemExit(f"Not a Git repository root: {REPO_ROOT}")

    server = ThreadingHTTPServer((args.host, args.port), DashboardHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"Git publish dashboard running at {url}")
    print(f"Repository: {REPO_ROOT}")
    print("Press Ctrl+C to stop.")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping dashboard.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()












