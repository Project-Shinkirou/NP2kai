"""Package a freshly built Windows core for the reviewed fork catalog."""
from pathlib import Path
import os,sys,json,hashlib,zipfile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(Path(os.environ.get("COREKIT",root.parent/"CoreKit"))/"tools/core-ci"))
from stage_core import git, fork_version, tracked_runtime, check_image, ABI
from verify_core_asset import verify_standalone

def sha(data):
    return hashlib.sha256(data).hexdigest()

def release(plugin, upstream, branch, revision, sequence, dll):
    target="x86_64-pc-windows-msvc"
    repo="https://github.com/Project-Shinkirou/"+plugin
    commit=git(root,"rev-parse","HEAD")
    version,identity=fork_version(repo,commit,dict(adapter_branch="shinki/formal-pc98",
        release_sequence=sequence,upstream_identity=dict(repo="https://github.com/"+upstream,
        ref_kind="branch",ref_name=branch,commit=revision)))
    runtime=tracked_runtime(root,commit,target)
    out=root/"shinki/out"
    with zipfile.ZipFile(out/(plugin.lower()+"-windows.zip")) as z:
        local=json.loads(z.read("core.json"))
        if local["runtime"]!=runtime or local["abi"]!=ABI:
            raise ValueError("rebuild the local package for this runtime")
        files={}
        for row in local["files"]:
            name=row["path"]
            data=z.read(name)
            if sha(data)!=row["sha256"]:
                raise ValueError(name)
            if name=="source-commit.txt":
                if data.decode()!=commit:
                    raise ValueError("pack the current checkout first")
                continue
            if name.startswith("LICENSES/"):
                name="licenses/"+name[9:]
            elif name!=local["library"] and not name.startswith("system/"):
                name="licenses/"+name
            if name=="licenses/全体説明.txt":
                name="licenses/overview-ja.txt"
            files[name]=data
    check_image(root/dll,target,plugin)
    if (root/dll).read_bytes()!=files[local["library"]]:
        raise ValueError("DLL changed after packaging")
    manifest=dict(local,plugin_id=plugin,version=version,identity=identity,
                  files=[dict(path=k,sha256=sha(v)) for k,v in sorted(files.items())])
    raw=json.dumps(manifest,indent=2).encode()
    dest=out/version
    dest.mkdir(exist_ok=True)
    path=dest/f"shinki-emu-core-{plugin.lower()}-{version}-windows-x86_64.zip"
    files["core.json"]=raw
    with zipfile.ZipFile(path,"w") as z:
        for k,v in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
    (dest/"core.json").write_bytes(raw)
    receipt=dict(repo=repo,commit=commit,plugin_id=plugin,target=target,version=version,
                 manifest_sha256=sha(raw),archive=dict(name=path.name,size=path.stat().st_size,
                 sha256=sha(path.read_bytes())))
    (dest/"receipt.json").write_text(json.dumps(receipt),encoding="utf8")
    verify_standalone(dest,plugin,target)
    print(path)
release("NP2kai","AZO234/NP2kai","wx_alpha","5939e0c6d5985c4c08fc70f289a83290e5d3e6f7",3,"shinki/out/shinki_emu_np2kai.dll")
