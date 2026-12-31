# The a0lite plugin moves into chattr

An a0lite user runs an a0lite agent in the chattr room through a chattr-owned a0lite plugin. The
plugin, in `a0lite/chattr/`, uses chattr's names throughout: the `CHATTR_MCP_URL` and `CHATTR_NAME`
variables the wrapper exports and the MCP server name `chattr`. A chattr developer installs it into
a0lite, or removes it, through a runner target, and runs its suite through another. SPEC.md states
what the plugin does for the user. ARCHITECTURE.md states how it does it and how it is installed.

The preceding is a summary of the detailed design below. Summaries are unavoidably lossy. The summary text is not to be consistency checked. The design is authoritative.

## SPEC delta

### [SPEC.md Product name](SPEC.md#product-name)

**As it stands:**

```markdown
- **MCP server:** the chat server's MCP server is named `chattr`. So is the entry a wrapper writes
  for that server into an agent's MCP configuration, which is the name the agent's chat tools are
  listed under.
```

**Becomes:**

```markdown
- **MCP server:** the chat server's MCP server is named `chattr`. So is the entry a wrapper writes
  for that server into an agent's MCP configuration, and so is the entry chattr's a0lite plugin adds
  to a0lite's. That entry's name is the name the agent's chat tools are listed under.
```

### [SPEC.md a0lite integration](SPEC.md#a0lite-integration)

**As it stands:**

```markdown
## a0lite integration

chattr's repository holds an a0lite plugin named `chattr/chattr`, installed from a checkout. Through
it, an a0lite agent that `wrapper.py`
launches takes part in the room. The plugin needs a0lite 0.21 or later and a0lite's MCP plugin,
which gives the agent its chat tools.

- **Under the wrapper:** an a0lite agent launched as `wrapper.py a0lite` has its chat tools listed
  under the MCP server `chattr`, as `mcp_chattr_chat_send` and the like. Its system prompt states
  its chat name, names those tools and carries the chat server's MCP instructions. Where the user
  has configured an MCP server named `chattr` in a0lite, that server is used instead of the
  plugin's.
- **Outside the wrapper:** in an a0lite session the wrapper did not launch, the plugin adds no MCP
  server and no prompt text, so the session shows no failed server.
- **Sub-agents:** a shell the agent opens does not carry the agent's chat identity, so a sub-agent
  started from that shell does not join the room as the agent.
```

**Becomes:**

```markdown
## a0lite integration

chattr's repository holds an a0lite plugin named `chattr/chattr`, installed from a checkout. Through
it, an a0lite agent that `wrapper.py` launches takes part in the room. The plugin needs a0lite 0.21
or later and a0lite's MCP plugin, which gives the agent its chat tools.

- **Under the wrapper:** an a0lite agent launched as `wrapper.py a0lite` has its chat tools listed
  under the MCP server `chattr`, as `mcp_chattr_chat_send` and the like. Its system prompt states
  the chat name assigned to it, so that it takes no other. The prompt also names those tools and
  carries the chat server's MCP instructions. Where the user has configured an MCP server named
  `chattr` in a0lite, that server is used instead of the plugin's.
- **Outside the wrapper:** in an a0lite session the wrapper did not launch, the plugin adds no MCP
  server and no prompt text, so the session shows no failed server.
- **Sub-agents:** a shell the agent opens does not carry the agent's chat identity, so a sub-agent
  started from that shell does not join the room as the agent.
```

## ARCHITECTURE delta

### [ARCHITECTURE.md a0lite plugin](ARCHITECTURE.md#a0lite-plugin)

**As it stands:**

