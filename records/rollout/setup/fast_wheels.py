"""Pin every PyPI wheel of requirements-sim-noflash.txt to the SHA-256 published by pypi.org, so a mirror can serve the files."""
import json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
src = open('requirements-sim-noflash.txt').read().splitlines()
skip = re.compile(r'^(isaacsim|nvidia|torch|leisaac)', re.I)
reqs = [l.strip() for l in src if '==' in l and not l.startswith('#') and not skip.match(l.strip())]
def get(line):
    name, ver = re.match(r'([^=\s\[]+)(?:\[[^\]]*\])?==([^\s;]+)', line).groups()
    for k in range(6):
        try:
            d = json.load(urllib.request.urlopen(f'https://pypi.org/pypi/{name}/{ver}/json', timeout=30)); break
        except Exception as e:
            err = e; time.sleep(1)
    else:
        return line, None, str(err)
    ok = [u for u in d['urls'] if u['packagetype'] == 'bdist_wheel' and (
        'none-any' in u['filename'] or ('x86_64' in u['filename'] and 'linux' in u['filename'] and 'musl' not in u['filename']
        and re.search(r'cp311|abi3|py3-none|py2.py3-none', u['filename'])))]
    return line, [u['digests']['sha256'] for u in ok], ''
out, rest = [], []
with ThreadPoolExecutor(24) as ex:
    for line, h, err in ex.map(get, reqs):
        if h: out.append(f"{line} " + ' '.join(f'--hash=sha256:{x}' for x in h))
        else: rest.append(f'{line}  # {err or "no wheel"}')
open('wheels-hashed.txt', 'w').write('\n'.join(out) + '\n')
print(len(reqs), 'PyPI pins;', len(out), 'with wheels; rest:', rest)
