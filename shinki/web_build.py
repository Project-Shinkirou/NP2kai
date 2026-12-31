"""Build with MinGW-w64 or an activated Emscripten SDK and GNU Make."""
from pathlib import Path
import json
upstream_hash = json.loads((Path(__file__).resolve().parents[1] / ".shinki/attribution.json")
                           .read_bytes())["upstream_identity"]["commit"][:7]
import os, json, shutil, subprocess, sys, tempfile
here = Path(__file__).resolve().parent
root = here.parent
kit = Path(os.environ.get("SHINKI_COREKIT_ROOT", root.parent / "CoreKit")) / "Source"
bridge = kit / "SDK/shinki-emu-libretro"
out = here / "out"
out.mkdir(exist_ok=True)
run = subprocess.check_call
def glue():
    (out/"core.js").write_text((out/"np.mjs").read_text("utf8").replace("export default createCore;","")+"\n"+(bridge.parent/"shinki-emu-browser/bindings.js").read_text("utf8")+(bridge/"bindings.js").read_text("utf8"),"utf8")
    shutil.copyfile(out/"np.wasm",out/"core_bg.wasm")
def build():
    archive = out / "web.a"
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)
        tracked=subprocess.check_output(["git","ls-files","-z"],cwd=root).decode().split("\0")
        for name in filter(None,tracked):
            if not (root/name).is_file():continue
            (src/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(root/name,src/name)
        make=["make","-j2","-f","Makefile.libretro","STATIC_LINKING=1","TARGET=np.a","SHINKI=1","SUPPORT_NP2_THREAD=0","NP2KAI_VERSION=rev.22","NP2KAI_HASH=" + upstream_hash]
        make+=["platform=emscripten","CC=emcc","CXX=em++","AR=emar","SUPPORT_ASYNC_CPU=0"]
        run(make,cwd=src/"sdl")
        shutil.copyfile(src/"sdl/np.a",archive)
        version = os.environ["SHINKI_CORE_VERSION"]
        src = root
        args=['-DSHINKI_VERSION="'+version+'"',"-O2","-std=c++17","-I"+str(kit/"FamilyApi/shinki-emu-abi/include"),"-I"+str(bridge),"-I"+str(src/"sdl/libretro/libretro-common/include"),str(bridge/"bridge.cpp"),str(here/"producer.cpp"),str(archive)]
        run([shutil.which("em++"),*args,str(bridge/"browser.cpp"),"-fexceptions","--no-entry","-sALLOW_MEMORY_GROWTH=1","-sINITIAL_MEMORY=134217728","-sSTACK_SIZE=4194304","-sMODULARIZE=1","-sEXPORT_ES6=1","-sEXPORT_NAME=createCore","-sEXPORTED_RUNTIME_METHODS=FS,HEAPU8,UTF8ToString","-sEXPORTED_FUNCTIONS=_malloc,_free","-o","np.mjs"],cwd=out)
        glue()

build()
