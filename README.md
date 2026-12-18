# Backrest, with restore to the original location

<!-- modjolt:generated start -->
<img src="images/modjolt-mark.png" alt="ModJolt" width="160">

**Official [ModJolt](https://github.com/modjolt/modjolt) mod.** ModJolt: you describe the feature you want in an app, Claude Code builds it, and ModJolt keeps it working when the app updates. Not endorsed by Backrest's maintainers.

![Backrest's restore dialog for a photos folder: Restore to set to Original location, Existing files set to Replace if changed, with the note that files not in the snapshot are left alone](images/restore-original.png)

Put files from a snapshot straight back where they were backed up, instead of into a new folder that you then copy from by hand. You choose what happens to files that are already there: keep them, replace them if they are older, replace them if they changed, or always replace them. For [Backrest](https://github.com/garethgeorge/backrest) **v1.15.1**.

[Asked for since February 2024](https://github.com/garethgeorge/backrest/issues/118) (25 thumbs-up). The maintainer held back to avoid accidental overwrites of live data without a clear confirmation and `--overwrite` control, and wrote on 6 December 2026 that explicit overwrite-mode and restore-to-original-path options are the way to add it. This mod is built that way.

**Get it.** One file in place of your Backrest binary. On Linux x64:

```bash
curl -fsSL https://github.com/modjolt/backrest-restore-original/releases/download/v1/backrest_linux_amd64.tar.gz | tar xz
```

Stop Backrest, keep your old binary, put `backrest/backrest` in its place and start it again. Your config and operation history stay as they are, and `backrest --version` says `v1.15.1-modjolt.1`. [All downloads](https://github.com/modjolt/backrest-restore-original/releases/latest): Linux (x64, ARM64, ARMv7) and macOS (Apple silicon and Intel). No Docker image.

**Asked for in** [backrest #118](https://github.com/garethgeorge/backrest/issues/118) ([our answer](https://github.com/garethgeorge/backrest/issues/118#issuecomment-7838082359)).

## Install

**Runs on macOS.** Not tried on Linux yet.

**1.** Once, in Claude Code:

```text
/plugin install modjolt --marketplace modjolt/modjolt
```

**2.** Paste:

```text
Give me garethgeorge/backrest with this exact mod: https://github.com/modjolt/backrest-restore-original/tree/db684d03d62454b49175dea90686dc9f6302ee6a/restore-original and nothing else. Use ModJolt from its Claude Code plugin; if ModJolt is not installed, stop and ask me to run /plugin install modjolt --marketplace modjolt/modjolt first. Use a fresh copy of the Backrest version the mod names. Show me what the mod changes and stop for my own approval before any third-party code runs. Then open the working app.
```

Nothing from the mod runs until you approve it in your own terminal. The link is pinned to commit `db684d03d62454b49175dea90686dc9f6302ee6a`.

## What it does and does not do

The restore dialog gets a **Restore to** choice: **A new folder** (the default, as before) or **Original location**.

- **Original location** puts the selected folder or file back at the path it was backed up from.
- **Existing files** must be chosen before anything runs, and maps to restic's `--overwrite`: Keep (`never`), Replace if older (`if-newer`), Replace if changed (`if-changed`) or Always replace (`always`). There is no default.
- **A second confirmation** names the path that will be written to.
- **Files that are not in the snapshot are left alone.** Nothing is deleted.
- The operation log shows the real target folder and the overwrite mode.
- The API checks it too: without a valid overwrite mode, with a target folder, or for the whole snapshot (`/`), the request is refused.

**Good to know.**

- Repositories on the restic engine only; on the rustic engine the restore is refused with a clear error. Not on Windows.
- Pick a folder or file, not the whole snapshot.
- The new controls are in English in every language for now.
- Without it, the safe way stays what Backrest does today: restore into a new folder and copy back what you need.

**Tests.** The checks start the real Backrest server with a local restic repository in a temporary folder and no network. They back up a folder, change one file, delete another and add a third, then restore through the API: `never` brings back the deleted file and keeps the changed one, `always` puts the changed file back as it was, and the added file stays both times. Requests without an overwrite mode, with a target folder or with an unknown mode are refused. A second check makes sure that restoring into a new folder works as before and that restoring into a folder that exists is still refused. Backrest's own Go tests for the API, tasks and repository pass with a new end-to-end test, and its 317 web interface tests pass with 2 new ones for the dialog.

**Create.** Ask Claude to extend this mod and keep these checks. That stays on your machine until you share it.

**Share.** A mod you publish is a community mod under your name. It is not an official ModJolt mod.

## Checks and the tested code

| | Application runtime | Check record |
|---|---|---|
| macOS | Native. | 2026-12-18, on a Mac. Code: Backrest v1.15.1, mod tree `db684d03d62454b49175dea90686dc9f6302ee6a`. Evidence: `restore-original/images/restore-original.png` in that tree. Checks: `restore-original` and `new-folder-unchanged`. |
| Linux | The app can run on Linux. | Not recorded. |

Checked with Node.js 24. Needs Go 1.27 or newer and Node.js with pnpm for the web interface. The checks need restic 0.20 or newer. The download at the top needs neither Go nor ModJolt.

## Licence

Independent mod, not endorsed by Backrest's maintainers; the code change follows Backrest's GPL-3.0 licence ([UPSTREAM-LICENSE](restore-original/UPSTREAM-LICENSE)); this repository's own files (checks, docs) are MIT ([LICENSE](LICENSE)).

Made with [ModJolt](https://github.com/modjolt/modjolt). Make the feature. Keep the change. Share the feature, not the fork.
<!-- modjolt:generated end -->
