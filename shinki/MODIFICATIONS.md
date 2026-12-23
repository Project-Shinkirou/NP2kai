# NP2kai 0.86.0-shinki-3

This build adapts [AZO234/NP2kai](https://github.com/AZO234/NP2kai/tree/5939e0c6d5985c4c08fc70f289a83290e5d3e6f7) (Neko Project II 0.86 kai, snapshot after rev.22) to ShinkiEMU ABI v4. The upstream project is independent of this package. The exact [CoreKit adapter](https://github.com/Project-Shinkirou/ShinkiEMU-CoreKit/tree/c727bf162d479431254d859184dfad5d27778a6a) is required at build time.

The ShinkiEMU integration adds a producer, a browser adapter, disk copies, caption row updates, session teardown fixes, guarded file opens and changes to the libretro build. The emulator uses the upstream SoftFloat3 and MAME BSD configuration. FM Sound Generator with OPN/OPM interface is copyright (C) cisc 1998, 2003. This build retains the existing NP2kai modifications to that component and clears a released pointer in the surrounding OPNA code. See the bundled upstream notices for component-specific terms.

The linked SDK is GPL-3.0-only. Both targets omit FMGEN and use the original NP2 OPNA backend. The unlinked FMGEN source and notices remain in the upstream tree. The ABI is Apache-2.0. See the included CoreKit notices.

The source is available on the [release tag](https://github.com/Project-Shinkirou/NP2kai/tree/0.86.0-shinki-3). Build instructions are in shinki/README.md. This distribution targets Windows x64 and Emscripten wasm32 and requires an ABI v4 Manager with PC-98 support. No firmware or games are supplied.
