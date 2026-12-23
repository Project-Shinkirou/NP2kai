"""Stage the pinned Manager runner's output under the same fork identity as Windows."""
from pathlib import Path
import json, os, runpy, sys, tempfile
root = Path(__file__).resolve().parents[1]
kit = Path(os.environ.get("COREKIT", root.parent / "CoreKit"))
manager = Path(os.environ.get("MANAGER", root.parent / "ShinkiEMU"))
sys.path.insert(0, str(kit / "tools/core-ci"))
from stage_web import stage
from stage_core import git

out = root / "shinki/out"
runner = runpy.run_path(str(manager / "Platforms/Web/web.py"))
spec = json.loads((root / "shinki/web.json").read_text("utf8"))
with tempfile.TemporaryDirectory() as temp:
    runner["package_core"](root, root / "shinki/web.json", out, Path(temp), "http://localhost")
    stage(root, "https://github.com/Project-Shinkirou/NP2kai", git(root,"rev-parse","HEAD"),
          spec["plugin_id"], spec["target"], Path(temp)/"v2/NP2kai-web.zip",
          out / "browser", attribution=Path(".shinki/attribution.json"))