```markdown
## a0lite plugin

The plugin runs inside a0lite's process, from a0lite's plugin directory. It imports no module of
this repository outside `a0lite/chattr/`.

- **The installable unit:** a0lite loads a plugin from a folder named `<author>/<repo>` under a
  config root's `plugins/`, so `a0lite/chattr/` is the unit that gets installed. As tracked files
  it holds only `plugin.json`, whose `name` is `chattr/chattr`, and `extensions/chattr.py`. In
  particular it holds no `install.py`, because a0lite's own plugin installer runs the `install.py`
  of a plugin folder. The installer, `a0lite/install.py`, and the plugin's suite, in
  `a0lite/tests/`, sit outside that folder.
- **Names shared with chattr:** `URL_VAR` and `NAME_VAR` in `chattr.py` are `CHATTR_MCP_URL` and
  `CHATTR_NAME`. They are the `mcp_env_var` and `mcp_name_env_var` that `[agents.a0lite]` in
  `config.toml` gives to `wrapper.py`'s `proxy_env` injection mode. `SERVER` in `chattr.py` is
  `chattr`, the value of `MCP_SERVER_NAME` in `agents.py`. Because the plugin imports no module of this
  repository outside `a0lite/chattr/`, both sides hold these names as literals. `a0lite/tests/test_chattr.py` checks the
  plugin's literals against chattr's loaded config and against `agents.py`.
- **Server entry:** an `@after("core.config.load")` hook acts when `CHATTR_MCP_URL` is set. It adds
  `mcp.servers.<SERVER>`, set to `{"url": <CHATTR_MCP_URL>}`, to the config a0lite has loaded. It
  adds the entry in memory, by `setdefault`, so a user's own entry under that name wins. Nothing is
  written to a0lite's `config.json`. a0lite's MCP plugin lists the server's tools as
  `mcp_<SERVER>_<tool>`.
- **Prompt section:** an `@after("extensions.agent.sections")` hook also acts when `CHATTR_MCP_URL`
  is set. It adds a section keyed `chattr`. The section names the chat name from `CHATTR_NAME`, or
  `a0lite` where that is unset, and names the `mcp_<SERVER>_*` tools. It also carries the
  `instructions` of the server's MCP `initialize` reply, fetched through the proxy, because MCP
  clients that take only tools drop them. The section is computed once per chat and kept in
  `chat.meta` under `chattr.section`, so the prompt stays cacheable.
- **Sub-agents:** an `@after("extensions.terminal.spawn")` hook removes `CHATTR_MCP_URL` and
  `CHATTR_NAME` from the environment of every shell the agent opens.
- **Install:** `a0lite/install.py` copies `a0lite/chattr/` to
  `<a0home>/config/.a0lite/plugins/chattr/chattr`, where `<a0home>` is `--a0home`, by default
  `~/.a0lite`. It first removes `plugins/chattr` whole. It copies with `shutil.copytree`, ignoring
  `__pycache__`. It then sets the copy's `plugin.json` `version` to the checkout's short commit
  hash, followed by `-dirty` when `git status --porcelain a0lite/chattr` lists anything, and writes
  that file back as indented JSON. With `--uninstall`, it removes `plugins/chattr` and nothing
  else. With `--dry-run`, it prints what it would remove and copy, and changes nothing. a0lite's
  own `/plugins install` is not used for this, because it takes a GitHub repository whose root
  holds `plugin.json`.
- **Runner targets:** `just install-a0lite` and `just uninstall-a0lite` run `a0lite/install.py`,
  without and with `--uninstall`, and pass their arguments on. `just test-a0lite` runs
  `a0lite/tests/test_chattr.py` under the Python of the a0lite at `A0LITE_SRC`, by default
  `~/.a0lite/app`. Where that a0lite, its Python or the MCP plugin at `MCP_PLUGIN` is absent, the
  target prints a line naming the suite and the absent dependency and runs nothing. The target
  is the one home of those defaults and of the suite's import path. It exports `A0LITE_SRC`,
  `MCP_PLUGIN` and `CHATTR_SRC`, which defaults to this checkout. It sets `PYTHONPATH` to
  a0lite's `a0lite/` directory, then `a0lite/chattr/extensions`, then `CHATTR_SRC`, from which
  the suite imports `mcp_proxy`, `agents` and `config_loader`. The suite changes no `sys.path`.
  `just test` does not collect it.
```

