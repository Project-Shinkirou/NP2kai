# NP2kai release candidates

For Android SAF use CoreKit with ProbeTreeV1 and the directory-aware
libretro bridge. A file grant exposes a single D88, HDI, HDM, FDI or NHD.
A directory grant can include `np2kai.cmd` and a read-only `np2kai/`
BIOS folder. Quote relative paths with spaces and use forward slashes.
For example, `np2kai "Disks/Boot A.d88" "Disks/Data B.d88"` loads two
disks in that order. The command is validated during probe and open.
The emulator sees only internal disk aliases and a memory-backed command.
Changed 4 KiB blocks persist by original relative name under the game's
save root, so reordering the list keeps each disk's edits separate.
The configuration remains writable in the game's system folder.

The source branch is [shinki](https://github.com/Project-Shinkirou/NP2kai/tree/shinki).
Keep the upstream branch `wx_alpha` and its attribution unchanged. New builds
record `shinki` in `.shinki/attribution.json`. Historical packages retain
their original adapter branch and commit. Use CoreKit
`3ba9bdbf92c73ce9da0954f90c7561cdd728201b` or a reviewed successor that
recognizes the current adapter branch and declares `shinki.emu.caption_output`
from the libretro text callbacks.

Build on the private 2018wzh/NP2kai Forgejo repository. The default branch
owns the manual Actions workflow in .forgejo/workflows/platforms.yml.

1. Review the upstream revision, attribution and target plan under .shinki.
   Reserve the next unused release sequence. The candidate tag format is
   `0.86.0-shinki-N`. Pin the reviewed GitHub producer and CoreKit commits
   and the corresponding tag in the Forgejo workflow.
2. Run platforms.yml on Forgejo. The matrix builds all ten targets with the
   same source and release identity. Each job uploads candidate-<triple>
   containing the ZIP, core.json and receipt.json. No GitHub write token is
   used by the workers.
3. Download the ten candidates, preserving their separate directories.
   Use CoreKit tools/core-ci/publish_core.py with the exact GitHub checkout,
   tag, attribution, targets and ten --artifact arguments to verify them.
   Review both origins and hashes before publishing. Never silently reduce
   the matrix to work around a missing package.
4. With release approval, tag that same commit and publish the verified
   artifacts with the authenticated maintainer gh environment. Keep the
   corresponding Forgejo release and GitHub ZIPs byte-identical. Pushing a
   GitHub tag alone does not build or publish the core.

| Platform | ZIP targets |
| --- | --- |
| Windows | x86_64 |
| Linux | x86_64 |
| macOS | Apple Silicon, Intel |
| Android | arm64, x86_64 |
| iOS | arm64 device |
| OpenHarmony | arm64 device, x86_64 QA |
| Web | wasm32-unknown-emscripten |

iOS and OpenHarmony ZIPs are inputs for Manager assembly and signing.
A release does not certify device/game behavior. Catalog review, Web profile
approval and portal deployment remain separate from the GitHub release.
For a transient runner failure, retry only failed jobs in the same run.
