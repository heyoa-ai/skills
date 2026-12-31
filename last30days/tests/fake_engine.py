"""Stands in for last30days.py. What each source does is in fake.json in the working directory."""
import json, sys, time
from pathlib import Path
import os
fake = json.loads(Path('fake.json').read_text()) if Path('fake.json').exists() else {}
Path(f'env-{os.getpid()}.json').write_text(json.dumps({'env': dict(os.environ), 'argv': sys.argv[1:]}))
if '--diagnose' in sys.argv:
    if fake.get('broken'):
        sys.exit(1)
    print('{"available_sources": []}')
    sys.exit()
source = sys.argv[sys.argv.index('--search') + 1]
plan = json.load(sys.stdin)
assert plan['subqueries'][0]['sources'] == [source]
act = fake.get(source, {'state': 'no-results'})
if act.get('hang'):
    time.sleep(60)
if act.get('ask'):  # as last30days does, with the address and the key it was given
    import urllib.request
    base, headers, body = ((os.environ['XAI_BASE_URL'], {'Authorization': 'Bearer ' + os.environ['XAI_API_KEY']}, b'{}') if source == 'x' else
                           (os.environ['SCRAPECREATORS_BASE_URL'], {'x-api-key': os.environ['SCRAPECREATORS_API_KEY']}, None))
    try:
        urllib.request.urlopen(urllib.request.Request(base + act['ask'], body, headers), timeout=20).read()
    except OSError:
        pass
if act.get('crash'):
    sys.exit('Traceback: something broke')
if act.get('off'):
    sys.exit('None of the sources in --search can run here: ' + source)
print(json.dumps({'items_by_source': {source: act.get('items', [])}, 'source_status': {source: {'state': act.get('state', 'ok'), 'detail': act.get('detail')}}}))
