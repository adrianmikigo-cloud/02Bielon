#!/usr/bin/env bash
set -euo pipefail

# Instaluje wszystkie pakiety CLI wymagane przez skille zewnetrzne z katalogu skills/
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[1/3] Instalacja narzedzi Python (yt-dlp, huggingface_hub, scrapling, comfy-cli)..."
if [ -x ".venv/bin/pip" ]; then
  .venv/bin/pip install --upgrade yt-dlp huggingface_hub scrapling comfy-cli
else
  python3 -m pip install --upgrade yt-dlp huggingface_hub scrapling comfy-cli
fi

echo "[2/3] Instalacja narzedzi Node.js (firecrawl-cli, defuddle, agent-browser)..."
npm install -g firecrawl-cli defuddle agent-browser

echo "[3/3] Przygotowanie lokalnego pliku .env (jesli nie istnieje)..."
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Utworzono .env na podstawie .env.example — uzupelnij lokalnie swoje klucze API."
fi

python3 scripts/check_external_skills.py
