#!/usr/bin/env bash
# Emit the current time as an ISO 8601 timestamp in Europe/London.
# Used by refine-rfc to stamp the 🤖 attribution line at the top of an RFC document.
# That line doubles as a timeline anchor: document comments created after it are new
# since the last agent pass.
#
# The `TZ=…` bare-assignment prefix trips Claude Code's environment-variable check
# when written inline — invoking as `bash <this-script>` keeps it inside.

set -euo pipefail

TZ=Europe/London date -Iseconds
