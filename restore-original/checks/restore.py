"""Checks for the restore-original mod: restore a snapshot path to where it was backed up, with an explicit overwrite mode.

Starts the real Backrest server with a local restic repository in a temporary folder and calls its API the way
the web UI does (Connect JSON over HTTP, login disabled). No network.
  python3 restore.py original   the new behaviour
  python3 restore.py stock      what must not change: restoring into a new folder, refusing a folder that exists
Backrest is $BACKREST_BIN or $MODJOLT_BUILD/backrest; restic is $RESTIC_BIN, .apex/tools/restic, or restic on the PATH.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

BACKREST = os.environ.get('BACKREST_BIN') or str(Path(os.environ.get('MODJOLT_BUILD', '.')) / 'backrest')
RESTIC = os.environ.get('RESTIC_BIN') or next(
    (p for p in [str(Path.cwd() / '.apex' / 'tools' / 'restic')] if os.path.exists(p)), None) or shutil.which('restic')
REPO_PHRASE = 'throwaway-repo-for-this-check'  # a temporary restic repository, deleted after the check


def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)


def ok(msg):
    print('ok: ' + msg)


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


class World:
    """A data folder backed up once with restic, then changed, and a Backrest server that knows the repo."""

    def __init__(self):
        self.root = Path(os.path.realpath(tempfile.mkdtemp(prefix='bkr-')))
        self.data = self.root / 'data'
        self.repo = self.root / 'repo'
        (self.data / 'sub').mkdir(parents=True)
        (self.data / 'a.txt').write_text('a from the backup\n')
        (self.data / 'sub' / 'b.txt').write_text('b from the backup\n')
        env = {**os.environ, 'RESTIC_PASSWORD': REPO_PHRASE, 'RESTIC_REPOSITORY': str(self.repo),
               'RESTIC_CACHE_DIR': str(self.root / 'cache')}
        subprocess.run([RESTIC, 'init'], env=env, check=True, capture_output=True)
        r = subprocess.run([RESTIC, 'backup', '--json', str(self.data)], env=env, capture_output=True, text=True)
        if r.returncode not in (0, 3):  # 3: snapshot made, some items unreadable (reported below)
            fail('restic backup failed: ' + r.stderr[-600:])
        if r.returncode == 3:
            print('note: restic could not read: ' + ' | '.join(l for l in r.stderr.splitlines() if l.strip())[:600])
        out = r.stdout
        self.snapshot = [json.loads(l) for l in out.splitlines() if '"summary"' in l][0]['snapshot_id']
        # the live data changes after the backup
        (self.data / 'a.txt').write_text('a changed after the backup\n')
        (self.data / 'sub' / 'b.txt').unlink()
        (self.data / 'new.txt').write_text('made after the backup\n')

        cfg = {'version': 3, 'instance': 'check', 'auth': {'disabled': True},
               'repos': [{'id': 'local', 'uri': str(self.repo), 'password': REPO_PHRASE}]}
        (self.root / 'config.json').write_text(json.dumps(cfg))
        self.port = free_port()
        self.log = open(self.root / 'backrest.log', 'w')
        self.proc = subprocess.Popen(
            [BACKREST, '--bind-address', f'127.0.0.1:{self.port}', '--config-file', str(self.root / 'config.json'),
             '--data-dir', str(self.root / 'backrest-data'), '--restic-cmd', RESTIC],
            stdout=self.log, stderr=subprocess.STDOUT, env={**os.environ, 'HOME': str(self.root)})
        for _ in range(150):
            try:
                urllib.request.urlopen(f'http://127.0.0.1:{self.port}/', timeout=1)
                break
            except Exception:
                if self.proc.poll() is not None:
                    fail('backrest exited: ' + (self.root / 'backrest.log').read_text()[-800:])
                time.sleep(0.2)
        else:
            fail('backrest did not start')

    def call(self, method, body):
        req = urllib.request.Request(f'http://127.0.0.1:{self.port}/v1.Backrest/{method}', data=json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return 200, json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b'{}')

    def restore(self, **extra):
        return self.call('Restore', {'repoId': 'local', 'planId': '_unassociated_', 'snapshotId': self.snapshot, 'path': str(self.data), **extra})

    def wait_restore(self, op_id):
        for _ in range(300):
            code, res = self.call('GetOperations', {'selector': {'ids': [op_id]}})
            ops = res.get('operations', []) if code == 200 else []
            status = ops[0].get('status') if ops else None
            if status == 'STATUS_SUCCESS':
                return ops[0]
            if status in ('STATUS_ERROR', 'STATUS_SYSTEM_CANCELLED', 'STATUS_USER_CANCELLED'):
                fail(f'restore failed: {ops[0].get("displayMessage", "")}')
            time.sleep(0.2)
        fail('restore did not finish')

    def read(self, rel):
        p = self.data / rel
        return p.read_text() if p.exists() else None

    def close(self):
        self.proc.terminate()
        try:
            self.proc.wait(10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
        self.log.close()
        shutil.rmtree(self.root, ignore_errors=True)


def original():
    w = World()
    try:
        # safety: original location needs an explicit overwrite mode, and no target folder
        code, res = w.restore(toOriginalLocation=True)
        if code == 200 or 'overwrite' not in json.dumps(res).lower():
            fail(f'restoring to the original location without an overwrite mode must be refused: {code} {res}')
        ok('to the original location without an overwrite mode: refused (' + res.get('code', '') + ')')
        code, res = w.restore(toOriginalLocation=True, overwrite='always', target=str(w.root / 'elsewhere'))
        if code == 200:
            fail('original location together with a target folder must be refused')
        ok('original location together with a target folder: refused')
        code, res = w.restore(toOriginalLocation=True, overwrite='sometimes')
        if code == 200:
            fail('an unknown overwrite mode must be refused')
        ok('an unknown overwrite mode: refused')
        if w.read('a.txt') != 'a changed after the backup\n':
            fail('a refused request changed files')

        # never: missing files come back, changed files are left alone
        code, res = w.restore(toOriginalLocation=True, overwrite='never')
        if code != 200:
            fail(f'restore to the original location (never) failed: {code} {res}')
        op = w.wait_restore(res['operationId'])
        if w.read('sub/b.txt') != 'b from the backup\n':
            fail('overwrite=never: the deleted file was not restored to its original place')
        if w.read('a.txt') != 'a changed after the backup\n':
            fail('overwrite=never replaced a changed file')
        target = op.get('operationRestore', {}).get('target')
        if target != str(w.data.parent):
            fail(f'the operation log should show the real target, {w.data.parent}, not {target!r}')
        ok('overwrite=never: sub/b.txt is back in place, the changed a.txt is kept; the log shows the target')

        # always: changed files are replaced by the backup; files that are not in the backup stay
        code, res = w.restore(toOriginalLocation=True, overwrite='always')
        if code != 200:
            fail(f'restore to the original location (always) failed: {code} {res}')
        op = w.wait_restore(res['operationId'])
        if w.read('a.txt') != 'a from the backup\n':
            fail('overwrite=always did not put a.txt back as it was in the backup')
        if w.read('new.txt') != 'made after the backup\n':
            fail('a file that is not in the backup was removed')
        if op.get('operationRestore', {}).get('overwrite') != 'always':
            fail('the operation log should record the overwrite mode')
        ok('overwrite=always: a.txt is as in the backup, new.txt is untouched; the log records the mode')
        print('OK: restore to the original location, only with an explicit overwrite mode')
    finally:
        w.close()


def stock():
    w = World()
    try:
        target = w.root / 'restored'
        code, res = w.restore(target=str(target))
        if code != 200:
            fail(f'restore into a new folder failed: {code} {res}')
        w.wait_restore(res['operationId'])
        if (target / 'data' / 'a.txt').read_text() != 'a from the backup\n':
            fail('restore into a new folder did not produce data/a.txt')
        if w.read('a.txt') != 'a changed after the backup\n':
            fail('restore into a new folder touched the original data')
        ok('restore into a new folder works as before and leaves the original data alone')
        code, res = w.restore(target=str(w.data))
        if code == 200:
            fail('restoring into a folder that already exists must still be refused')
        ok('restoring into a folder that already exists is still refused: ' + res.get('message', '')[:80])
        print('OK: restoring into a new folder is unchanged')
    finally:
        w.close()


if __name__ == '__main__':
    if not RESTIC:
        fail('restic not found: set RESTIC_BIN')
    {'original': original, 'stock': stock}[sys.argv[1]]()
