
# Unit and server tests (pytest suite under tests/)
test:
    .venv/bin/python -m pytest tests

# Browser tests (tests/browser/*.py) against a throwaway local server
test-browser:
    .venv/bin/python tests/run_browser_tests.py

# a0lite plugin suite (a0lite/tests/test_chattr.py) under an installed a0lite's Python; fails, naming it, when a dependency is absent
test-a0lite:
    #!/usr/bin/env bash
    set -eu
    a0home="${A0LITE_HOME:-${HOME}/.a0lite}"
    export A0LITE_SRC="${A0LITE_SRC:-${a0home}/app}"
    export MCP_PLUGIN="${MCP_PLUGIN:-${a0home}/config/.a0lite/plugins/malaga82/a0_mcp_plugin}"
    checkout="{{justfile_directory()}}"
    export CHATTR_SRC="${CHATTR_SRC:-${checkout}}"
    for dep in "${A0LITE_SRC}/a0lite" "${A0LITE_SRC}/.venv/bin/python" "${MCP_PLUGIN}"; do
      if [[ ! -e "${dep}" ]]; then
        printf 'a0lite/tests/test_chattr.py: %s absent\n' "${dep}" >&2
        exit 1
      fi
    done
    export PYTHONPATH="${A0LITE_SRC}/a0lite:${checkout}/a0lite/chattr/extensions:${CHATTR_SRC}"
    exec "${A0LITE_SRC}/.venv/bin/python" "${checkout}/a0lite/tests/test_chattr.py"

# Install the a0lite plugin (a0lite/chattr/) into an a0lite home; takes a0lite/install.py's options
[positional-arguments]
install-a0lite *args:
    .venv/bin/python a0lite/install.py "$@"

# Remove the a0lite plugin from an a0lite home; takes a0lite/install.py's options
[positional-arguments]
uninstall-a0lite *args:
    .venv/bin/python a0lite/install.py --uninstall "$@"

agents:
  devpro install .

serve:
  @echo YES | ./.venv/bin/python run.py --allow-network

import? '.a0lite/plugins/devpro/devpro/tools/runner-snippets/devpro.just'
