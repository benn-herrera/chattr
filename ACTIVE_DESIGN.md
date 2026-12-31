# The chattr changeover: rename from agentchattr, and no links to the original project

People running chattr, and the agents connected to it, see one product name, `chattr`. That name
is on the page, in the room title's default, in the MCP server name agents connect under, in the
tag the wrapper puts on text it types into agent sessions, and in the environment variables,
tmux sessions and files that chattr reads and writes. The page and the server no longer link to
the project chattr was forked from, or check its releases: the Discord link, the "Support
development" link and the update pill are gone. The README keeps its credit line to the original
project. Agents connected before the change reconnect afterwards. State kept under the old names
is not carried over: each entry says what happens to it.

The preceding is a summary of the detailed design below. Summaries are unavoidably lossy. The summary text is not to be consistency checked. The design is authoritative.

## SPEC delta

### [SPEC.md, Web UI on a phone](SPEC.md#web-ui-on-a-phone)

**As it stands:**

```markdown
- **Header and composer:** the agent status indicators scroll horizontally on a row of their own
  below the header's first row. The Discord link, the sender label and the keyboard-shortcut hint
  are not shown.
```

**Becomes:**

```markdown
- **Header and composer:** the agent status indicators scroll horizontally on a row of their own
  below the header's first row. The sender label and the keyboard-shortcut hint are not shown.
```

**As it stands:**

```markdown
  button, its choose-a-role button and the copy buttons of its code blocks; a job message's
  actions; a channel's row actions; and, outside the phone layout, the header's Discord link, whose
  item is the header's logo and title. The channel bar's add-channel button and a custom role's
```

**Becomes:**

```markdown
  button, its choose-a-role button and the copy buttons of its code blocks; a job message's
  actions; and a channel's row actions. The channel bar's add-channel button and a custom role's
```

### [SPEC.md, Server bind address](SPEC.md#server-bind-address)

**As it stands:**

```markdown
option of `run.py`, or the environment variable `AGENTCHATTR_HOST`, replaces that host for one
```

**Becomes:**

```markdown
option of `run.py`, or the environment variable `CHATTR_HOST`, replaces that host for one
```

### [SPEC.md, Mention notifications](SPEC.md#mention-notifications)

**As it stands:**

```markdown
`[agentchattr] mentioned in `, followed by every place the agent was mentioned since its last
notification. A channel reads `#<channel>` and a job thread reads `job <id>`. The places come in
the order they were first mentioned, each named once, separated by `, `, with ` and ` before the
last: `[agentchattr] mentioned in #chattr-dev`, `[agentchattr] mentioned in #a, #b and job 12`.
```

**Becomes:**

```markdown
`[chattr] mentioned in `, followed by every place the agent was mentioned since its last
notification. A channel reads `#<channel>` and a job thread reads `job <id>`. The places come in
the order they were first mentioned, each named once, separated by `, `, with ` and ` before the
last: `[chattr] mentioned in #chattr-dev`, `[chattr] mentioned in #a, #b and job 12`.
```

**As it stands:**

```markdown
Every text the wrapper types into an agent's CLI starts with `[agentchattr] `, except a direct
```

**Becomes:**

```markdown
Every text the wrapper types into an agent's CLI starts with `[chattr] `, except a direct
```

**As it stands:**

```markdown
job-conversion request begins `[agentchattr] conversion request in #<channel>: `, followed by its
```

**Becomes:**

```markdown
job-conversion request begins `[chattr] conversion request in #<channel>: `, followed by its
```

### SPEC.md, Product name

```markdown
## Product name

The product is named `chattr`, and that is the one name it presents.

- **Page and room:** the web page's title is `chattr`, and so is the room title's default. A room
  title set to an empty value becomes `chattr`.
- **MCP server:** the chat server's MCP server is named `chattr`. So is the entry a wrapper writes
  for that server into an agent's MCP configuration, which is the name the agent's chat tools are
  listed under.
- **Environment variables:** every environment variable through which `run.py`, `wrapper.py` and
  `wrapper_api.py` take chattr's own settings begins `CHATTR_`. So does every variable the shipped
  `config.toml` has a wrapper set for the agent it launches.
- **tmux sessions:** on Mac and Linux, `wrapper.py` runs an agent in a tmux session named `chattr-`
  followed by the agent's name. Where `CHATTR_REPO_SLUG` is set to a non-empty value, the slug and
  a hyphen come between them, as `chattr-project-a-codex`.
