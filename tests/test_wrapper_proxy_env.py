"""Tests for wrapper.py's proxy_env MCP injection mode.

proxy_env hands the agent the identity proxy's URL (and optionally its instance
name) in environment variables. No token reaches the environment: the proxy adds it.
"""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from wrapper import _PROXY_INJECT_MODES, _VALID_INJECT_MODES, _apply_mcp_inject  # noqa: E402

PROXY = "http://127.0.0.1:54321/mcp"


class ProxyEnvInjectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = Path(self.tmp.name)

    def _apply(self, cfg):
        return _apply_mcp_inject(cfg, "a0lite-2", self.data_dir, PROXY, token="secret-token")

    def test_mode_is_valid_and_uses_the_proxy(self):
        self.assertIn("proxy_env", _VALID_INJECT_MODES)
        self.assertIn("proxy_env", _PROXY_INJECT_MODES)

    def test_exports_proxy_url_and_name(self):
        args, env, settings = self._apply({"mcp_inject": "proxy_env", "mcp_env_var": "AGENTCHATTR_MCP_URL",
                                           "mcp_name_env_var": "AGENTCHATTR_NAME"})
        self.assertEqual(args, [])
        self.assertIsNone(settings)
        self.assertEqual(env, {"AGENTCHATTR_MCP_URL": PROXY, "AGENTCHATTR_NAME": "a0lite-2"})

    def test_name_var_is_optional(self):
        _, env, _ = self._apply({"mcp_inject": "proxy_env", "mcp_env_var": "AGENTCHATTR_MCP_URL"})
        self.assertEqual(env, {"AGENTCHATTR_MCP_URL": PROXY})

    def test_token_never_in_environment(self):
        _, env, _ = self._apply({"mcp_inject": "proxy_env", "mcp_env_var": "U", "mcp_name_env_var": "N"})
        self.assertFalse(any("secret-token" in v for v in env.values()))

    def test_requires_env_var(self):
        with self.assertRaises(ValueError):
            self._apply({"mcp_inject": "proxy_env"})

    def test_writes_no_files(self):
        self._apply({"mcp_inject": "proxy_env", "mcp_env_var": "U"})
        self.assertEqual(list(self.data_dir.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
