<!-- modjolt:generated start -->

# garethgeorge/backrest: Restore files from a snapshot to where they were backed up, with an explicit…

**Author not named**

A community mod. Not reviewed by ModJolt. Not endorsed by backrest.

Restore files from a snapshot to where they were backed up, with an explicit overwrite mode (always, if-changed, if-newer or never) that must be chosen; restoring into a new folder stays the default

![Backrest's restore dialog for a photos folder: Restore to set to Original location, Existing files set to Replace if changed, with the note that files not in the snapshot are left alone](evidence/restore-original.png)

_Backrest's restore dialog for a photos folder: Restore to set to Original location, Existing files set to Replace if changed, with the note that files not in the snapshot are left alone (mod content `0b8b94aa6e9d`, 2026-12-18)._

## Use

**1.** Once, in Claude Code:

```text
/plugin install modjolt --marketplace modjolt/modjolt
```

**2.** There is no link to paste. The request appears when the mod is published. Until then this copy is the mod.

To run it yourself: approve it in your own terminal, then `modjolt use`.

Nothing from the mod runs until you approve it in your own terminal. ModJolt is tested with Node.js 20, 22 and 24.

## Share

Nothing is sent until you approve a publish plan in your own terminal. The repository would be under your GitHub account. The description would not call it an official ModJolt mod.

## Where it runs, and what was checked

| | Application runtime | Check record |
|---|---|---|
| macOS | Native. The checks ran the app on the host. | Code: commit `528cd166e752` (from tag `v1.15.1`), mod content `0b8b94aa6e9d`. Environment: macOS 27.3 (Apple silicon), on the host. Checks: restore-original passed, new-folder-unchanged passed. Date: 2026-12-18. ModJolt 0.4.0-rc.6. |
| Linux | Not recorded. | Not recorded. |

ModJolt has not reviewed this mod. The author's own verification is not assumed: ModJolt runs every check again on your machine when you import it.

## What it does and does not do

It changes these files of garethgeorge/backrest at commit `528cd166e752` (from tag `v1.15.1`):

- `gen/go/v1/operations.pb.go`
- `gen/go/v1/service.pb.go`
- `internal/api/backresthandler.go`
- `internal/api/backresthandler_test.go`
- `internal/orchestrator/repo/repo.go`
- `internal/orchestrator/tasks/task.go`
- `internal/orchestrator/tasks/taskrestore.go`
- `internal/orchestrator/tasks/testhelpers_test.go`
- `proto/v1/operations.proto`
- `proto/v1/service.proto`
- `webui/gen/ts/v1/operations_pb.ts`
- `webui/gen/ts/v1/service_pb.ts`
- `webui/messages/en.json`
- `webui/src/features/repositories/SnapshotBrowser.test.tsx`
- `webui/src/features/repositories/SnapshotBrowser.tsx`

| Check | What it shows | Command |
|---|---|---|
| `restore-original` | proof: failed without the mod, passed with it | `python3 "$MODJOLT_CHECKS/restore.py" original` |
| `new-folder-unchanged` | guard: passed with and without the mod | `python3 "$MODJOLT_CHECKS/restore.py" stock` |

It does not touch your existing copies of backrest or their data: your agent fetches a fresh copy. Undo restores code, not data the app stored while the mod ran. A check proves the behaviour it tests, not that the code is safe.

**Safety.** Someone else's code. Its checks, dependency install and build then run in the operating system's sandbox and with no network (the dependency download alone reaches package hosts, pinned by the lock file, and runs nothing; the rest of the install and builds then run sandboxed without network). The app then runs with your own rights.

## Licence

- Upstream: [garethgeorge/backrest](https://github.com/garethgeorge/backrest), GPL-3.0; its licence file: [UPSTREAM-LICENSE](UPSTREAM-LICENSE) (`LICENSE`). The change follows the upstream licence.
- This repository's own files (checks, docs) are MIT ([LICENSE](LICENSE)), unless their creator says otherwise.
- Independent of the garethgeorge/backrest project. Licence notices stay if the credit below is removed.

<!-- modjolt:generated end -->

Made with [ModJolt](https://github.com/modjolt/modjolt). This line may be removed. The licence notice stays.
