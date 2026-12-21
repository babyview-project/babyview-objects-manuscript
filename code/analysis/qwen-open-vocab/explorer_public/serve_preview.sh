#!/usr/bin/env bash
# Serve the PRIVATE preview (all screened crops, not hand-reviewed) on this machine only. Never deploy this folder.
set -euo pipefail
DIR=<repo>/qwen_explorer_public/site_preview
PORT=${PORT:-8860}
while ss -ltn | grep -q ":$PORT "; do PORT=$((PORT + 1)); done
echo "On your laptop: ssh -N -L $PORT:127.0.0.1:$PORT $(whoami)@$(hostname -f)"
echo "Then open http://localhost:$PORT/"
cd "$DIR" && exec python3 -m http.server "$PORT" --bind 127.0.0.1
