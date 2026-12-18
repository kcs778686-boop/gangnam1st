"""Publish the generated static site with the existing CloudFront URL layout."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
from xml.etree import ElementTree

DOMAIN = 'gangnam1st.com'
DISTRIBUTION = 'E3ET6DMUCMGM0E'
ROOT = Path('public')
HOME = 'full1'
CACHE = 'public, max-age=60, s-maxage=60, must-revalidate'
TYPES = {'.webp': 'image/webp', '.svg': 'image/svg+xml', '.css': 'text/css; charset=utf-8',
         '.js': 'application/javascript; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
         '.xml': 'application/xml; charset=utf-8', '.html': 'text/html; charset=utf-8'}


def aws(*args):
    out = subprocess.check_output(['aws', '--no-cli-pager', '--output', 'json', *args])
    return json.loads(out or b'{}')


def files():
    routes = routes_for_site()
    result = {}
    for key, name in routes.items():
        path = ROOT / name
        if name.startswith('/') or '..' in path.parts or not path.is_file() or path.is_symlink():
            raise ValueError(name)
        if key.startswith('/') or '..' in key or key in result or not key:
            raise ValueError(key)
        if path.suffix == '.html' and ('<h1' not in path.read_text() and key != '_errors/404.html'):
            raise ValueError('Invalid document: ' + name)
        result[key] = path
    ElementTree.parse(ROOT/'sitemap.xml')
    if not {HOME, 'robots.txt', 'sitemap.xml', '_errors/404.html'} <= result.keys():
        raise ValueError('Missing core files')
    return result


def local_hash(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def remote(bucket):
    rows = aws('s3api', 'list-objects-v2', '--bucket', bucket)
    return {r['Key']:r['ETag'].strip('"') for r in rows.get('Contents', [])}


def check_https(key):
    route = '/' + (key.removesuffix('index.html') if key.endswith('/index.html') or key == 'index.html' else key)
    url = 'https://' + DOMAIN + quote(route)
    with urllib.request.urlopen(url, timeout=20) as res:
        if res.status != 200 or res.geturl() != url or res.read() != files_by_key[key].read_bytes():
            raise RuntimeError('Unexpected live bytes or status for ' + route)


def deploy():
    config = aws('cloudfront', 'get-distribution', '--id', DISTRIBUTION)['Distribution']['DistributionConfig']
    origin = config['Origins']['Items'][0]
    bucket, suffix = origin['DomainName'].split('.s3.', 1)
    if (set(config['Aliases']['Items']) != {DOMAIN, 'www.'+DOMAIN}
            or not bucket.startswith(DOMAIN.replace('.', '-')+'-site-')
            or suffix != 'ap-northeast-2.amazonaws.com' or origin.get('OriginPath')):
        raise RuntimeError('Review CloudFront configuration')
    wanted = {key:local_hash(path) for key,path in files_by_key.items()}
    previous = remote(bucket)
    changed = [k for k in wanted if previous.get(k) != wanted[k]]
    if os.environ.get('AUDIT_ONLY') == 'true' and previous != wanted:
        raise RuntimeError('First deployment requires exact agreement with S3. No files written.')
    for key in sorted(changed, key=lambda k: (k == HOME, not k.startswith('assets/'), k)):
        path = files_by_key[key]
        condition = ['--if-match', '"'+previous[key]+'"'] if key in previous else ['--if-none-match', '*']
        cache = 'public,max-age=86400' if path.suffix == '.webp' else CACHE
        result = aws('s3api','put-object','--bucket',bucket,'--key',key,'--body',str(path),
                     '--cache-control',cache,'--content-type',TYPES[path.suffix],*condition)
        if result['ETag'].strip('"') != wanted[key]:
            raise RuntimeError('ETag mismatch: '+key)
    current = remote(bucket)
    if any(current.get(k) != v for k,v in wanted.items()):
        raise RuntimeError('S3 verification failed')
    print(f'S3 verified {len(wanted)} files. Uploaded {len(changed)}.')
    if changed:
        job = aws('cloudfront','create-invalidation','--distribution-id',DISTRIBUTION,'--paths','/*')
        aws('cloudfront','wait','invalidation-completed','--distribution-id',DISTRIBUTION,
            '--id',job['Invalidation']['Id'])
    verify = [k for k,p in files_by_key.items() if k != '_errors/404.html' and
              (p.suffix in {'.html','.xml','.txt'} or k in changed)]
    for attempt in range(3):
        try:
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(check_https, verify))
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(15)
    print(f'HTTPS verified {len(verify)} URLs.')


# Source-only photos never published to this S3 origin.
EXCLUDED = {
    'assets/amber-chandelier-480.webp',
    'assets/amber-chandelier-840.webp',
    'assets/amber-entry-hall-480.webp',
    'assets/amber-entry-hall-840.webp',
    'assets/city-meeting-lights-480.webp',
    'assets/city-meeting-lights-840.webp',
    'assets/curbside-taxi-480.webp',
    'assets/curbside-taxi-840.webp',
    'assets/dinner-gathering-table-480.webp',
    'assets/dinner-gathering-table-840.webp',
    'assets/evening-drinks-table-480.webp',
    'assets/evening-drinks-table-840.webp',
    'assets/evening-traffic-lights-480.webp',
    'assets/evening-traffic-lights-840.webp',
    'assets/gangnam-city-panorama-1672.webp',
    'assets/gangnam-city-panorama-640.webp',
    'assets/gangnam-city-panorama-960.webp',
    'assets/group-music-microphones-480.webp',
    'assets/group-music-microphones-840.webp',
    'assets/lamp-lit-dining-table-480.webp',
    'assets/lamp-lit-dining-table-840.webp',
    'assets/lamplit-lounge-chair-480.webp',
    'assets/lamplit-lounge-chair-840.webp',
    'assets/pickup-passenger-cabin-1672.webp',
    'assets/pickup-passenger-cabin-640.webp',
    'assets/pickup-passenger-cabin-960.webp',
    'assets/pickup-rear-seat-480.webp',
    'assets/pickup-rear-seat-840.webp',
    'assets/room-stage-microphone-1672.webp',
    'assets/room-stage-microphone-640.webp',
    'assets/room-stage-microphone-960.webp',
    'assets/velvet-lounge-seat-1672.webp',
    'assets/velvet-lounge-seat-640.webp',
    'assets/velvet-lounge-seat-960.webp',
    'assets/warm-entry-corridor-1672.webp',
    'assets/warm-entry-corridor-640.webp',
    'assets/warm-entry-corridor-960.webp',
}


def routes_for_site():
    routes = {}
    for route, name in json.loads((ROOT/'routes.json').read_text()).items():
        routes[route.lstrip('/')] = name
    routes['_errors/404.html'] = '404.html'
    for path in ROOT.rglob('*'):
        if not path.is_file() or path.suffix not in TYPES or path.suffix == '.html':
            continue
        key = path.relative_to(ROOT).as_posix()
        if key in EXCLUDED:
            continue
        routes[key] = key
    return routes


if __name__ == '__main__':
    files_by_key = files()
    deploy()
