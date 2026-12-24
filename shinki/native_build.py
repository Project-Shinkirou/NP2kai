from pathlib import Path
import sys, os
root = Path(__file__).resolve().parents[1]
kit = Path(os.environ.get("SHINKI_COREKIT_ROOT", root.parent / "CoreKit"))
sys.path.insert(0, str(kit / "Source/SDK/shinki-emu-libretro"))
from native import Build, run

def engine(build, src, args):
    platform = "ios-arm64" if build.ios else "osx" if build.apple else "unix"
    if build.apple:
        # ymfm uses std::make_unique. The upstream Apple defaults still request C++11.
        args += ["IOSSDK="+build.sdk, "ARCHFLAGS=-arch "+build.arch, "CXX_VER=-std=c++17"]
    run([*args, "-f", "Makefile.libretro", "platform="+platform,
         "SHINKI=1", "SUPPORT_NP2_THREAD=0", "NP2KAI_VERSION=rev.22",
         "NP2KAI_HASH=5939e0c"], cwd=src/"sdl")
    return [src/"sdl/retro.a"], ["-lz"]

if __name__ == "__main__":
    build = Build(sys.argv[1], root, "NP2kai")
    library = build.build(engine, "sdl/libretro/libretro-common/include", "np2kai")

    files = {"LICENSE":(root/"LICENSE").read_bytes()}
    files.update({p.relative_to(root).as_posix():p.read_bytes() for p in (root/"LICENSES").rglob("*") if p.is_file()})
    files["MODIFICATIONS.md"] = (root/"shinki/MODIFICATIONS.md").read_bytes()
    build.report(library, files)