- **Links in the interface:** no link in the web UI leads to a site of the project chattr was
  forked from, its community or its funding. The README credits that project.
```

## ARCHITECTURE delta

### [ARCHITECTURE.md, Responsive layout](ARCHITECTURE.md#responsive-layout)

**As it stands:**

```markdown
  `#room-subtitle` no space. It hides `.discord-pill`, `#sender-label` and `.input-hint`,
  and moves `#agent-status` to a horizontally scrolling second header row. It makes the mention
```

**Becomes:**

```markdown
  `#room-subtitle` no space. It hides `#sender-label` and `.input-hint`,
  and moves `#agent-status` to a horizontally scrolling second header row. It makes the mention
```

**As it stands:**

```markdown
  `.convert-job-pill`, `.bubble-role` and `.code-copy-btn` under a `.message`; `.job-msg-actions`
  under a `.job-msg`; `.channel-sidebar-row-actions` under a `.channel-sidebar-row`; `.discord-pill`
  under `.header-left`. One delegated listener in `chat.js`, active while `(hover: none)` matches,
  sets that class on the tapped `.message`, `.job-msg`, `.channel-sidebar-row` or `.header-left` and
  clears it from every other one when the user taps elsewhere. The same blocks apply the hover
```

**Becomes:**

```markdown
  `.convert-job-pill`, `.bubble-role` and `.code-copy-btn` under a `.message`; `.job-msg-actions`
  under a `.job-msg`; and `.channel-sidebar-row-actions` under a `.channel-sidebar-row`. One
  delegated listener in `chat.js`, active while `(hover: none)` matches, sets that class on the
  tapped `.message`, `.job-msg` or `.channel-sidebar-row` and clears it from every other one when
  the user taps elsewhere. The same blocks apply the hover
```

**As it stands:**

```markdown
  `touch-revealed` class — `.message`, `.job-msg`, `.channel-sidebar-row`, `.header-left` — it
```

**Becomes:**

```markdown
  `touch-revealed` class — `.message`, `.job-msg`, `.channel-sidebar-row` — it
```

### [ARCHITECTURE.md, Server bind address](ARCHITECTURE.md#server-bind-address)

**As it stands:**

```markdown
  `AGENTCHATTR_HOST`. That write is how the option wins over the variable. For every flag in
```

**Becomes:**

```markdown
  `CHATTR_HOST`. That write is how the option wins over the variable. For every flag in
```

**As it stands:**

```markdown
  `AGENTCHATTR_HOST` row's kind is `str`: the value is stored verbatim, neither resolved as a path
```

**Becomes:**

```markdown
  `CHATTR_HOST` row's kind is `str`: the value is stored verbatim, neither resolved as a path
```

### [ARCHITECTURE.md, Mention notifications](ARCHITECTURE.md#mention-notifications)

**As it stands:**

```markdown
- **One home for the tag:** `NOTIFICATION_TAG` in `agents.py` holds `[agentchattr]`, and no other
```

**Becomes:**

```markdown
- **One home for the tag:** `NOTIFICATION_TAG` in `agents.py` holds `[chattr]`, and no other
```

### ARCHITECTURE.md, Product name in stored state

```markdown
## Product name in stored state

The code puts the product name, `chattr`, in these names of state that outlives a run:

- the browser `localStorage` keys that the page's scripts read and write, each prefixed
  `chattr-`;
- the message log in the data directory, `chattr_log.jsonl`;
- the tmux paste buffers that `inject` in `wrapper_unix.py` creates and deletes, prefixed
  `chattr-inject-`;
- the export download, `chattr-export-<timestamp>.zip`, and its manifest's `product` field,
  `chattr`;
- the release archive that `build_release.py` writes, `chattr-<version>.zip`, whose top directory
  is `chattr-<version>`. `.gitignore` ignores `chattr-*.zip`.

