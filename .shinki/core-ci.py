"""Invoke the pinned CoreKit driver for both hosted and manual builds."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT.parent / "corekit"
sys.path.insert(0, str(KIT / "tools/core-ci"))
from libretro_ci import main


def prepare():
    if os.getenv("GITHUB_ACTIONS") != "true" or not os.getenv("COREKIT_REV"):
        return
    pin = subprocess.check_output(["git", "-C", KIT, "rev-parse", "HEAD"], text=True).strip()
    if pin != os.environ["COREKIT_REV"]:
        raise ValueError("Unexpected CoreKit checkout")
    target = sys.argv[sys.argv.index("--target") + 1]
    plan = json.loads((ROOT / ".shinki/libretro.json").read_bytes())
    if target not in plan["targets"]:
        raise ValueError("Target not in the reviewed inventory")
    if os.getenv("GITHUB_REF_TYPE") == "tag":
        os.environ["SHINKI_RELEASE_TAG"] = os.environ["GITHUB_REF_NAME"]
    if target == "wasm32-unknown-emscripten":
        # The hosted workflow stages core.zip, Forgejo consumes the v2 path.
        return Path(sys.argv[sys.argv.index("--out") + 1]), plan["plugin_id"]


if __name__ == "__main__":
    browser = prepare()
    main()
    if browser:
        out, plugin = browser
        shutil.copyfile(out / "v2" / (plugin + "-web.zip"), out / "core.zip")
