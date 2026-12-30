#!/bin/sh
# This service beside the running hero_reflex, call by call. See compare.py.
exec "$(dirname "$0")/compare.py" "$@"