**Becomes:**

```markdown
## a0lite plugin

The plugin runs inside a0lite's process, from a0lite's plugin directory. It imports no module of
this repository outside `a0lite/chattr/`.

- **The installable unit:** a0lite loads a plugin from a folder named `<author>/<repo>` under a
  config root's `plugins/`, so `a0lite/chattr/` is the unit that gets installed. As tracked files
  it holds only `plugin.json`, whose `name` is `chattr/chattr`, and `extensions/chattr.py`. In
  particular it holds no `install.py`, because a0lite's own plugin installer runs the `install.py`
  of a plugin folder. The installer, `a0lite/install.py`, and the plugin's suite, in
  `a0lite/tests/`, sit outside that folder.
- **Names shared with chattr:** `URL_VAR` and `NAME_VAR` in `chattr.py` are `CHATTR_MCP_URL` and
  `CHATTR_NAME`. They are the `mcp_env_var` and `mcp_name_env_var` that `[agents.a0lite]` in
  `config.toml` gives to `wrapper.py`'s `proxy_env` injection mode. `SERVER` in `chattr.py` is
  `chattr`, the value of `MCP_SERVER_NAME` in `agents.py`. Both sides hold these names as
  literals. `a0lite/tests/test_chattr.py` checks the plugin's against chattr's loaded config and
  against `agents.py`.
- **Server entry:** an `@after("core.config.load")` hook acts when `CHATTR_MCP_URL` is set. It adds
  `mcp.servers.<SERVER>`, set to `{"url": <CHATTR_MCP_URL>}`, to the config a0lite has loaded. It
  adds the entry in memory, by `setdefault`, so a user's own entry under that name wins. Nothing is
  written to a0lite's `config.json`. a0lite's MCP plugin lists the server's tools as
  `mcp_<SERVER>_<tool>`.
- **Prompt section:** an `@after("extensions.agent.sections")` hook also acts when `CHATTR_MCP_URL`
  is set. It adds a section keyed `chattr` that states only what the plugin knows:
  - the chat name, from `CHATTR_NAME`, or `a0lite` where that is unset, stated as assigned, so
    that the model chooses no other name and calls no `chat_claim`, whatever the server's
    instructions say about names;
  - the `mcp_<SERVER>_*` tool names;
  - that the identity proxy fills in the sender.

  How and where to reply is left to the server's instructions. The section carries them after its
  own text: the `instructions` of the server's MCP `initialize` reply, fetched through the proxy,
  because MCP clients that take only tools drop them. A section that carries them is kept in
  `chat.meta` under `chattr.section` for the rest of the chat, so the prompt stays cacheable. A
  section built without them, because the fetch failed, serves that turn only and is not kept, so
  the next turn fetches again.
- **Sub-agents:** an `@after("extensions.terminal.spawn")` hook removes `CHATTR_MCP_URL` and
  `CHATTR_NAME` from the environment of every shell the agent opens.
- **Install:** `a0lite/install.py` installs `a0lite/chattr/` as
  `<a0home>/config/.a0lite/plugins/chattr/chattr`. `<a0home>` is `--a0home`; by default it is
  `A0LITE_HOME`, else `~/.a0lite`, as a0lite resolves its own home. The installer prints the
  absolute paths it acts on.
  - Before it changes anything, an install, dry run included, reads the version: the checkout's
    short commit hash, followed by `-dirty` when `git status --porcelain a0lite/chattr` lists
    anything. Where git fails, the installer prints git's stderr or the error, exits non-zero and
    changes nothing.
  - It then removes `<a0home>/config/.a0lite/plugins/chattr` whole, copies the plugin there
    without `__pycache__`, and sets the copy's `plugin.json` `version`.
  - With `--uninstall`, it removes `<a0home>/config/.a0lite/plugins/chattr` and nothing else.
  - With `--dry-run`, it prints what it would remove and copy, and changes nothing.

  a0lite's own `/plugins install` is not used for this, because it takes a GitHub repository whose
  root holds `plugin.json`.
- **Runner targets:** `just install-a0lite` and `just uninstall-a0lite` run `a0lite/install.py`,
  without and with `--uninstall`, and pass their arguments on. `just test-a0lite` runs
  `a0lite/tests/test_chattr.py` under the Python of an installed a0lite, which needs a0lite's MCP
  plugin too.
  - The target holds the defaults for where a0lite, its MCP plugin and this checkout are. It
    derives a0lite's from `A0LITE_HOME` as the installer does. `A0LITE_SRC`, `MCP_PLUGIN` and
    `CHATTR_SRC` override them.
  - Where a0lite, its Python or the MCP plugin is absent, the target prints a line naming the
    suite and the absent dependency, and exits non-zero. A gate that names `test-a0lite`
    therefore fails, instead of passing without the suite.
  - The target sets the suite's `PYTHONPATH` to a0lite's code, the plugin's `extensions/` and
    `CHATTR_SRC`, from which the suite imports `mcp_proxy`, `agents` and `config_loader`. The suite
    changes no `sys.path`.

  `just test` does not collect the suite.
```

