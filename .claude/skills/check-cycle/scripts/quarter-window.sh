#!/usr/bin/env bash
# quarter-window.sh — compute last-7-days window + current-quarter bounds in London time.
# Emits shell-assignable KEY=VALUE lines on stdout. No args.
set -euo pipefail
export TZ=Europe/London

TODAY=$(date +%Y-%m-%d)
WINDOW_START=$(date -v-7d +%Y-%m-%d)

YEAR=$(date +%Y)
MONTH_NUM=$((10#$(date +%m)))

if   [ "$MONTH_NUM" -le 3 ]; then Q=1; QS_MONTH=01; QE_MONTH=03; QE_DAY=31
elif [ "$MONTH_NUM" -le 6 ]; then Q=2; QS_MONTH=04; QE_MONTH=06; QE_DAY=30
elif [ "$MONTH_NUM" -le 9 ]; then Q=3; QS_MONTH=07; QE_MONTH=09; QE_DAY=30
else                              Q=4; QS_MONTH=10; QE_MONTH=12; QE_DAY=31
fi

cat <<EOF
TODAY=${TODAY}
WINDOW_START=${WINDOW_START}
QUARTER_START=${YEAR}-${QS_MONTH}-01
QUARTER_END=${YEAR}-${QE_MONTH}-${QE_DAY}
QUARTER_LABEL=Q${Q} ${YEAR}
EOF
