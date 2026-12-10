#!/bin/bash
# Is Deadlock running? exit 0 = yes. running.sh --wait blocks until it closes (before installs or GPU compiles).
source "$(dirname "$0")/../lib/env.sh"
if [ "$1" = --wait ]; then wait_game_closed; exit 0; fi
if game_running; then echo running; exit 0; else echo closed; exit 1; fi