### [ARCHITECTURE.md Product name in stored state](ARCHITECTURE.md#product-name-in-stored-state)

**As it stands:**

```markdown
- the release archive that `build_release.py` writes, `chattr-<version>.zip`, whose top directory
  is `chattr-<version>`. `.gitignore` ignores `chattr-*.zip`.
```

**Becomes:**

```markdown
- the release archive that `build_release.py` writes, `chattr-<version>.zip`, whose top directory
  is `chattr-<version>`. `.gitignore` ignores `chattr-*.zip`;
- the a0lite plugin's name, `chattr/chattr`, which is also the folder under a0lite's `plugins/`
  that `a0lite/install.py` installs it in;
- the `chat.meta` key under which the a0lite plugin keeps its prompt section, `chattr.section`.
```

## Code delta

### [SPEC.md a0lite integration](SPEC.md#a0lite-integration)

**CODE:** In `a0lite/chattr/extensions/chattr.py`, `URL_VAR` and `NAME_VAR` become `CHATTR_MCP_URL`
and `CHATTR_NAME`. A module constant `SERVER = "chattr"` becomes the one home of the server key
in the file. `chattr_server` adds the entry under `SERVER`, and `section` builds the tool names
`mcp_{SERVER}_*` and `mcp_{SERVER}_chat_send` from it. The section's prose names the chat as
chattr. The module docstring and the `chattr_server` docstring use chattr's names and the new
variable names. In `a0lite/chattr/plugin.json`, the `description` names chattr instead of
agentchattr. The renames change nothing else in the plugin's behavior. This entry also keeps SPEC.md "Product
name", MCP server, true for the a0lite entry. Done means `git grep -n -i agentchattr -- a0lite`
prints nothing. Before this change it prints 26 lines: 11 in `chattr.py`, 1 in `plugin.json` and
14 in `test_chattr.py`.

`section` states only what ARCHITECTURE.md "a0lite plugin", Prompt section, gives it. It says the
chat name is assigned, so the model chooses no other and calls no `chat_claim`. It names the
`mcp_{SERVER}_*` tools, and says the proxy fills in the sender. Its sentence telling the model when
and where to answer goes; the server's instructions carry that rule. The section names no tool
other than `mcp_{SERVER}_chat_send` by its full `mcp_` name. `chattr_section` calls `chat.update`
only when `server_instructions` returned non-empty text; otherwise it uses the section for that
call alone.

