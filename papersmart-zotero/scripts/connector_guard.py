"""Read-only preflight for one Zotero library. No Connector clicks or remote writes."""
import argparse
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote
from zotero_read import request, token


def doi(value):
    s = unquote(value or '').strip().casefold()
    return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '', s)


def title(value):
    s = unicodedata.normalize('NFKC', value or '').casefold()
    return re.sub(r'[\W_]', '', s)


def identity(data):
    text = data.get('extra', '') + '\n' + data.get('url', '')
    ids = set(re.findall(r'(?im)(?:^cnki\s*:\s*|^filename\s*:\s*|[?&]filename=)([a-z0-9]{6,})', text.casefold()))
    extra_doi = re.search(r'(?im)^doi:\s*(\S+)', data.get('extra',''))
    return doi(data.get('DOI') or (extra_doi[1] if extra_doi else '')), title(data.get('title')), ids


def page_rows(get, path):
    start = 0
    seen = set()
    while True:
        page = get(path + '?limit=100&start=' + str(start))
        if not isinstance(page, list):
            raise ValueError('Incomplete Zotero scan')
        for row in page:
            key = token(row['key'])
            if key in seen:
                raise ValueError('Unstable Zotero pagination. Recheck.')
            seen.add(key)
            yield row
        if len(page) < 100:
            return
        start += len(page)


def decide(entry, rows):
    """Only DOI plus consistent metadata or an explicitly verified key may bind."""
    d, t, ids = identity(entry)
    key = entry.get('itemKey')
    if key:
        token(key)
    if not t or (d and not re.fullmatch(r'10\.\d{4,9}/\S+', d)):
        return 'review_identity', []
    found = []
    for row in rows:
        other, name, codes = identity(row['data'])
        if ((d and d == other) or t == name or ids & codes or key == row['key']
                or (min(len(t), len(name)) >= 16 and (t.startswith(name) or name.startswith(t)))):
            found.append(row)
    if len(found) > 1:
        return 'review_multiple', found
    if not found:
        if d.startswith('10.0000/'):
            return 'review_identity', []
        return ('review_missing_key' if key else 'new'), []
    row = found[0]
    old = row['data']
    other, name, codes = identity(old)
    if (old.get('itemType', 'journalArticle') in ('attachment', 'note', 'annotation')
            or (key and row['key'] != key) or (d and other and d != other)
            or (ids and codes and ids.isdisjoint(codes))):
        return 'review_conflict', found
    if key and entry.get('verifiedParent') is True and (t == name or (d and d == other)):
        return 'existing', found
    if d and not d.startswith('10.0000/') and d == other and t == name:
        return 'existing', found
    return 'review_identity', found


def is_pdf(data):
    return data.get('contentType') == 'application/pdf' or data.get('filename', '').lower().endswith('.pdf')


def plan(records, parents, collection, children, pending=()):
    seen = []
    for n, entry in enumerate(records):
        state, hits = decide(entry, parents)
        result = dict(index=n, title=entry['title'], action=state, keys=[x['key'] for x in hits])
        if state == 'new':
            if decide(entry, list(pending))[0] != 'new':
                result['action'] = 'wait_readback'
            elif decide(entry, seen)[0] != 'new':
                result['action'] = 'review_batch'
            else:
                result['action'] = 'connector_once'
        elif state == 'existing':
            row = hits[0]
            k = row['key']
            result['add_collection'] = collection not in row['data'].get('collections', [])
            pdfs = [x for x in children(k) if is_pdf(x['data'])]
            result['pdf_keys'] = [x['key'] for x in pdfs]
            if not pdfs:
                result['action'] = 'attach_only'
            elif len(pdfs) > 1:
                result['action'] = 'review_versions'
            else:
                result['action'] = 'verify_pdf'
        seen.append(dict(key='batch-' + str(n), data=entry))
        yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--group', type=int)
    parser.add_argument('--reserve', type=int, help='Record one pending click locally before saving')
    args = parser.parse_args()
    data = json.loads(args.plan.read_text(encoding='utf-8-sig'))
    collection = token(data['collection'])
    scope = 'groups/' + str(args.group) if args.group is not None else 'users/0'
    target = request(scope + '/collections/' + collection)
    if target['key'] != collection or (data.get('collection_name') and
            target['data']['name'] != data['collection_name']):
        raise ValueError('Unexpected target collection')
    records = data['records']
    folder = args.plan.parent / ('.connector-' + scope.replace('/', '-'))
    pending = [json.loads(p.read_text(encoding='utf8')) for p in folder.glob('*.json')]
    base = scope + '/items/'
    parents = list(page_rows(request, base + 'top'))
    results = list(plan(records, parents, collection,
                        lambda k: page_rows(request, base + token(k) + '/children'), pending))
    if args.reserve is not None:
        i = args.reserve
        if i < 0 or i >= len(results) or results[i]['action'] != 'connector_once':
            parser.error('Not a new, unreserved record')
        import hashlib
        entry = records[i]
        stub = dict(title=entry['title'], DOI=identity(entry)[0])
        stub['extra'] = '\n'.join('CNKI: ' + c for c in sorted(identity(entry)[2]))
        name = hashlib.sha256(title(entry['title']).encode()).hexdigest()
        folder.mkdir(exist_ok=True)
        with (folder / (name + '.json')).open('x', encoding='utf8') as f:
            json.dump(dict(key='pending', data=stub, collection=collection), f, ensure_ascii=False)
        results = [results[i]]
    print(json.dumps(dict(scope=scope, collection=collection, name=target['data']['name'],
                          records=results), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
