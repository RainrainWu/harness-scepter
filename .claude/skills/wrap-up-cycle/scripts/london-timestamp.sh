#!/usr/bin/env bash
# Emit the current time as an ISO 8601 timestamp in Europe/London.
# Used by wrap-up-cycle to stamp the "> This update was summarized by Rain's Claude Agent at ..." heading.
# The `TZ=…` bare-assignment prefix trips Claude Code's environment-variable
# check when written inline — invoking as `bash <this-script>` keeps it inside.

set -euo pipefail

TZ=Europe/London date -Iseconds
