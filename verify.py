#!/usr/bin/env python3
"""Validate the offline artifact, provenance and browser interactions. No network required."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parent
html = (ROOT / 'index.html').read_text()
data = json.loads((ROOT / 'data.json').read_text())
embedded = re.search(r'<script id="atlas-data" type="application/json">(.*?)</script>', html, re.S)
assert embedded and json.loads(embedded.group(1)) == data, 'Embedded and standalone data differ'
assert data['records'] == [], 'Supplied sources contain no postcode count observations'
manifest = json.loads((ROOT / 'data/manifest.json').read_text())
for raw, source in zip(manifest['sources'], data['sources'], strict=True):
    assert source['label'] == raw['label']
    assert source['usable'] == raw['usable']
    assert source['http_code'] == raw['http_code']
    if raw['usable']:
        blob = (ROOT / source['path']).read_bytes()
        assert len(blob) == raw['bytes']
        assert hashlib.sha256(blob).hexdigest() == raw['sha256'] == source['sha256']
assert not re.search(r'<(?:script|link|iframe|img)[^>]+(?:src|href)=["\']https?://', html, re.I)
assert not re.search(r'\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(', html)
assert '<title>AU Business-Density Atlas by Postcode</title>' in html
scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
for script in scripts:
    subprocess.run(['node', '--check', '-'], input=script, text=True, check=True, capture_output=True)
print('PASS: data parity, source hashes, offline constraints and JavaScript syntax')
if '--browser' not in sys.argv:
    print('UNRUN: browser interactions (opt in with --browser; this sandbox blocks Chrome startup)')
    sys.exit(0)
chrome = shutil.which('google-chrome') or shutil.which('chromium')
assert chrome, 'A local Chromium browser is required for the interaction checks'
checks = r'''
<script>
try {
 const check=(ok,message)=>{if(!ok)throw new Error(message);};
 check(document.querySelectorAll('.source-card').length===2,'Source cards missing');
 check(document.querySelector('#record-count').textContent==='0','Record coverage incorrect');
 document.querySelector('#postcode').value='0800';
 document.querySelector('#search-form').requestSubmit();
 check(document.querySelector('#lookup-result').textContent.includes('0800'),'Leading zero lost');
 check(document.querySelector('#lookup-result').textContent.includes('No business-count observation'),'Missing count misrepresented');
 document.querySelector('#postcode').value='ABC';
 document.querySelector('#search-form').requestSubmit();
 check(document.querySelector('#postcode').getAttribute('aria-invalid')==='true','Invalid postcode accepted');
 document.querySelector('#state').value='SA';
 document.querySelector('#state').dispatchEvent(new Event('change'));
 check(document.querySelector('#coverage-note').textContent.includes('No local source file'),'Unsupplied state misrepresented');
 document.querySelector('#table-button').click();
 check(!document.querySelector('#table-view').hidden&&document.querySelector('#map-view').hidden,'Table toggle failed');
 check(document.querySelector('#table-title').textContent==='South Australia','State selection lost');
 document.querySelector('#map-button').click();
 document.querySelector('[data-state="NSW"]').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));
 check(document.querySelector('#state').value==='NSW','Keyboard map selection failed');
 check(sourceStatus({usable:false,http_code:'503'})==='source unavailable (HTTP 503)','Unavailable source status wrong');
 document.documentElement.dataset.testResult='PASS';
} catch(e) { document.documentElement.dataset.testResult='FAIL: '+e.message; }
</script>
'''
with tempfile.TemporaryDirectory(prefix='atlas-verify-') as tmp:
    test = Path(tmp) / 'test.html'
    test.write_text(html.replace('</body>', checks + '</body>'))
    result = subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-dev-shm-usage',
        '--disable-background-networking', '--disable-component-update', '--no-first-run',
        '--no-default-browser-check', '--host-resolver-rules=MAP * ~NOTFOUND',
        '--user-data-dir=' + str(Path(tmp) / 'profile'), '--dump-dom', test.as_uri()],
        text=True, capture_output=True, timeout=45)
    assert result.returncode == 0, result.stderr[-1000:]
    assert 'data-test-result="PASS"' in result.stdout, 'Browser interaction checks failed: ' + result.stdout[:400]
print('PASS: data parity, source hashes, offline constraints, JavaScript syntax and browser interactions')