State named for what it holds, such as `settings.json` and `jobs.json` in the data directory,
carries no product name.
```

## Code delta

### [SPEC.md, Mention notifications](SPEC.md#mention-notifications)

**CODE:** `NOTIFICATION_TAG` in `agents.py` becomes `"[chattr]"`. Nothing else in the product
code writes the tag, so the notification line, every tagged prompt `_prompts_for` in
`wrapper.py` builds, and the MCP instructions' sentence about tagged text and their example line in
`mcp_bridge.py` all follow from that one value. The README's notification passages (the "How it
works" example, the notification paragraphs under the mention section, the direct-command
paragraph and the MCP-instructions paragraph) write `[chattr]` in place of `[agentchattr]`. This
also implements the `ARCHITECTURE.md, Mention notifications` entry.

This replaces the tag outright: the wrapper accepts no alternative and types no second form.
Consequence outside the repository: a wrapper started before the change keeps typing
`[agentchattr]`, and an agent session started before it holds MCP instructions that name
`[agentchattr]`. Each picks up `[chattr]` only once the operator restarts it after the change is
deployed. Part 3 of the `SPEC.md, Product name` code entry lists that and the other operator
actions.

**TEST:**

- Changes `tests/test_keep_every_tag.py`: its three expected lines become
  `[chattr] mentioned in #dev`, `[chattr] mentioned in job 3` and
  `[chattr] mentioned in #mining, #christmas and job 3`. Behavior shown: SPEC.md "Mention
  notifications", the notification line's form. Tier: unit, as it stands. Oracle: the SPEC
  statement's literal form. The tag is read by agents, so its form is the contract and a literal
  pin is protection, not a checksum. Setup unchanged. Fails on: the tag left as `[agentchattr]`,
  or written without its brackets.
- Changes `tests/test_direct_commands.py`: the assertion that the first typed text starts with
  `[agentchattr] mentioned in #dev` builds its expected prefix as
  `f"{NOTIFICATION_TAG} mentioned in #dev"`, importing `NOTIFICATION_TAG` from `agents`, so
  `tests/test_keep_every_tag.py` is the one test pinning the tag's literal form. Behavior shown,
  unchanged: SPEC.md "Mention notifications", where a direct command and a mention are queued
  together, the notification line is typed first, with the role and rules appended. Setup
  unchanged. Fails on: the watcher dropping or reordering the notification line. It no longer
  changes when the tag's text changes.
- No new test.

### SPEC.md, Product name

**CODE:** Three changes, each implementing the section this design adds. This entry also
implements the `SPEC.md, Server bind address` and `ARCHITECTURE.md, Server bind address`
entries.

**1. The rename.** The reference search `git grep -n -i agentchattr -- ':!ACTIVE_*'` lists 321 lines in 73 files
before the change. Every one of them is renamed except `README.md` line 3, the credit line, which
stays exactly as it is, and `ROADMAP.md`, which is not one of this design's targets. The entries
for SPEC.md, ARCHITECTURE.md and the stored-state names set the text of those sites. Every other
site is renamed by this mapping:

| Before | After |
| --- | --- |
| `AGENTCHATTR_` (environment variable names and the `_AGENT_OVERRIDE_PREFIX` value) | `CHATTR_` |
| `agentchattr_agent_` (lowercase variable name in a test) | `chattr_agent_` |
| `[agentchattr]` | `[chattr]` |
| `agentchattr` and `Agentchattr`, anywhere else (identifiers, strings, comments, prose) | `chattr` |

The renamed sites include, by kind:

- **Page and room:** `<title>`, the logo's `alt`, the default `#room-title` text and the
  `#setting-subtitle` tooltip in `static/index.html`. In `app.py`: `room_settings["title"]`'s
  default and the `update_settings` fallback for an empty title, plus the `FastAPI` title.
- **MCP server name:** `SERVER_NAME` in `wrapper.py`, which names the entry that
  `_write_json_mcp_settings`, `_write_claude_mcp_config`, the kilo `env_content` payload and the
  codex `proxy_flag` template write, and which `_read_project_mcp_servers` drops from a project's
  `.mcp.json`. In `mcp_bridge.py`: the `FastMCP` name in `_create_server`, the opening word of
  `_MCP_INSTRUCTIONS`, and the tool docstrings that name the chat.
