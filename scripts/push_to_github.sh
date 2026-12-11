#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# ProcureSentinel Safe GitHub Init & Push Helper
# Usage:
#   ./scripts/push_to_github.sh <github_username> <repo_name> [public|private]
# Example:
#   ./scripts/push_to_github.sh gavin-gu-oss procure-sentinel public
# ==============================================================================

GH_USER="${1:-}"
REPO_NAME="${2:-procure-sentinel}"
VISIBILITY="${3:-public}"

if [[ -z "$GH_USER" ]]; then
  echo "Usage: $0 <github_username> [repo_name] [public|private]"
  exit 1
fi

echo "[1/5] Running pre-flight privacy & secret leak check..."
if [[ -f ".env" ]]; then
  echo "  - .env detected (will be ignored by .gitignore)."
fi
if git status --porcelain 2>/dev/null | grep -E "\.env$|private_config/|watchlists/"; then
  echo "ERROR: Sensitive files detected in git status! Aborting."
  exit 1
fi

echo "[2/5] Running test suite..."
if python3 -m pytest --version >/dev/null 2>&1; then python3 -m pytest -q; else echo "  - pytest not installed yet; skipping local test run (CI will run pytest on GitHub)."; fi

echo "[3/5] Initializing git repository..."
if [[ ! -d ".git" ]]; then
  git init -b main
fi
git add .
if ! git diff --cached --quiet; then
  git commit -m "feat: initial release of ProcureSentinel v0.1.0 (cross-border vendor qualification engine)"
else
  echo "  - Nothing new to commit."
fi

echo "[4/5] Creating or linking GitHub repository (${GH_USER}/${REPO_NAME})..."
if command -v gh >/dev/null 2>&1; then
  if gh repo view "${GH_USER}/${REPO_NAME}" >/dev/null 2>&1; then
    echo "  - Repo already exists on GitHub; configuring origin remote..."
    git remote remove origin 2>/dev/null || true
    git remote add origin "https://github.com/${GH_USER}/${REPO_NAME}.git"
  else
    gh repo create "${GH_USER}/${REPO_NAME}" "--${VISIBILITY}" --source=. --remote=origin --description="Cross-border indirect procurement vendor qualification, collusion graph detection, and zero-hallucination data room due diligence engine."
  fi
  echo "[5/5] Pushing main branch to GitHub..."
  git push -u origin main
else
  echo "GitHub CLI (gh) not found. Configure remote manually:"
  echo "  1. Create an empty repository named '${REPO_NAME}' at https://github.com/new"
  echo "  2. Run:"
  echo "     git remote add origin git@github.com:${GH_USER}/${REPO_NAME}.git"
  echo "     git push -u origin main"
fi
echo "Done!"
