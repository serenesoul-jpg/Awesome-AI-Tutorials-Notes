# Git Publish Dashboard Design

## Architecture

The tool is a single Python script with an embedded local web UI.

- Python HTTP server exposes local endpoints.
- Git operations are executed by `subprocess.run(["git", ...])`.
- The browser UI calls JSON APIs using `fetch`.
- No external runtime dependencies are required.

## Key APIs

### `GET /api/status`

Returns repository metadata and concrete `git status` items.

### `GET /api/diff?path=<path>`

Returns a diff or text preview for one selected path.

### `POST /api/stage`

Stages selected paths.

### `POST /api/unstage`

Unstages selected paths.

### `POST /api/commit`

Stages selected paths, validates the index contains only selected paths, commits, and optionally pushes.

### `POST /api/private-local`

Moves selected tracked paths to local-only storage:

1. Validate selected paths.
2. Reject empty selection.
3. Reject paths that are not tracked by Git.
4. Append selected paths to `.git/info/exclude` if missing.
5. Run `git rm --cached -r -- <paths>`.
6. Return a warning that a commit and push are still required to remove the files from GitHub's current branch.

## Why `.git/info/exclude`

For a personal repository, `.git/info/exclude` is the safest default for private local ignores because it is local-only and will not appear in future commits. This matches the intent: some files should exist on the user's machine but not in GitHub.

If the user later wants repository-wide ignore rules, those can still be added to `.gitignore` deliberately.

## History Boundary

`git rm --cached` removes files from future snapshots only. It does not remove content from previous commits. Sensitive data that was already pushed requires a separate history rewrite workflow, which this dashboard intentionally does not automate.

### `GET /api/history`

Returns all reachable commits across local branches and remote-tracking branches.

- Uses `git log --all` with a NUL-separated pretty format.
- For each commit, runs `git diff-tree` to list changed file paths.
- Resolves branch membership via `git for-each-ref` and `git rev-list`.
- Returns commit hash, short hash, author, subject, decorations, branches, file paths, date, and time.

### `GET /api/commit-detail?hash=<hash>`

Returns the full `git show` output (metadata, stat, and patch) for a selected commit.

- Validates the hash with `git rev-parse --verify`.
- Uses `--no-textconv` to avoid errors from binary file textconv filters such as `.doc` astextplain on Windows.
- Falls back to `--stat` only if the full patch fails.

## View Separation

The dashboard has two views switched by a segmented control:

- **Working changes**: shows `git status` items and supports staging, committing, and pushing. This is where unpublished work lives.
- **Commit history**: shows `git log --all` items and is read-only. This is where already committed work lives.

Keeping these separate prevents the user from confusing files that still need to be published with files that were already committed.
