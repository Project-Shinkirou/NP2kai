"""Build with MinGW-w64 or an activated Emscripten SDK and GNU Make."""
from pathlib import Path
import hashlib, json, shutil, subprocess, sys, tempfile, zipfile
here = Path(__file__).resolve().parent
root = here.parent
kit = root.parent / "ShinkiEMU-CoreKit" / "Source"
bridge = kit / "SDK/shinki-emu-libretro"
out = here / "out"
out.mkdir(exist_ok=True)
run = subprocess.check_call
def pack():
    library = "shinki_emu_np2kai.dll"
    files = {library:(out/library).read_bytes(), "LICENSE":(root/"LICENSE").read_bytes()}
    for path in (root/"LICENSES").rglob("*"):
        if path.is_file():
            files[path.relative_to(root).as_posix()] = path.read_bytes()
    files["MODIFICATIONS.md"]=(here/"MODIFICATIONS.md").read_bytes()
    files["source-commit.txt"]=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root).strip()
    files["LICENSES/libretro-header.txt"]=(here/"libretro-header.txt").read_bytes()
    plugin = dict(plugin_id="np2kai",family_id="pc98")
    manifest = dict(schema="shinki.emu.core_package.v2",plugin_id="np2kai",version=json.loads((here/"web.json").read_text("utf8"))["version"],
        abi="shinki.emu.native.c.v4", library=library,
        runtime=dict(display_name="Neko Project II kai",target="x86_64-pc-windows-msvc",
                     android_context="optional",implementations=[plugin]),
        files=[dict(path=name,sha256=hashlib.sha256(data).hexdigest()) for name,data in files.items()])
    with zipfile.ZipFile(out/"np2kai-windows.zip","w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("core.json",json.dumps(manifest))
        for name,data in files.items():
            z.writestr(name,data)
def glue():
    (out/"core.js").write_text((out/"np.mjs").read_text("utf8").replace("export default createCore;","")+"\n"+(bridge/"bindings.js").read_text("utf8"),"utf8")
    shutil.copyfile(out/"np.wasm",out/"core_bg.wasm")
def build(web):
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)
        tracked=subprocess.check_output(["git","ls-files","-z"],cwd=root).decode().split("\0")
        for name in filter(None,tracked):
            if not (root/name).is_file():continue
            (src/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(root/name,src/name)
        make=["make","-j8","-f","Makefile.libretro","STATIC_LINKING=1","TARGET=np.a","SHINKI=1","SUPPORT_NP2_THREAD=0","NP2KAI_VERSION=rev.22","NP2KAI_HASH=5939e0c"]
        make+=["platform=emscripten","CC=emcc","CXX=em++","AR=emar","SUPPORT_ASYNC_CPU=0"] if web else ["platform=win"]
        run(make,cwd=src/"sdl")
        args=["-O2","-std=c++17","-I"+str(kit/"FamilyApi/shinki-emu-abi/include"),"-I"+str(bridge),"-I"+str(src/"sdl/libretro/libretro-common/include"),str(bridge/"bridge.cpp"),str(here/"producer.cpp"),str(src/"sdl/np.a")]
        if web:
            run(["em++",*args,str(bridge/"browser.cpp"),"-fexceptions","--no-entry","-sALLOW_MEMORY_GROWTH=1","-sINITIAL_MEMORY=134217728","-sSTACK_SIZE=4194304","-sMODULARIZE=1","-sEXPORT_ES6=1","-sEXPORT_NAME=createCore","-sEXPORTED_RUNTIME_METHODS=FS,HEAPU8","-sEXPORTED_FUNCTIONS=_malloc,_free","-o","np.mjs"],cwd=out)
            glue()
        else:
            run(["g++",*args,"-shared","-static","-o","shinki_emu_np2kai.dll","-lwinmm","-lws2_32","-lshlwapi","-lpsapi","-liphlpapi","-luserenv","-lgdi32","-lole32","-luuid"],cwd=out)
            pack()
if __name__=="__main__":
    {"web":lambda:build(True),"windows":lambda:build(False),"pack":pack,"glue":glue}[sys.argv[1]]()
