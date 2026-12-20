#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")"

ask() {
  local prompt="$1"
  while true; do
    read -r -p "$prompt [y/n]: " answer
    case "$answer" in
      [Yy]|[Yy][Ee][Ss]) return 0 ;;
      [Nn]|[Nn][Oo]) return 1 ;;
      *) echo "Please answer y or n." ;;
    esac
  done
}

echo "Bootstrap starting…"

steps=(
  "Install Homebrew?|/bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
  "Install/Upgrade homebrew tools?|brew bundle check --file=.brewfile || brew bundle install --file=.brewfile"
  "Install opengrep static code analysis?|/bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/opengrep/opengrep/main/install.sh)\""
  "Install pinned Python version with uv?|uv python install"
  "Install Python dependencies?|uv sync"
  "Install NodeJS dependencies?|cd frontend && npm install --include=dev"
  "Install Browsers for Frontend Testing?|cd frontend && npx playwright install"
  "Run aws configure now?|uv run aws configure"
  "Install pre-commit hooks?|uv run prek install && uv run prek install --hook-type commit-msg"
)

for step in "${steps[@]}"; do
  IFS='|' read -r question command <<< "$step"

  echo
  if ask "$question"; then
    bash -c "$command"
  fi
done

echo
echo "Bootstrap finished."