- **Environment variables:** every `_ENV_OVERRIDES` and `CLI_OVERRIDE_FLAGS` row in
  `config_loader.py` and its docstring, so `CHATTR_HOST`, `CHATTR_DATA_DIR`, `CHATTR_PORT`,
  `CHATTR_MCP_HTTP_PORT`, `CHATTR_MCP_SSE_PORT` and `CHATTR_UPLOAD_DIR`. `CHATTR_LOG_LEVEL` in
  `run.py`. `CHATTR_AGENT_<KEY>` and `CHATTR_REPO_SLUG` in `wrapper.py`. In `config.toml`'s
  `[agents.a0lite]`: `mcp_env_var = "CHATTR_MCP_URL"`, `mcp_name_env_var = "CHATTR_NAME"`, and the
  comment above the table.
- **tmux sessions:** `_build_tmux_session_name` in `wrapper.py` returns `chattr-<name>` and
  `chattr-<slug>-<name>`. The default session name in `run_agent` in `wrapper_unix.py` becomes
  `chattr-<agent>`, and the `_exact` docstring's example follows.
- **Start scripts:** the header comment of every script in `macos-linux/` and `windows/`, the
  `start "chattr server"` window title in the Windows scripts, the "API Agent Launcher" banner in
  `windows/start_api_agent.bat`, and the `-i` instruction text in the four Qwen scripts.
- **Messages and banners:** the 403 unknown-host message in `app.py`, and the `argparse`
  description, network warning and startup banner in `run.py`.
- **Comments and docstrings:** the remaining sites in `app.py`, `mcp_proxy.py`, `wrapper.py`,
  `wrapper_api.py`, `wrapper_unix.py`, `archive.py`, `config_loader.py`, `static/chat.js`,
  `static/core.js`, `static/store.js`, `static/style.css` and `static/mentions.js` (the
  browser-notification `tag`, `chattr-<id>`).
- **README.md:** the H1, the tmux reattach commands, the manual MCP registration examples
  (`claude mcp add chattr ...` and each `"chattr"` server key), the per-project isolation section
  with its environment variables and `./.chattr` example paths, the gang image's `alt`, and the
  prose.
- **Tests:** every test site the TEST part lists.

**2. Removals.** Each is deleted with every site that serves it. A site survives only where it is
shown to serve something else.

- **"Support development" link:** the `.channel-support` anchor in `static/index.html`; in
  `static/channels.js`, its relocation in `setChannelSidebarMode` and the `_updateSupportLabel`
  function with its two calls; in `static/style.css`, the `.channel-support` and
  `.support-label` rules, the `@container` query that collapses them, and the
  `#channel-sidebar-top .channel-support` rules; and `.channel-support` in the touch-target
  selector list in `static/mobile.css`. `.github/FUNDING.yml` is deleted.
- **Update pill and release check:** in `app.py`, `_version_cache`, `_VERSION_CACHE_TTL`,
  `_read_local_version`, `_detect_install_kind`, `_fetch_latest_release`, `_compare_versions`
  and the `/api/version_check` route. In `static/chat.js`, `checkForUpdate`, `dismissUpdate` and
  the `checkForUpdate()` call in the init sequence. In `static/index.html`, the `#update-pill`
  anchor. In `static/channels.js`, its relocation in `setChannelSidebarMode`. In
  `static/style.css`, the `.update-pill` rules and `#channel-sidebar-top .update-pill`. In
  `README.md`, the update-pill paragraph under "Notifications". `VERSION` stays:
  `build_release.py` reads it. The pill is removed, not repointed at another repository.
- **The containers those two leave empty:** `.channel-bar-right` in `#channel-bar`, and
  `#channel-sidebar-top` in the channel sidebar, held nothing but the link and the pill. Each is
  removed with its CSS (`.channel-bar-right`, `#channel-bar .channel-bar-right`,
  `#channel-sidebar-top`, `#channel-sidebar-top:empty`) and with the relocation block in
  `setChannelSidebarMode`. The comment on `body.channels-in-sidebar #channel-bar` stops naming
  them. `#channel-bar`'s grid drops its second, `auto` column, which held `.channel-bar-right`.
  `.channel-main` keeps `justify-content: center`, so the channel tabs centre across the bar's
  full width instead of the width left beside the removed pills.
- **README links to the original project's community:** the Discord badge in the badge line
  under the credit line, and the "Community" section. The other badges stay.

Every stylesheet or script in `static/` that any Code delta entry changes gets its `?v=` query in
`static/index.html` bumped, as ARCHITECTURE.md "Responsive layout" requires.

**3. What happens outside the repository.** No entry adds a compatibility mechanism. The
following state, kept outside the repository under the old names, is not read after the change.
Each remedy below is the operator's, taken after the change reaches the live board. None is a step
of this design's work.

