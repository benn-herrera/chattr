"""Install chattr's a0lite plugin from this checkout into an a0lite config root, or remove it."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

CHECKOUT = Path(__file__).resolve().parents[1]
SOURCE = CHECKOUT / "a0lite" / "chattr"


def git(*args):
    return subprocess.run(["git", *args], cwd=CHECKOUT, stdin=subprocess.DEVNULL, capture_output=True,
                          text=True, encoding="utf-8", check=True).stdout.strip()


def checkout_version():
    version = git("rev-parse", "--short", "HEAD")
    if git("status", "--porcelain", "a0lite/chattr"):
        version += "-dirty"
    return version


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a0home", default=os.environ.get("A0LITE_HOME") or "~/.a0lite",
                        help="a0lite home (default: A0LITE_HOME, else ~/.a0lite)")
    parser.add_argument("--uninstall", action="store_true", help="remove the plugin instead")
    parser.add_argument("--dry-run", action="store_true", help="print what would change, change nothing")
    args = parser.parse_args(argv)

    owner = Path(args.a0home).expanduser().resolve() / "config" / ".a0lite" / "plugins" / "chattr"
    target = owner / "chattr"
    would = "would " if args.dry_run else ""

    if not args.uninstall:
        try:
            version = checkout_version()
        except subprocess.CalledProcessError as exc:
            sys.exit(f"git {' '.join(exc.cmd[1:])} failed: {exc.stderr.strip()}")
        except FileNotFoundError as exc:
            sys.exit(f"cannot run git: {exc}")

    if owner.exists():
        print(f"{would}remove {owner}")
        if not args.dry_run:
            shutil.rmtree(owner)
    else:
        print(f"{owner} absent, nothing to remove")
    if args.uninstall:
        return

    print(f"{would}copy {SOURCE} -> {target}")
    if args.dry_run:
        return
    shutil.copytree(SOURCE, target, ignore=shutil.ignore_patterns("__pycache__"))
    meta_path = target / "plugin.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["version"] = version
    meta_path.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
