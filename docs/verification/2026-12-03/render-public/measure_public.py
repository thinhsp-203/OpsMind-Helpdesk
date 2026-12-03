import collections
import datetime
import json
import math
from pathlib import Path
import platform
import statistics
import time
import urllib.request
import urllib.error

OUT = Path(__file__).resolve().parent
BASE = 'https://opsmind-helpdesk-a7ke.onrender.com'
records = []
for phase, count in [('initial', 1), ('warmup', 2), ('measured', 30)]:
    for index in range(count):
        for endpoint in ['/health', '/config']:
            at = datetime.datetime.now(datetime.timezone.utc).isoformat()
            start = time.perf_counter()
            status, error = None, None
            try:
                req = urllib.request.Request(BASE + endpoint, headers={'User-Agent': 'OpsMind-week7-readonly-measurement'})
                with urllib.request.urlopen(req, timeout=60) as response:
                    status = response.status
                    response.read()
            except urllib.error.HTTPError as exc:
                status = exc.code
            except Exception as exc:
                error = type(exc).__name__
            row = dict(phase=phase, index=index + 1, endpoint=endpoint, at_utc=at,
                       status=status, error=error, elapsed_ms=round((time.perf_counter()-start)*1000, 3))
            records.append(row)
            with (OUT / 'requests.jsonl').open('a') as f:
                f.write(json.dumps(row) + '\n')
        print(f'{phase} {index+1}/{count}', flush=True)
summary = dict(base_url=BASE, source_sha='90ccb3681b2a872970f27b2241c74d18bc75e079',
    deploy_id='dep-dc6l6a3rjlhs73a6bo60', service_id='srv-db4a69h42hec73al2a1g',
    provenance='Render Dashboard Live and last successfully deployed commit inspected before measurement',
    plan='Free', region='Ohio', client=platform.platform(), python=platform.python_version(),
    concurrency=1, transport='Python urllib; sequential requests; new HTTPS connection per request; no retries',
    scope='Client end-to-end HTTP time, including connection setup and response body; not server-only latency', results=[])
for endpoint in ['/health','/config']:
    rows = [r for r in records if r['phase']=='measured' and r['endpoint']==endpoint]
    values = sorted(r['elapsed_ms'] for r in rows)
    summary['results'].append(dict(endpoint=endpoint, samples=len(rows),
        statuses=dict(collections.Counter(str(r['status']) for r in rows)),
        failures=sum(r['status']!=200 for r in rows),
        min_ms=min(values), p50_ms=statistics.median(values), p95_ms=values[math.ceil(.95*len(values))-1],
        max_ms=max(values), mean_ms=statistics.mean(values)))
(OUT/'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(summary['results'], indent=2))
