from pathlib import Path
import json
upstream_hash = json.loads((Path(__file__).resolve().parents[1] / ".shinki/attribution.json")
                           .read_bytes())["upstream_identity"]["commit"][:7]
import sys, os
root = Path(__file__).resolve().parents[1]
kit = Path(os.environ.get("SHINKI_COREKIT_ROOT", root.parent / "CoreKit"))
sys.path.insert(0, str(kit / "Source/SDK/shinki-emu-libretro"))
from native import Build, run

def windows(build, src, library):
    from native import BRIDGE
    run(["make", "-j2", "-f", "Makefile.libretro", "STATIC_LINKING=1", "TARGET=np.a",
         "SHINKI=1", "SUPPORT_NP2_THREAD=0", "NP2KAI_VERSION=rev.22", "NP2KAI_HASH=" + upstream_hash,
         "platform=win"], cwd=src/"sdl")
    run(["g++", '-DSHINKI_VERSION="'+build.version+'"', "-O2", "-std=c++17",
         "-I"+str(kit/"Source/FamilyApi/shinki-emu-abi/include"), "-I"+str(BRIDGE),
         "-I"+str(src/"sdl/libretro/libretro-common/include"), BRIDGE/"bridge.cpp",
         src/"shinki/producer.cpp", src/"sdl/np.a", "-shared", "-static", "-o", library,
         "-lwinmm", "-lws2_32", "-lshlwapi", "-lpsapi", "-liphlpapi", "-luserenv",
         "-lgdi32", "-lole32", "-luuid"])


def engine(build, src, args):
    platform = "ios-arm64" if build.ios else "osx" if build.apple else "unix"
    if build.apple:
        # ymfm uses std::make_unique. The upstream Apple defaults still request C++11.
        args += ["IOSSDK="+build.sdk, "ARCHFLAGS=-arch "+build.arch, "CXX_VER=-std=c++17"]
    run([*args, "-f", "Makefile.libretro", "platform="+platform,
         "SHINKI=1", "SUPPORT_NP2_THREAD=0", "NP2KAI_VERSION=rev.22",
         "NP2KAI_HASH=" + upstream_hash], cwd=src/"sdl")
    return [src/"sdl/retro.a"], ["-lz"]

if __name__ == "__main__":
    build = Build(sys.argv[1], root, "NP2kai")
    library = build.build(windows if build.windows else engine, "sdl/libretro/libretro-common/include", "np2kai")

    files = {"LICENSE":(root/"LICENSE").read_bytes()}
    files.update({p.relative_to(root).as_posix():p.read_bytes() for p in (root/"LICENSES").rglob("*") if p.is_file()})
    files["MODIFICATIONS.md"] = (root/"shinki/MODIFICATIONS.md").read_bytes()
    files["libretro-header.txt"] = (root/"shinki/libretro-header.txt").read_bytes()
    build.report(library, files)