- **Connected agents:** an agent connected under the MCP server name `agentchattr` reconnects
  through a wrapper started after the change, which registers the server as `chattr`. Harness
  permission rules that name the old server's tools, such as `mcp__agentchattr__*` in Claude
  Code, need the new name to apply again.
- **MCP configuration files a wrapper merges into:** `_write_json_mcp_settings` merges into an
  existing file. A file written before the change keeps its `agentchattr` entry, holding a token
  the server no longer accepts, beside the new `chattr` entry. These are the per-instance
  `<instance>-settings.json` files under the data directory's `provider-config/`, and every
  `mcp_settings_path` target in `config.toml` (`~/.gemini/config/mcp_config.json`,
  `.qwen/settings.json`, `~/.codebuddy/.mcp.json`, `~/.copilot/mcp-config.json`). The stale entry
  is deleted by hand, or the `provider-config/` directory is deleted, since wrappers rewrite it.
  A hand-registered `agentchattr` entry in a project's `.mcp.json` is no longer dropped when the
  wrapper merges project servers, so it joins the agent's configuration as a second,
  unauthenticated server until it is deleted or renamed by hand.
- **Environment variables:** an `AGENTCHATTR_*` variable set in a shell profile or launcher is
  ignored. It takes effect again once it is renamed to `CHATTR_*`.
- **The a0lite `chattr` plugin:** it lives outside this repository and reads
  `AGENTCHATTR_MCP_URL` and `AGENTCHATTR_NAME`. Until it reads `CHATTR_MCP_URL` and
  `CHATTR_NAME`, an a0lite instance launched by a wrapper gets no chat tools and no chat name.
- **tmux sessions:** a session named `agentchattr-<agent>` that is still running is not found by
  a wrapper started after the change. That wrapper starts `chattr-<agent>` beside it, and the old
  session is ended by hand.
- **Room title:** a data directory whose `settings.json` holds the title `agentchattr` keeps
  showing it until the title is changed in the settings bar. The live board's data directory
  holds that title.

**TEST:**

- Changes `tests/test_config_overrides.py`: every `AGENTCHATTR_*` name it sets, clears or asserts
  becomes the `CHATTR_*` name, including the module's list of variables it clears between tests.
  Behavior shown: SPEC.md "Server bind address" and "Product name", Environment variables. Tier:
  unit, as it stands. Oracle: the variable names those sections state, which users type, so a
  literal pin is the contract. Setup unchanged. Fails on: a row of `_ENV_OVERRIDES` or
  `CLI_OVERRIDE_FLAGS` left under the old name. Its path strings and comments that contain
  `agentchattr` are renamed by the mapping without changing what they assert.
- Changes `tests/test_log_level.py`: `AGENTCHATTR_LOG_LEVEL` becomes `CHATTR_LOG_LEVEL`. Same
  behavior and oracle. Fails on `run.py` still reading the old name.
- Changes `tests/test_wrapper_repo_sessions.py`: its `AGENTCHATTR_AGENT_*` inputs become
  `CHATTR_AGENT_*`, its lowercase case-sensitivity input becomes `chattr_agent_cwd`, and its
  `AGENTCHATTR_PORT` passthrough input becomes `CHATTR_PORT`. Every expected
  `_build_tmux_session_name` result becomes `chattr-…`, as `chattr-project-a-codex`,
  `chattr-codex` and `chattr-my-app-v2-codex`. Behavior shown: SPEC.md "Product name",
  Environment variables and tmux sessions. Oracle: the names that section states. Fails on: the
  override prefix or the session prefix left under the old name.
- Changes `tests/test_chosen_name.py`: the `AGENTCHATTR_AGENT_CWD` it passes to the wrapper
  subprocess becomes `CHATTR_AGENT_CWD`. Without that change the variable stops reaching
  the wrapper, and the test exercises a different working directory than it intends.
- Changes `tests/test_wrapper_proxy_env.py`: its `mcp_env_var` and `mcp_name_env_var` inputs and
  the expected environment become `CHATTR_MCP_URL` and `CHATTR_NAME`, matching the shipped
  `config.toml`. The names are inputs the wrapper copies through, so this keeps the test's
  inputs those of the shipped configuration and asserts nothing new.
