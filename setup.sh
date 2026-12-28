#!/bin/bash
# Make the kit's python environment. Source2Viewer CLI goes in s2v/ by hand (see README).
set -e; cd "$(dirname "$0")"
python3 -m venv .venv && .venv/bin/pip install -q vpk pillow numpy etcpak keyvalues3
[ -x s2v/Source2Viewer-CLI ] || echo "now put Source2Viewer-CLI in $(pwd)/s2v/"
