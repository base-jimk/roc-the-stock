#!/usr/bin/env bash
set -e

echo "Uninstalling RoC the Stock…"

# --- Check for running Streamlit processes ---
STREAMLIT_PIDS=$(pgrep -f "streamlit run")

if [ -n "$STREAMLIT_PIDS" ]; then
  echo "⚠️  Detected running Streamlit process(es):"
  ps -fp $STREAMLIT_PIDS
  echo
  read -p "Stop these processes before uninstalling? [y/N]: " CONFIRM

  if [[ "$CONFIRM" =~ ^[Yy]$ ]]; then
    echo "Stopping Streamlit…"
    kill $STREAMLIT_PIDS
    sleep 1
  else
    echo "Aborting uninstall. Please stop Streamlit manually and retry."
    exit 1
  fi
fi

rm -rf .venv

if [ -d ".appdata" ]; then
  rm -rf .appdata
fi

if [ -d ".streamlit" ]; then
  rm -rf .streamlit
fi

echo "✔ Uninstall complete."
echo "You may now delete the project folder if desired."

