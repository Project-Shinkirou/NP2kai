# NP2kai experiment verification

Local Windows x64 and browser checks, 2026-12-15. Baselines are NP2kai 5939e0c6, CoreKit 58ad6ac and Manager 03e2a7e0 with the local libretro-v4 changes. The Windows package contains a MinGW-w64 DLL loaded by the MSVC host. Browser tests use Emscripten and the Manager v2 feed. Distribution is local only.

| Sample | Edition and medium | Checkpoint | Result |
| --- | --- | --- | --- |
| T | libretro-samples 7c2ad112, tests/test | Windows query, no-content startup, two sessions | 320 × 240, both sessions closed cleanly |
| F | Generated test.hdm, PC-98 | Boot, incremental ASCII, CG-ROM kana | Windows Manager headless captured 640 × 400. Chrome and Edge each recorded 21 visible updates and one test translation |
| R | Rance, Japanese, four D88 images | Boot, title, prologue, input | Windows Manager acquired 1,525 frames over 1,850 samples. Browser replay reached Japanese dialogue. No route completion claim |
| Y | YU-NO, Japanese, fifteen D88 images | Boot A+B, then B+A in separate copy | Guest rejected disk. All floppy boot sectors matched. Playability unresolved |
| YE | YU-NO, English patch 1.03, HDI | DOS startup and launcher | Returned to DOS. No gameplay verified |

| Operation | Scope | Result and remaining gaps |
| --- | --- | --- |
| ABI | T F R | Query accepts 4 and clears unsupported v3. CPU frames released. Package hashes checked |
| Lifecycle | T R | Same-process reopen tested. Cleared freed video filter and FMGEN pointers and reset libretro launch arguments |
| Text | F R | Replace preview on redraw. Commit on ten stable ticks. Local dictionary and local mock HTTP responses observed. Character graphics without ROM reads and arbitrary custom fonts have no text channel |
| Media | R | Pause, next/previous disk, quick save and load returned success on two sessions. No native save interchange or complete story progression verified |
| Storage | F R Y | Tested browser conflict recovery with scratch files. All 19 original floppy images matched their archive bytes after testing |
| Audio | R | Device and AudioWorklet paths exercised. Physical listening and sync unverified |

The scope is the libretro boundary and machine text paths. There is no complete game-script branch inventory. Standalone upstream and original hardware comparisons, desktop interactive subtitle rendering, BGI game replay, and external translation providers remain unverified. The test translation provider receives synthetic requests or locally intercepted traffic only. No BIOS, disk, transcript, save, or commercial game screenshot belongs in the repository.

## Redraw regression

The generated test disk updates a text row progressively and reads a kana from the CG ROM. Chrome and Edge each observed 21 display updates and exactly one mock translation matching the test sentence. The renderer removes repeated short rows as well as overlapping text. The native smoke host tested a delayed async result, a 9,000-byte CAPACITY retry and acknowledgement during two sessions. Windows Manager headless captured 710 frames in 850 samples on the test disk.

The v4 BGI and Tilefix packages passed the Chrome package and storage smoke suite on a separate local feed. The checks cover installation, digest rejection, storage conflict handling, cached reload and removal. NP2kai passed this suite in Chrome and Edge. The BGI and Tilefix checks do not confirm gameplay.

Windows audio and browser audio buffers are connected. Physical sound quality has not been evaluated. Disk copies are complete files, without block-level copy-on-write. The current Web build uses the worker file callbacks and Emscripten filesystem. CoreKit FileTreeV1 is not wired to this producer.

Chrome and Edge also passed drag and release, edge clamping, viewport resize, fullscreen movement, double-click reset, and input isolation tests with the generated disk. The game canvas retained its full height.
The Windows Slint software renderer passed the floating_caption test for pointer drag, retained placement on multiline updates, unchanged game viewport and game click isolation. Chrome and Edge also passed simulated touch drags.

## Subtitle settings

Windows software-rendered Slint tests covered the settings page, preview, style round trip, invalid values, reset and drag input isolation. Chrome retained font, size, mode, weight, italic and color after a reload. The opacity slider, reset and per-game size and color overrides were verified. Chrome and Edge both rendered the fixture with global Noto Sans JP, 26 px bold italic, warm text and 47% opacity. Windows storage was built but a full desktop profile restart was not exercised.