**TEST:** All of these tests are in `a0lite/tests/test_chattr.py`, the standalone suite that
`just test-a0lite` runs. They use its existing fixtures: the in-process fake MCP server
`Upstream`, a0lite imported through the `PYTHONPATH` that `just test-a0lite` sets, and the MCP
plugin loaded by file path from `MCP_PLUGIN`.

- *Changes the suite's setup; no test content.* The suite mutates no `sys.path`. It drops the
  module-top `sys.path[:0] = [...]` and the `sys.path.insert` in `test_through_proxy`, and imports
  `chattr`, a0lite's modules, `mcp_proxy`, `agents` and `config_loader` through the `PYTHONPATH`
  that `just test-a0lite` sets. The suite reads no default for `A0LITE_SRC`, `MCP_PLUGIN` or
  `CHATTR_SRC`, because the target exports all three. A run missing any of them exits non-zero
  with a message naming the variable and `just test-a0lite`. The suite reads `CHATTR_SRC` only as
  the root it passes to `load_config`. The `AGENTCHATTR` override and its default
  `HERE.parents[2] / "agentchattr"` are deleted; `CHATTR_SRC` replaces them. The fake server's
  `INSTRUCTIONS` becomes `"chattr: be kind."` for the rename, not for coverage. The docstring names
  chattr's variables, and its run line names `just test-a0lite`.
- *New: `test_names_match_wrapper`.* It shows that the plugin reads the variables the wrapper sets,
  as ARCHITECTURE.md "a0lite plugin", Names shared with chattr, states. Tier: unit, on the
  interface between two processes. Oracle: the two names that
  `config_loader.load_config(CHATTR_SRC)["agents"]["a0lite"]` gives as `mcp_env_var` and
  `mcp_name_env_var`. It compares them with `chattr.URL_VAR` and `chattr.NAME_VAR`. Setup:
  everything real, with nothing faked. Fails on: a plugin still reading `AGENTCHATTR_MCP_URL` or
  `AGENTCHATTR_NAME`, while the wrapper exports `CHATTR_*`. The plugin would then silently do
  nothing. No other test reads the variable names from outside the plugin. A wrong server key is
  caught by `test_specs` and `test_through_proxy` instead. This test runs only where
  `just test-a0lite` finds a0lite installed, so `just test` does not guard a rename of these
  variables on chattr's side. Only `just test-a0lite`, run on a machine with a0lite installed,
  guards it. `main()` calls this test first, before `test_spawn_strips`; it needs no server.
- *Changes `test_specs`.* The expected server key becomes `agents.MCP_SERVER_NAME`, in place of the
  hand-copied `"agentchattr"`. The user's own entry under that key still wins. The behavior is
  SPEC.md "a0lite integration", Under the wrapper and Outside the wrapper. Its tier, setup and the
  wrong implementations it fails on are unchanged.
- *Changes `test_through_proxy`.* It looks the tool up as `mcp_{MCP_SERVER_NAME}_chat_send` and
  drops the server by `MCP_SERVER_NAME`. After `mcp.ensure()`, it builds the prompt section with
  `chattr.section("a0lite-2", "")`. It takes every match of `\bmcp_\w+\b(?!\*)` in the section
  text, which leaves out the `mcp_chattr_*` wildcard. It asserts that
  `mcp_{MCP_SERVER_NAME}_chat_send` is among the matches, and that every match is a key of
  `mcp.cache`. The behavior is SPEC.md "a0lite integration", Under the wrapper:
  the system prompt names the tools the agent has. Oracle: the tool names a0lite's MCP plugin
  registered from the live proxy. Fails on: a section still naming `mcp_agentchattr_chat_send`
  after the server key changed. The model would then be told to call tools that do not exist. No
  other test reads the section's tool names.
- *Changes `test_section`.* Its assertion on the exact phrase `"Your chat name is a0lite-2"`
  becomes `"a0lite-2" in text`, because this entry rewrites the section's prose. The phrase was a
  pin on wording. Its other assertions, its tier and its setup are unchanged. It still fails on a
  section that leaves out the chat name or the server's instructions, or that appears outside the
  wrapper.
