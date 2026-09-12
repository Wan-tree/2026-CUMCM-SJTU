"""Mechanically inline AI-only TeX fragments and archive their originals."""
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / 'main_ai.tex'
FRAGMENTS = [
    'ai_version/sections/question2.tex',
    'ai_version/sections/question3.tex',
    'ai_version/sections/q23_validation.tex',
    'ai_version/figures/q3_flow.tex',
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    human_hash = digest(ROOT / 'main.tex')
    original = TARGET.read_text()
    if not all((ROOT / name).is_file() for name in FRAGMENTS):
        raise RuntimeError('Expected source fragments are missing; no changes made.')

    def inline(match):
        name = match.group(1)
        if name not in FRAGMENTS and name != 'commons/preamble.tex':
            return match.group(0)
        content = (ROOT / name).read_text()
        content = re.sub(r'\\input\{([^}]+)\}', inline, content)
        return '\n% BEGIN merged: ' + name + '\n' + content.rstrip() + '\n% END merged: ' + name + '\n'

    merged = re.sub(r'\\input\{([^}]+)\}', inline, original)
    if re.search(r'\\(?:input|include)\{', merged):
        raise RuntimeError('An unresolved TeX dependency remains; no changes made.')
    archive = ROOT / 'ai_version/tex_fragments_before_merge.zip'
    if archive.exists():
        raise RuntimeError('Archive already exists; refusing to overwrite it.')
    with ZipFile(archive, 'w', ZIP_DEFLATED) as zipped:
        for name in FRAGMENTS:
            zipped.write(ROOT / name, name)
    TARGET.write_text(merged)
    # Compare every archived source with the original before removing it.
    with ZipFile(archive) as zipped:
        for name in FRAGMENTS:
            assert zipped.read(name) == (ROOT / name).read_bytes()
    for name in FRAGMENTS:
        (ROOT / name).unlink()
    assert digest(ROOT / 'main.tex') == human_hash
    print(json.dumps({'merged_fragments': FRAGMENTS,
                      'shared_preamble': 'inlined for AI; original retained',
                      'archive': str(archive), 'main_tex_sha256': human_hash},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
