"""Offline smoke test for baseline, changes, and alert persistence."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from update_aws import SOURCES

script=Path(__file__).with_name('update_aws.py')
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    fx=root/'fixtures';fx.mkdir()
    dest=root/'status.json'
    for i,(label,filename) in enumerate(SOURCES.items()):
        body='# AWS Certified CloudOps Engineer - Associate\n## Task 1.1: Capture metrics\nSource '+label+'\n'
        if label=='revisions':
            body+='## Change History\n| Version | Publication date |\n| 1.0 | September 30, 2025 |\n| 1.1 | June 1, 2026 |\n'
        (fx/filename).write_text(body+'documented content '*12,encoding='utf-8')
    def run():
        subprocess.run([sys.executable,str(script),'--fixture-dir',str(fx),'--output',str(dest)],check=True)
        return json.loads(dest.read_text())
    a=run();assert a['guide_version_detected']=='1.1' and not a['review_required']
    b=run();assert not b['review_required']
    target=fx/SOURCES['monitoring'];target.write_text(target.read_text()+'\n## Task 1.4: New skill included\n')
    c=run();assert c['changed_sources']==['monitoring']
    d=run();assert d['changed_sources']==['monitoring']
    e=json.loads(dest.read_text());e['sources']['monitoring']['approved_sha256']=e['sources']['monitoring']['sha256'];dest.write_text(json.dumps(e))
    last=run();assert not last['review_required']
    print('PASS: initial baseline, same sources, change detection, persistent flag, approval')
