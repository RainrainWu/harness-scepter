#!/usr/bin/env bash
# Emit the current time as an ISO 8601 timestamp in Europe/London.
# Used by pr-review to stamp the "Review by Rain's Claude Agent" review body.
# The `TZ=…` bare-assignment prefix trips Claude Code's environment-variable
# check when written inline — invoking as `bash <this-script>` keeps it inside.

set -euo pipefail

TZ=Europe/London date -Iseconds
