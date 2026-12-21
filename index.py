"""Build deterministic archives and a searchable catalog."""
import hashlib, json, zipfile, io
from pathlib import Path
from jsonschema import Draft202012Validator
from PIL import Image

root = Path(__file__).resolve().parent
validator = Draft202012Validator(json.loads((root/'story.schema.json').read_text()))
packages = root/'packages'
packages.mkdir(exist_ok=True)
entries = []
errors = []

def build(folder):
    s = json.loads((folder/'story.json').read_text(encoding='utf-8'))
    validator.validate(s)
    if s['id'] != folder.name:
        raise ValueError('ID must match directory')
    images = {s['cover']}
    ids = set()
    for c in s['chapters']:
        if c['id'] in ids:
            raise ValueError('Duplicate chapter ID')
        ids.add(c['id'])
        if 'image' in c:
            images.add(c['image'])
        for line in c['lines']:
            for word, kana, gloss in line[1:]:
                if any('一' <= ch <= '龯' for ch in word) and not kana.strip():
                    raise ValueError('Missing kana for '+word)
    data = json.dumps(s, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode()
    if len(data)>1048576:
        raise ValueError('Story exceeds 1 MiB')
    output = io.BytesIO()
    with zipfile.ZipFile(output,'w') as archive:
        archive.writestr(zipfile.ZipInfo('story.json'),data)
        for name in sorted(images):
            file = folder/name
            if file.is_symlink() or file.stat().st_size>2097152:
                raise ValueError('Invalid or oversized image '+name)
            with Image.open(file) as img:
                if img.format not in ('WEBP','JPEG','PNG') or max(img.size)>2048 or img.is_animated:
                    raise ValueError('Invalid image '+name)
                img.load()
            archive.writestr(zipfile.ZipInfo(name),file.read_bytes())
    raw = output.getvalue()
    if len(raw)>8388608:
        raise ValueError('Package exceeds 8 MiB')
    entry = {k:s[k] for k in ('id','title','titleKana','english','synopsis','level')}
    entry.update(chapters=len(s['chapters']),sha256=hashlib.sha256(raw).hexdigest(),tags=s.get('tags',[]))
    return entry, raw

for folder in sorted((root/'stories').iterdir()):
    if not folder.is_dir():
        continue
    try:
        entry,raw = build(folder)
        entries.append(entry)
        (packages/(folder.name+'.yomu.tmp')).write_bytes(raw)
    except Exception as exc:
        errors.append(f'{folder.name}: {str(exc)[:400]}')
if errors or not entries:
    raise SystemExit('\n'.join(errors) or 'No stories')
index = json.dumps(dict(schema=2,stories=entries),ensure_ascii=False,indent=2)+'\n'
if len(index.encode())>1048576:
    raise SystemExit('Index exceeds 1 MiB')
for entry in entries:
    (packages/(entry['id']+'.yomu.tmp')).replace(packages/(entry['id']+'.yomu'))
(root/'index.json').write_text(index,encoding='utf-8')
print(f'Built {len(entries)} stories')
