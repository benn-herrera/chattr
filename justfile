
# Unit and server tests (pytest suite under tests/)
test:
    .venv/bin/python -m pytest tests

# Browser tests (tests/browser/*.py) against a throwaway local server
test-browser:
    .venv/bin/python tests/run_browser_tests.py

agents:
  devpro install .

serve:
  @echo YES | ./.venv/bin/python run.py --allow-network

import? '.a0lite/plugins/devpro/devpro/tools/runner-snippets/devpro.just'
