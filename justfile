import? '.a0lite/plugins/devpro/devpro/tools/runner-snippets/devpro.just'

# Unit and server tests (pytest suite under tests/)
test:
    .venv/bin/python -m pytest tests
