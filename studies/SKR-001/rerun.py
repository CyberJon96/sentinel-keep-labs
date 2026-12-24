"""Re-run all 336 sessions on macOS, preserving the archived pilot and all previous runs."""
import datetime
from pathlib import Path
import subprocess
import sys
import tempfile
import prepare
import followup
import score

def main():
    if sys.platform!='darwin' or not __debug__:
        raise SystemExit('Run this script on macOS, without -O.')
    root=prepare.ROOT
    when=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    dest=root/'runs'/when
    dest.mkdir(exist_ok=False,parents=True)
    with tempfile.TemporaryDirectory(prefix='skr-001-') as directory:
        binary=Path(directory)/'LocalJudge'
        subprocess.run(['xcrun','swiftc',str(root/'LocalJudge.swift'),'-o',str(binary)],check=True)
        for folder,module in [('pilot',prepare),('format',followup)]:
            target=dest/folder
            module.prepare(target)
            with (target/'raw.jsonl').open('xb') as f:
                subprocess.run([str(binary),str(target/'trials.json')],stdout=f,check=True)
    for name,body in score.analyze(dest).items():
        (dest/name).write_bytes(body.encode('utf-8'))
    print('New results:',dest)

if __name__=='__main__':
    main()
