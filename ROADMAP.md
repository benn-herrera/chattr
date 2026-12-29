# Roadmap

## Contract

### SPEC.md states no empty-value outcome for the other override flags

`apply_cli_overrides` in `config_loader.py` ignores an empty value for every flag in
`CLI_OVERRIDE_FLAGS`: `--data-dir`, `--port`, `--mcp-http-port`, `--mcp-sse-port` and
`--upload-dir` as well as `--host`. SPEC.md states that outcome only for `--host`, in "Server bind
address"; no SPEC.md sentence states it for the other five.

### Settle SPEC.md "Web UI on a phone" vocabulary

SPEC.md "Web UI on a phone" needs these settled:

- "panels" names both the desktop layout's side panels and all eight overlays of "Panels are
  overlays";
- the channel drawer has more than one name ("channel list", "channel drawer", "sidebar (a
  drawer)"): give it one;
- "the header" is used without a definition;
- rationale and forward references move out of SPEC.md.

## Verification

### Verify the iOS visualViewport branch on a device

`syncVisibleHeight` in `static/chat.js` sets `--visible-height` from the visual viewport, the path
the phone layout depends on in Safari on iOS, where the on-screen keyboard shrinks only the visual
viewport. No iOS device has run it. Verified when, in Safari on an iPhone, the composer sits
directly above the open keyboard with the newest message in view, before and after a pinch zoom.
