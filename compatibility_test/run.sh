#!/bin/sh
# This service beside the Rust service, call by call. See compare.py.
exec "$(dirname "$0")/compare.py" "$@"
