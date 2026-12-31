"""Resolve the reviewed release inventory before any target builds."""
import json
import os
from pathlib import Path
import re
import subprocess


def host(target):
    if target.endswith("-msvc"):
        return "windows-2022"
    if target.endswith(("-darwin", "-ios")):
        return "macos-15-intel" if target.startswith("x86_64-") else "macos-15"
    return "ubuntu-24.04"


def read(path):
    return json.loads(Path(path).read_bytes())


def plan(event, tag, request, runners):
    info = read(".shinki/libretro.json")
    allocation = read(".shinki/attribution.json")
    upstream = allocation["upstream_identity"]
    sequence = allocation["release_sequence"]
    if type(sequence) is not int or not 1 <= sequence <= 9007199254740991:
        raise ValueError("Invalid adapter revision")
    if not re.fullmatch("[0-9a-f]{40}", upstream["commit"]):
        raise ValueError("Expected an exact upstream commit")
    if allocation["adapter_branch"] != "shinki":
        raise ValueError("Unexpected adapter branch")
    release = event == "push"
    if release:
        expected = f"{info['version']}-shinki-{sequence}"
        if tag != expected:
            raise ValueError(f"Expected the reviewed tag {expected}")
        ancestor(upstream["commit"], "HEAD")
        ancestor("HEAD", "refs/remotes/origin/" + allocation["adapter_branch"])
    if info["version"] != read("shinki/web.json")["version"]:
        raise ValueError("Libretro and Web upstream versions differ")
    rows = [dict(target=t, runner=host(t)) for t in info["targets"]]
    for row in rows:
        row["mode"] = "signed-input" if row["target"].endswith(("-ios", "-ohos")) else "standalone"
    targets = [row["target"] for row in rows]
    if not targets or len(set(targets)) != len(targets):
        raise ValueError("Empty or duplicate targets")
    web = Path(".shinki/web-target.json")
    if [t for t in targets if t.startswith("wasm32-")] != ([read(web)["target"]] if web.exists() else []):
        raise ValueError("Browser target must match the tracked Web plan")
    if not release:
        target = request or targets[0]
        rows = [row for row in rows if row["target"] == target]
        if not rows:
            raise ValueError("Unsupported target")
    for row in rows:
        t = row["target"]
        if release or event == "workflow_dispatch":
            row["runner"] = runners.get(t, row["runner"])
        if not row["runner"]:
            raise ValueError(f"Configure a prepared runner for {t}")
    return {"include": rows}, [row["target"] for row in rows]


def ancestor(base, head):
    subprocess.run(["git", "merge-base", "--is-ancestor", base, head], check=True)


if __name__ == "__main__":
    matrix, targets = plan(os.environ["GITHUB_EVENT_NAME"], os.environ["GITHUB_REF_NAME"],
                           os.getenv("TARGET", ""), json.loads(os.getenv("RUNNERS") or "{}"))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print("matrix=" + json.dumps(matrix), file=output)
        print("targets=" + json.dumps(targets), file=output)