- Changes `tests/test_identity_contract.py` and `tests/test_wrapper_mcp_config.py`: every
  `["mcpServers"]["agentchattr"]` lookup becomes `["mcpServers"]["chattr"]`, the project-servers
  fixture's unauthenticated `agentchattr` entry becomes `chattr` (so the test still shows the
  wrapper replacing that entry), the two expected codex flags become
  `mcp_servers.chattr.url="http://127.0.0.1:7777/mcp"`, and the `session_name` arguments become
  `chattr-claude-1`. Behavior shown: SPEC.md "Product name", MCP server. Oracle: the server name
  that section states, which agents' tool names are built from. Fails on: `SERVER_NAME` left as
  `agentchattr`, or one writer bypassing it.
- Changes `tests/test_room_name.py`: the expected default title becomes `chattr`, and its
  docstring follows the mapping. Behavior shown: SPEC.md "Product name", Page and room. Oracle:
  that statement. Fails on: the default title left as `agentchattr`.
- Changes `tests/test_tmux_exact_names.py`, `tests/test_archive_feature.py` and
  `tests/browser/phone_layout.py`: the session names `agentchattr-x` and `agentchattr-x-2`, the
  archive fixture's title, and the room titles the header test sets and restores become `chattr…`
  by the mapping. These values are arbitrary inputs, so what each test asserts is unchanged.
- No new test. The removals take jobs away and have nothing to prove, and a test asserting that
  a deleted route or element is absent shows nothing that the reference searches below do not.
  The rename and the removals, together with the `SPEC.md, Web UI on a phone` code entry and the
  applied SPEC and ARCHITECTURE deltas, are complete when these searches give these answers:
  - `git grep -n -i agentchattr -- ':!ROADMAP.md' ':!ACTIVE_*'` lists only `README.md:3`;
  - `git grep -n -i bcurts -- ':!ACTIVE_*'` lists only `README.md:3`;
  - `git grep -n -i -E 'discord\.gg|discord link|discord-pill|buymeacoffee|channel-support|support-label|update-pill|small update pill|update-dismiss|version_check|_read_local_version|_compare_versions|_version_cache|checkForUpdate|dismissUpdate|_updateSupportLabel|channel-bar-right|channel-sidebar-top|^## Community' -- ':!ACTIVE_*'`
    lists nothing;
  - `git grep -n -F '.header-left' -- static/chat.js` lists nothing;
  - `git grep -n -F help_seen -- ':!ACTIVE_*'` lists nothing.

### ARCHITECTURE.md, Product name in stored state

**CODE:** Each name the section lists is renamed where it is written and read.

- **localStorage keys:** every `agentchattr-` key prefix becomes `chattr-`. The keys are
  `chattr-agent-order` in `static/agent-order.js`; `chattr-channel`, `chattr-channel-sidebar-mode`
  and `chattr-channel-sidebar-w` in `static/channels.js`; `chattr-channel` (each of its reads and
  writes), `chattr-channel-mentions`, `chattr-color-overrides` and `chattr-sounds` in
  `static/chat.js`; and `chattr-user-color` and `chattr-mention-alerts` in `static/mentions.js`.
  `agentchattr-dismissed-version` is not renamed: it is deleted with the update pill.
  `help_seen` in `static/chat.js`, the one key that never carried a prefix, becomes
  `chattr-help-seen` at its write in `closeHelp` and its read in `initHelpTour`.
- **Message log:** `log_path` in `configure` in `app.py` becomes `chattr_log.jsonl` in the data
  directory. The existing fallback to `room_log.jsonl` is unchanged.
- **Paste buffers:** `buffer_name` in `inject` in `wrapper_unix.py` becomes
  `chattr-inject-<pid>-<hex>`.
- **Export:** the download filename in `app.py` becomes `chattr-export-<timestamp>.zip`, as does
  the fallback name in `static/chat.js`, `chattr-export.zip`. The manifest's `product` in
  `archive.py` becomes `chattr`. Import reads only `schema_version` from the manifest
  (`archive.py`, the `schema_version` check in the import path), so an archive exported before
  the change still imports.
- **Release archive:** `OUT_NAME` in `build_release.py` becomes `chattr-{VERSION}`, and its
  docstring follows. The `.gitignore` pattern becomes `chattr-*.zip`.

Consequence outside the repository, with no compatibility mechanism:

