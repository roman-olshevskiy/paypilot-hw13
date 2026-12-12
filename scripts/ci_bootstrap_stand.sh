#!/usr/bin/env bash
set -euo pipefail

: "${ANTHROPIC_API_KEY:?Set the ANTHROPIC_API_KEY repository secret before running the live gate}"

STAND_PATH="${STAND_DIR:-../paypilot-stand}"
L11_PATH="${L11_DIR:-../l11}"
bash scripts/ci_prepare_dependencies.sh
python3 scripts/apply_stand_patch.py --stand-dir "$STAND_PATH"

if [ -n "${OPENROUTER_API_KEY:-}" ]; then
  LLM_PROVIDER="${LLM_PROVIDER:-openrouter}"
  LLM_MODEL="${LLM_MODEL:-anthropic/claude-haiku-5.5}"
elif [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  LLM_PROVIDER="${LLM_PROVIDER:-anthropic}"
  LLM_MODEL="${LLM_MODEL:-claude-haiku-5-5}"
elif [ -n "${OPENAI_API_KEY:-}" ]; then
  LLM_PROVIDER="${LLM_PROVIDER:-openai}"
  LLM_MODEL="${LLM_MODEL:-gpt-5-mini}"
else
  LLM_PROVIDER="${LLM_PROVIDER:-mock}"
  LLM_MODEL="${LLM_MODEL:-}"
fi

cat > "$STAND_PATH/.env" <<EOF
PROFILE=${PROFILE:-clean}
DEFECTS=
CLOCK_OVERRIDE=${CLOCK_OVERRIDE:-2026-09-15T10:00:00Z}
LLM_PROVIDER=${LLM_PROVIDER}
LLM_MODEL=${LLM_MODEL}
OPENROUTER_API_KEY=${OPENROUTER_API_KEY:-}
ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY:-}
OPENAI_API_KEY=${OPENAI_API_KEY:-}
EOF

docker compose -f "$STAND_PATH/docker-compose.yml" --project-directory "$STAND_PATH" up -d --build stand

for attempt in $(seq 1 40); do
  if curl -fsS http://localhost:8000/health >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

curl -fsS http://localhost:8000/health
echo ""
# No doctor.py probe: model access is exercised by the actual eval gate.