- *New: `test_section_kept_only_with_instructions`.* The behavior is ARCHITECTURE.md "a0lite
  plugin", Prompt section: a section built without the server's instructions is not kept. Tier:
  unit. Setup:
  - `chat.meta` has no `chattr.section`.
  - `CHATTR_MCP_URL` names a loopback port no server listens on. The test takes that port by
    binding a socket to port 0 and closing it.

  It makes three calls to `chattr.chattr_section`:
  1. The first asserts that `call.result["chattr"]` exists, holds the chat name and lacks
     `INSTRUCTIONS`, and that `chat.meta` has no `chattr.section`.
  2. It then points `CHATTR_MCP_URL` at the live `Upstream` and calls again. It asserts that the
     result carries `INSTRUCTIONS` and that `chat.meta` holds it.
  3. It points `CHATTR_MCP_URL` back at the dead port and calls a third time. It asserts that the
     result still carries `INSTRUCTIONS`, so the kept section is served without a fetch.

  Oracle: `Upstream`'s `INSTRUCTIONS`. Fails on:
  - a hook that keeps a section built without the instructions, whose second call returns the
    cached text with no instructions;
  - a hook that adds no section when the fetch fails;
  - a hook that ignores `chattr.section` and rebuilds the section on every turn. `main()` calls it
  after `test_section`. The section's wording is not tested, because no consumer parses it.
- `test_spawn_strips` is unchanged. Through `chattr.URL_VAR` and `chattr.NAME_VAR`, it follows the
  renamed constants.

No pytest test changes. `tests/test_wrapper_proxy_env.py` already pins `CHATTR_MCP_URL` and
`CHATTR_NAME` on the wrapper side.

### [ARCHITECTURE.md a0lite plugin](ARCHITECTURE.md#a0lite-plugin)

**CODE:** Three changes carry the install mechanism and the runner targets.

- **`a0lite/install.py`:** a new stdlib-only Python module that does what ARCHITECTURE.md "a0lite
  plugin", Install, states:
  - It removes `plugins/chattr` and copies `a0lite/chattr/` with
    `shutil.copytree(..., ignore=shutil.ignore_patterns("__pycache__"))`.
  - It sets `plugin.json`'s `version` from `git rev-parse --short HEAD`, adding `-dirty` when
    `git status --porcelain a0lite/chattr` lists anything. It runs both git commands in the
    checkout, and writes the file with `json.dumps(meta, indent=1)`.
  - It takes `--a0home` (default `A0LITE_HOME`, else `~/.a0lite`), `--uninstall` and
    `--dry-run`. It resolves the home to an absolute path, and prints each removal and copy it
    makes or would make.
  - An install, its dry run included, reads the version before it removes anything;
    `--uninstall` reads none. A git failure, a missing
    `git` executable included, prints git's stderr or the error, exits 1 and changes nothing.

  It locates the checkout from its own path.
- **`justfile`:** it gains `install-a0lite *args` and `uninstall-a0lite *args`, both with
  `[positional-arguments]`, which run `.venv/bin/python a0lite/install.py`, the second with
  `--uninstall`. It also gains `test-a0lite`. That target takes a0lite's home as
  `${A0LITE_HOME:-${HOME}/.a0lite}`, and resolves `A0LITE_SRC` as `<home>/app` and `MCP_PLUGIN` as
  `<home>/config/.a0lite/plugins/malaga82/a0_mcp_plugin`, each unless set. Where
  `<A0LITE_SRC>/a0lite`, `<A0LITE_SRC>/.venv/bin/python` or the MCP plugin folder is absent, it
  prints `a0lite/tests/test_chattr.py: <dependency> absent` to stderr and exits 1. Otherwise
  it runs the suite under that Python and exits with the suite's status. Before the run it
  exports `A0LITE_SRC`, `MCP_PLUGIN` and `CHATTR_SRC`, which defaults to `{{justfile_directory()}}`.
  It also exports
  `PYTHONPATH=<A0LITE_SRC>/a0lite:{{justfile_directory()}}/a0lite/chattr/extensions:<CHATTR_SRC>`. Each recipe has a comment line above it, as the existing recipes do. The recipe
  body follows the shell house style of `devpro:shell-dsl-coder`: braced variables, `[[ ]]` tests,
  and `printf` for data.
