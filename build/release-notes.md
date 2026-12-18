Backrest v1.15.1 with one change: the restore dialog can put files back where they were backed up, with an overwrite mode you choose (keep, replace if older, replace if changed, always replace) and a second confirmation. Restoring into a new folder stays the default. See [the mod's page](https://github.com/modjolt/backrest-restore-original) for what it does and does not do.

Built from Backrest's source at v1.15.1 (`528cd166`) and [the patch in this repository](https://github.com/modjolt/backrest-restore-original/blob/main/restore-original/patch.diff) by [a public workflow](https://github.com/modjolt/backrest-restore-original/blob/main/.github/workflows/release.yml), which runs Backrest's Go tests for the changed code and its web interface tests, then the mod's checks with each download on Linux x64, Linux ARM64 and macOS Intel. The macOS Apple silicon file was tried the same way on an Apple silicon Mac by hand, because GitHub had no Apple silicon runners free on release day. The ARMv7 file (Raspberry Pi with a 32-bit system) is built the same way but not tried. `gh attestation verify <file> --repo modjolt/backrest-restore-original` shows where a file was built.

| File | For |
|---|---|
| `backrest_linux_amd64.tar.gz` | Linux, x64 |
| `backrest_linux_arm64.tar.gz` | Linux, ARM64 (Raspberry Pi with a 64-bit system, ARM servers) |
| `backrest_linux_armv7.tar.gz` | Linux, ARMv7 |
| `backrest_darwin_arm64.tar.gz` | macOS, Apple silicon |
| `backrest_darwin_amd64.tar.gz` | macOS, Intel |

To use it, stop Backrest, put this `backrest` binary in place of yours (keep the old one), and start it again. Your config and operation history stay as they are. `backrest --version` says `v1.15.1-modjolt.1`. To go back, put your old binary back. There is no Docker image and no Windows build of this mod.

On a Mac, a file downloaded in a browser needs `xattr -d com.apple.quarantine backrest` before it starts.

Not made or endorsed by Backrest's maintainers. Backrest is GPL-3.0; the source of this build is Backrest v1.15.1 plus the patch linked above.
