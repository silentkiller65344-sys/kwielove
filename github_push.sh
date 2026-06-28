#!/usr/bin/env bash
# github_push.sh — Auto-push the bot to GitHub from Replit shell
#
# GitHub no longer accepts passwords — you need a Personal Access Token (PAT).
#
# HOW TO GET A PAT (one-time setup):
#   1. Go to https://github.com/settings/tokens/new
#   2. Give it a name (e.g. "replit-bot")
#   3. Set expiration → No expiration (or 90 days)
#   4. Tick: repo (full control of private repositories)
#   5. Click "Generate token" and COPY the token (starts with ghp_...)
#
# USAGE:
#   bash discord-bot/github_push.sh https://github.com/yourname/bot.git ghp_yourtoken
#
# On subsequent runs the token is stored in git credential cache (session only).

set -euo pipefail

REPO_URL="${1:-}"
GH_TOKEN="${2:-}"

if [[ -z "$REPO_URL" ]]; then
  echo "❌ Usage: bash discord-bot/github_push.sh <repo-url> <github-pat>"
  echo ""
  echo "   Example:"
  echo "   bash discord-bot/github_push.sh https://github.com/bhupendra6767/bot.git ghp_xxxxxxxxxxxx"
  echo ""
  echo "   Get a PAT at: https://github.com/settings/tokens/new"
  echo "   (Scope needed: repo)"
  exit 1
fi

if [[ -z "$GH_TOKEN" ]]; then
  echo "❌ GitHub Personal Access Token (PAT) is required."
  echo "   Get one at: https://github.com/settings/tokens/new"
  echo "   Usage: bash discord-bot/github_push.sh <repo-url> ghp_yourtoken"
  exit 1
fi

# ── Parse repo URL and inject the PAT ────────────────────────────────────────
# Converts: https://github.com/user/repo.git
# Into:     https://ghp_token@github.com/user/repo.git
AUTHED_URL=$(echo "$REPO_URL" | sed "s|https://|https://${GH_TOKEN}@|")

# ── Configure git identity ────────────────────────────────────────────────────
git config --global user.email "autochat-bot@replit.com" 2>/dev/null || true
git config --global user.name  "AutoChat Bot"            2>/dev/null || true

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ── Initialise repo if needed ─────────────────────────────────────────────────
if [[ ! -d ".git" ]]; then
  git init
  echo "✅ git repo initialised"
fi

# ── Set / update remote with auth ────────────────────────────────────────────
if git remote get-url origin &>/dev/null; then
  git remote set-url origin "$AUTHED_URL"
else
  git remote add origin "$AUTHED_URL"
fi
echo "✅ Remote 'origin' configured"

# ── Stage and commit ──────────────────────────────────────────────────────────
git add -A
TIMESTAMP="$(date '+%Y-%m-%d %H:%M:%S')"
git commit -m "chore: auto-push from Replit — $TIMESTAMP" 2>/dev/null || echo "ℹ️  Nothing new to commit."

# ── Push ──────────────────────────────────────────────────────────────────────
git branch -M main
git push -u origin main

echo ""
echo "🚀 Successfully pushed to: $REPO_URL (branch: main)"
echo "   View at: ${REPO_URL%.git}"