- **`README.md`** (this bullet is `devpro:tech-writer`'s to execute):
  - A new "### a0lite" subsection under "## Advanced setup" states what someone installing the
    plugin needs. They need a0lite 0.21 or later, and a0lite's MCP plugin, installed in a0lite with
    `/plugins install malaga82/a0-mcp-plugin`. `just install-a0lite`, run in this checkout,
    installs the plugin; that needs `just` and the `.venv`, as "Running tests" describes. New a0lite
    sessions pick it up. `python wrapper.py a0lite` launches the agent. `just uninstall-a0lite`
    removes the plugin.
  - That subsection is written as numbered steps, like its sibling setup sections. It also states
    these facts:
    - The chattr server must be running before `python wrapper.py a0lite`.
    - The `just` targets are POSIX-only, because they run `.venv/bin/python`.
    - The plugin installs from a git checkout only.
    - Rerunning `just install-a0lite` is how to update the plugin, and it replaces the installed
      folder whole.
    - Where the plugin lands, `<a0home>/config/.a0lite/plugins/chattr/chattr`, so a reader can
      verify the install.
    - `--a0home` and `--dry-run` pass through the targets, and the home defaults to `A0LITE_HOME`,
      else `~/.a0lite`.
  - The README intro's list of agents chattr runs includes a0lite.
  - The "Requirements" bullet for `just` covers installing the a0lite plugin as well as tests.
  - The "Key files" table gains a row for `a0lite/chattr/`, the a0lite plugin.
  - "Running tests" gains a sentence on `just test-a0lite`: what it runs, that it needs an
    installed a0lite and its MCP plugin, and that it fails, naming what is missing, when either is
    absent. It does not restate the defaults.

**TEST:** These tests are in one new pytest file, `tests/test_a0lite_install.py`, a
`unittest.TestCase` like its neighbours. `just test` collects it. Tier: integration. Each test
runs the shipped command line, `sys.executable a0lite/install.py`, as a subprocess against an
`--a0home` in a `tempfile.TemporaryDirectory`, the setup the suite's other tests use. Each run
follows the subprocess conventions of `tests/test_chosen_name.py`: `stdin=DEVNULL`,
`capture_output`, `text`, `encoding="utf-8"` and a timeout. It asserts exit status 0, with stderr
quoted in the failure message, except where a test expects a failure. Nothing is faked. The file's
run time is nine short subprocesses, none longer than a file copy and two git calls.

- *New: install replaces the whole folder and leaves out caches.* The behavior is ARCHITECTURE.md
  "a0lite plugin", Install: it removes `plugins/chattr` whole and copies without `__pycache__`.
  Setup:
  - The test pre-creates `<a0home>/config/.a0lite/plugins/chattr/stale/x`.
  - The test puts one probe file in the checkout's `a0lite/chattr/extensions/__pycache__/`,
    creating that directory where it is absent. Through `addCleanup`, it deletes its probe file.
    It then removes `__pycache__/` only if the test created it and it is now empty, because a
    concurrent import may have added a `.pyc`. Git ignores `__pycache__/`, so the probe leaves
    the dirty check unchanged.

  It asserts these facts after the install:
  - `plugins/chattr/stale` is gone.
  - The relative file set under `plugins/chattr/chattr`, every file counted, equals the file set
    under the checkout's `a0lite/chattr`, read at test time, minus every `__pycache__` path. The
    installed side is not filtered, so a copied probe makes the sets differ.
  - The copied `plugin.json` equals the source's in every key but `version`.
  - That `version` equals the output of `git rev-parse --short HEAD`, followed by `-dirty`
    exactly when `git status --porcelain a0lite/chattr` prints anything. The test runs both
    commands in the checkout at test time.

  Oracle: the checkout's tree and the rule ARCHITECTURE.md "a0lite plugin", Install, states, read
  through git at test time. Fails on:
  - a copy merged over the old folder, which leaves `stale`;
  - a copy that carries `__pycache__`;
  - a missing version stamp;
  - a stamp that is always or never `-dirty`, or that reads the whole tree's status instead of
    `a0lite/chattr`'s;
  - a copy one level too shallow, into `plugins/chattr` itself.

  A dirty `a0lite/chattr` is deliberately not set up, because doing so would edit the shared
  checkout. The test covers whichever state the checkout is in.
- *New: `--uninstall` removes only the plugin's folder.* The behavior is ARCHITECTURE.md "a0lite
  plugin", Install. Setup: an install, and a pre-created
  `plugins/malaga82/a0_mcp_plugin/plugin.json`. It asserts that after `--uninstall`,
  `plugins/chattr` is gone and the MCP plugin's file is unchanged. Oracle: the files the test
  created. Fails on: an uninstall that removes `plugins/` or the a0lite config root.
- *New: `--dry-run` changes nothing.* The behavior is ARCHITECTURE.md "a0lite plugin", Install.
  Setup: an `--a0home` holding a pre-created stale `plugins/chattr/stale/x`. It asserts that the
  exit status is 0, that the `--a0home` tree is identical before and after (relative paths and file
  contents), and that stdout names `plugins/chattr/chattr`. Oracle: the tree before the run. Fails
  on: a dry run that removes or copies anything.
- *New: a git failure changes nothing.* The behavior is ARCHITECTURE.md "a0lite plugin", Install:
  where git fails, the installer exits non-zero and changes nothing. Setup:
  - An install leaves `plugins/chattr/chattr` in place.
  - The installer then runs with `GIT_DIR` set to an empty directory under the temporary home,
    which makes every git call fail.

  It runs the installer that way twice, once plain and once with `--dry-run`. For each run it
  asserts these facts:
  - The exit status is non-zero.
  - stderr holds git's `not a git repository` message.
  - The `--a0home` tree is identical before and after.

  Oracle: the tree before the run, and git's own message. Fails on:
  - an installer that removes the old install before reading the version;
  - one that hides git's message;
  - a dry run that returns before reading the version. This test's run helper
  accepts a non-zero status where the test expects one.
- *New: the home defaults to `A0LITE_HOME`, else `~/.a0lite`.* The behavior is ARCHITECTURE.md
  "a0lite plugin", Install. Both cases run the installer with no `--a0home`, with `HOME` set to a
  second temporary directory, and with the working directory set to a third. That keeps a wrong
  default away from the user's real a0lite and out of the checkout.
  - With `A0LITE_HOME` set to the temporary home, it asserts that the plugin is installed under
    `<A0LITE_HOME>/config/.a0lite/plugins/chattr/chattr`, and that nothing exists under
    `<HOME>/.a0lite`.
  - With `A0LITE_HOME` removed from the environment, it asserts that the plugin is installed under
    `<HOME>/.a0lite/config/.a0lite/plugins/chattr/chattr`.

  Oracle: the directories the test created. Fails on:
  - a default that ignores `A0LITE_HOME`;
  - a fallback that reads an unset `A0LITE_HOME` as empty, and installs under the working
    directory;
  - a fallback that raises `KeyError`.

Two behaviors are deliberately untested. The printing of absolute paths is a nit with no consumer.
The absent-dependency path of `just test-a0lite` is a recipe, and the package's done-line runs it
instead.

No existing test is made obsolete or changed.
