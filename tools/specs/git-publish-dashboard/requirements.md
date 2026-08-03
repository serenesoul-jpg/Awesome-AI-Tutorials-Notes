# Git Publish Dashboard Requirements

## Goal

Provide a local visual dashboard for a personal Obsidian learning repository where the user can review daily Git changes, publish selected files, and move already tracked files back to local-only storage.

## Requirements

### R1: Review Current Changes

- The dashboard must show changed files from `git status`.
- The dashboard must show concrete files for untracked directories.
- The dashboard must support filtering by time window, Git status, and path search.
- The dashboard must preview text diffs or file content before publishing.

### R2: Publish Selected Files

- The dashboard must let the user select exact files.
- The dashboard must stage, unstage, commit, and push selected files.
- The dashboard must refuse commit if the index contains staged files that were not selected.
- The dashboard must never commit or push without an explicit user action.

### R3: Make Tracked Files Local-Only

- The dashboard must let the user select tracked files or directories and stop tracking them while keeping local files on disk.
- The operation must use `git rm --cached` rather than deleting files from the working tree.
- The operation must add selected paths to `.git/info/exclude` by default, because that ignore file is local-only and is not committed.
- After the operation, the dashboard must clearly explain that the staged deletion must still be committed and pushed to remove the file from GitHub's current branch.
- The dashboard must warn that previously pushed file contents remain in Git history unless history is rewritten.

### R4: Safety

- The dashboard must validate all paths before passing them to Git.
- The dashboard must only listen on `127.0.0.1` by default.
- The dashboard must not rewrite history.
- The dashboard must not delete local files for the local-only operation.

### R5: Personal Knowledge Base UI

- The UI should feel like a calm publishing desk for a knowledge base rather than a generic admin panel.
- The UI should make file state, selection count, and current branch easy to scan.
- The UI should distinguish publish operations from privacy/local-only operations.

### R6: Browse Commit History

- The dashboard must show all reachable commits across local branches and remote-tracking branches.
- The dashboard must support filtering commits by time window, branch, and search query.
- The dashboard must show commit metadata: date, short hash, subject, branches, and file count.
- The dashboard must preview a selected commit's full diff (metadata, stat, and patch).
- The commit history view must be separate from the working-changes view to avoid confusing unpublished changes with already committed work.
- The commit history view must be read-only; it must not modify the repository state.
