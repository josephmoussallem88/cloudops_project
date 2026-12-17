#!/usr/bin/env python3
"""Refresh an AWS SOA-C03 official source snapshot. No automatic answer-key changes."""
import argparse
import datetime as dt
import hashlib
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://docs.aws.amazon.com/aws-certification/latest/sysops-administrator-associate-03/'
SOURCES = {
    'overview': 'sysops-administrator-associate-03.md',
    'revisions': 'soa-03-revisions.md',
    'monitoring': 'sysops-administrator-associate-03-domain1.md',
    'reliability': 'sysops-administrator-associate-03-domain2.md',
    'deployment': 'sysops-administrator-associate-03-domain3.md',
    'security': 'sysops-administrator-associate-03-domain4.md',
    'networking': 'sysops-administrator-associate-03-domain5.md',
    'in_scope_services': 'soa-03-in-scope-services.md',
    'out_of_scope_services': 'soa-03-out-of-scope-services.md',
}

def get_text(label, name, fixture):
    if fixture:
        text = (fixture / name).read_text(encoding='utf-8')
    else:
        req = urllib.request.Request(BASE + name, headers={'User-Agent': 'SOA-C03-Diagnostic-Monitor/1.0'})
        with urllib.request.urlopen(req, timeout=25) as resp:
            if resp.status != 200:
                raise RuntimeError(f'{label}: HTTP {resp.status}')
            raw = resp.read(700_001)
            if len(raw) > 700_000:
                raise RuntimeError(f'{label}: source exceeds size limit')
            text = raw.decode('utf-8')
    if len(text) < 150 or 'CloudOps' not in text and label in ('overview', 'revisions'):
        raise RuntimeError(f'{label}: source invalid or unexpectedly short')
    return text

def normalize(text):
    # Ignore whitespace-only HTML/markdown changes but preserve actual words and tables.
    return ' '.join(text.split())

def headings(text):
    out = []
    for line in text.splitlines():
        m = re.match(r'^#{2,4}\s+(.*)', line)
        if m:
            title = re.sub(r'<[^>]+>', '', m.group(1)).strip()
            title = re.sub(r'\s{2,}', ' ', title)
            if title and not title.lower().startswith(('topics', 'survey')):
                out.append(title[:160])
    return out[:35]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--fixture-dir', type=Path, help='Offline fixtures for testing; never use for production')
    parser.add_argument('--output', type=Path, default=ROOT / 'data' / 'official_status.json')
    args = parser.parse_args()
    old = json.loads(args.output.read_text(encoding='utf-8')) if args.output.exists() else {}
    previous = old.get('sources', {})
    sources = {}
    changed = []
    for label, name in SOURCES.items():
        text = get_text(label, name, args.fixture_dir)
        digest = hashlib.sha256(normalize(text).encode()).hexdigest()
        prev = previous.get(label, {})
        # After initial baseline, every changed source remains flagged until reviewed.
        approved = prev.get('approved_sha256', digest)
        pending = approved != digest
        if pending:
            changed.append(label)
        sources[label] = {
            'url': BASE + name,
            'sha256': digest,
            'approved_sha256': approved,
            'review_required': pending,
            'focus_headings': headings(text) if label in ('monitoring','reliability','deployment','security','networking') else [],
        }
    # Detect version from revision history; keep it informational, not a proof of exam readiness.
    rev = get_text('revisions', SOURCES['revisions'], args.fixture_dir)
    version_rows = re.findall(r'\|\s*(\d+\.\d+)\s*\|\s*([^|\n]+)\|', rev)
    current_version = version_rows[-1][0] if version_rows else 'See official revisions page'
    payload = {
        'schema': 1,
        'exam': 'SOA-C03',
        'guide_version_detected': current_version,
        'last_checked_utc': dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        'monitoring': 'automated source checks, not automatic validation of question correctness',
        'review_required': bool(changed),
        'changed_sources': changed,
        'sources': sources,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('Checked', len(sources), 'official sources; review required:', ', '.join(changed) or 'none')

if __name__ == '__main__':
    main()
