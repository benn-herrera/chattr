
# Unit and server tests (pytest suite under tests/)
test:
    .venv/bin/python -m pytest tests

# Browser tests (tests/browser/*.py) against a throwaway local server
test-browser:
    .venv/bin/python tests/run_browser_tests.py

# a0lite plugin suite (a0lite/tests/test_chattr.py) under an installed a0lite's Python; skips by name when a dependency is absent
test-a0lite:
    #!/usr/bin/env bash
    set -eu
    export A0LITE_SRC="${A0LITE_SRC:-$HOME/.a0lite/app}"
    export MCP_PLUGIN="${MCP_PLUGIN:-$HOME/.a0lite/config/.a0lite/plugins/malaga82/a0_mcp_plugin}"
    checkout="{{justfile_directory()}}"
    export CHATTR_SRC="${CHATTR_SRC:-$checkout}"
    for dep in "$A0LITE_SRC/a0lite" "$A0LITE_SRC/.venv/bin/python" "$MCP_PLUGIN"; do
        if [ ! -e "$dep" ]; then
            echo "SKIP a0lite/tests/test_chattr.py: $dep absent" >&2
            exit 0
        fi
    done
    export PYTHONPATH="$A0LITE_SRC/a0lite:$checkout/a0lite/chattr/extensions:$CHATTR_SRC"
    exec "$A0LITE_SRC/.venv/bin/python" "$checkout/a0lite/tests/test_chattr.py"

agents:
  devpro install .

serve:
  @echo YES | ./.venv/bin/python run.py --allow-network

import? '.a0lite/plugins/devpro/devpro/tools/runner-snippets/devpro.just'