- **Browser preferences:** each browser's preferences stored under the old keys stop applying
  once, and the page starts from its defaults: the current channel, per-channel mention toggles,
  colour overrides, sounds, channel sidebar mode and width, agent order, user colour and mention
  alerts. The help tour opens once more on each browser's next visit. The old keys stay in the
  browser unused.
- **Chat history:** a data directory's `agentchattr_log.jsonl` is not read. On the live board
  (`../chattr-run`, CONVENTIONS.md "Repository workflow"), the operator renames that file to
  `chattr_log.jsonl` with the server stopped, after pulling the change and before the updated
  server first starts. Started
  first, the server creates an empty `chattr_log.jsonl` and shows no history.

**TEST:**

- Changes `tests/test_schedule_prompt_integrity.py`: the `MessageStore` it opens to read the
  server's messages points at `chattr_log.jsonl`. Behavior shown: ARCHITECTURE.md "Product name
  in stored state", the message log's name. Tier: integration, as it stands. Oracle: the name
  that section states. Fails on: `app.py` still writing `agentchattr_log.jsonl`, because the test
  would then read an empty log.
- Changes `tests/test_inject_transport.py`: the leftover-buffer check filters on
  `chattr-inject-`. Behavior shown: `inject` deletes its paste buffer when the paste fails.
  Oracle: no buffer with the prefix `inject` uses remains. Fails on: `inject` leaving a buffer
  behind. It cannot fail on a wrong prefix. The first reference search in the
  `SPEC.md, Product name` entry's TEST part shows `agentchattr-inject-` gone from
  `wrapper_unix.py` and from this test together.
  Its session name and temporary-directory prefix are renamed by the mapping in the
  `SPEC.md, Product name` code entry, without changing what they assert.
- Changes `tests/browser/phone_layout.py`, `tests/browser/pill_rename.py` and
  `tests/browser/voice_typing.py`: each seeds `chattr-help-seen` where it seeds `help_seen`, so
  the help tour stays closed during the test as it does today. The seed is setup. What each test
  asserts is unchanged, and none asserts the tour's state, so a seed or a `static/chat.js` site
  left on the old key is caught by the `help_seen` reference search, not by these tests. The
  three seeds stay inline, one line each; the `help_seen` reference search keeps them in step.
- No new test. No test asserts a localStorage key, the export filename or `build_release.py`
  today. The reference searches in the `SPEC.md, Product name` entry's TEST part show each one
  renamed: the `agentchattr` search for the prefixed keys, the export filename and
  `build_release.py`, and the `help_seen` search for the help-tour key at its write, its read and
  the three browser tests' seeds.

### [SPEC.md, Web UI on a phone](SPEC.md#web-ui-on-a-phone)

**CODE:** The header's Discord link is removed, the last link from the page to the original
project's community. This also implements the `ARCHITECTURE.md, Responsive layout` entry.

- `static/index.html`: the `.discord-pill` anchor in `.header-left` is deleted.
- `static/style.css`: the `.discord-pill` rule, its `.header-left:hover` rule, its
  `@media (hover: none)` block under `.header-left.touch-revealed`, and its `:hover` rule are
  deleted.
- `static/mobile.css`: the `.discord-pill` rule that hides it is deleted.
- `static/chat.js`: the delegated `(hover: none)` click listener no longer treats `.header-left`
  as an item. Its `closest` selector becomes `.message, .job-msg, .channel-sidebar-row`. Nothing
  in `.header-left` is hidden until reveal any more.

**TEST:**

- Changes `tests/browser/phone_layout.py`, the header check that asserts which elements are
  hidden in the phone layout: `.discord-pill` is dropped from its selectors, leaving
  `#sender-label` and `.input-hint`. Behavior shown: SPEC.md "Web UI on a phone", Header and
  composer. Fails on: `#sender-label` or `.input-hint` shown in the phone layout, as before. An
  assertion that a deleted element is hidden passes vacuously, so it goes.
- Changes `tests/browser/phone_layout.py`, `tap_reveals_hover_controls`: the `if orientation:`
  block that runs `reveal_cycle` on `.discord-pill` is deleted. The landscape pass stays: the rest
  of the function still exercises the tap reveal outside the phone layout. Behavior that
  remains shown: SPEC.md "Web UI on a phone", Controls revealed on hover.
- No new test.
