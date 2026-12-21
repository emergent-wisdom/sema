#!/bin/sh
# A repository plugin has the native sources. The Python distribution
# still serves SQLite users and deliberately contains no Rust toolchain.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
runtime=${SEMA_RUNTIME:-}
if [ -z "$runtime" ]; then
    if [ -f "$root/rust/Cargo.toml" ] && [ -z "${SEMA_DB_PATH:-}" ]; then
        runtime=rust
    else
        runtime=python
    fi
fi

case "$runtime" in
    rust)
        if [ ! -x "$root/sema" ]; then
            echo "Sema needs a source checkout for the Rust plugin. Set the MCP command to your native binary or use SEMA_RUNTIME=python." >&2
            exit 1
        fi
        exec "$root/sema" mcp
        ;;
    python)
        exec uvx --from 'semahash[mcp]' sema mcp
        ;;
    *)
        echo "Expected SEMA_RUNTIME=rust or SEMA_RUNTIME=python" >&2
        exit 1
        ;;
esac
