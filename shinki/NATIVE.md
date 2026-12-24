# Native extension release 4

This branch supplies Linux x86_64, Android arm64/x86_64 and OpenHarmony arm64/x86_64. Windows and Web stay on release 3. These are build-only targets. Runtime and audio device compatibility are unverified.

Use Project-Shinkirou/ShinkiEMU-CoreKit at dc28addb5802cf48f99a1b5345bc10c70a90a5bb. Build the libretro engine as a PIC static archive using the make arguments in native_build.py. Compile the SDK shinki-emu-libretro/bridge.cpp and shinki/producer.cpp with C++17, hidden visibility, the SDK bridge, ABI and engine libretro headers. Define SHINKI_VERSION as the quoted canonical version computed by tools/core-ci/stage_core.py fork_version from .shinki/attribution.json and the checkout commit. Link with the platform C++ runtime, dl, m and z. Export only shinki_emu_query and set ELF max-page-size to 16384.

Use the non-threaded disk frontend. No games, firmware or user fonts are included.
