# NP2kai 0.86.0-shinki-2

This free experimental build adapts [AZO234/NP2kai](https://github.com/AZO234/NP2kai/tree/5939e0c6d5985c4c08fc70f289a83290e5d3e6f7) (Neko Project II 0.86 kai, snapshot after rev.22) to ShinkiEMU ABI v4. The upstream project is independent of this package. The exact [CoreKit adapter](https://github.com/Project-Shinkirou/ShinkiEMU-CoreKit/tree/86b061971e5cd4e6a249e9d159ab939128d3d086) is required at build time.

The ShinkiEMU integration adds a producer, a browser adapter, disk copies, caption row updates, session teardown fixes, guarded file opens and changes to the libretro build. The emulator uses the upstream SoftFloat3 and MAME BSD configuration. FM Sound Generator with OPN/OPM interface is copyright (C) cisc 1998, 2003. This build retains the existing NP2kai modifications to that component and clears a released pointer in the surrounding OPNA code. See the bundled upstream notices for component-specific terms.

The source is available on the [release tag](https://github.com/Project-Shinkirou/NP2kai/tree/0.86.0-shinki-2). Build instructions are in shinki/README.md. This distribution targets Windows x64 and requires an ABI v4 Manager with PC-98 support. No firmware or games are supplied.
