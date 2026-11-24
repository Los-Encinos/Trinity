"""Check new Markdown documents and preserved source hashes; no experiment runs."""
from pathlib import Path
from urllib.parse import unquote
import hashlib
import json
import re
import unicodedata

OUT = Path(__file__).resolve().parent
DOCS = OUT.parent
ROOT = DOCS.parents[1]


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def heading_slug(heading):
    # Sufficient for the plain-text, unique headings linked by these documents.
    heading = re.sub(r'[`*_]', '', heading.lower())
    return ''.join(c for c in heading if c == '-' or not unicodedata.category(c).startswith(('P', 'S'))).replace(' ', '-')


documents = sorted(DOCS.glob('*.md'))
broken = []
bad_anchors = []
bad_tables = []
encoding_errors = []
links = []
document_hashes = {}
output = OUT / 'validacion_documental.json'
# Materialize this output so its deliberate link is checked on the first run.
if not output.exists():
    output.write_text('{}\n', encoding='utf-8')
for doc in documents:
    body = doc.read_text(encoding='utf-8')
    document_hashes[doc.name] = sha(doc)
    if '\ufffd' in body:
        encoding_errors.append(doc.name)
    for match in re.finditer(r'\[[^\]\n]*\]\(([^\n)]+)\)', body):
        target = match.group(1)
        if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target):
            continue
        target, _, anchor = target.partition('#')
        dest = (doc.parent / unquote(target)).resolve() if target else doc
        record = dict(document=doc.name, target=target, anchor=anchor)
        links.append(record)
        if not dest.exists():
            broken.append(record)
        elif anchor and dest.suffix == '.md':
            headings = re.findall(r'^#{1,6} (.+)$', dest.read_text(encoding='utf-8'), re.M)
            if unquote(anchor) not in {heading_slug(h) for h in headings}:
                bad_anchors.append(record)
    expected_columns = None
    for line_no, line in enumerate(body.splitlines(), 1):
        if line.startswith('|'):
            columns = len(re.split(r'(?<!\\)\|', line)) - 2
            if expected_columns is None:
                expected_columns = columns
            elif columns != expected_columns:
                bad_tables.append(dict(document=doc.name, line=line_no, expected=expected_columns, actual=columns))
        else:
            expected_columns = None

sources = json.loads((OUT / 'hashes_insumos.json').read_text(encoding='utf-8'))
changed_sources = [p for p, expected in sources.items() if sha(ROOT / p) != expected]
audit = json.loads((OUT / 'auditoria_ligera.json').read_text(encoding='utf-8'))
checks = {
    'ten_documents': len(documents) == 10,
    'local_links_exist': not broken,
    'heading_anchors_resolve': not bad_anchors,
    'table_columns_consistent': not bad_tables,
    'utf8_no_replacement_characters': not encoding_errors,
    'recorded_source_hashes_unchanged': not changed_sources,
    'evidence_failures_empty': not audit['failures'],
    'evidence_inputs_unchanged': not audit['inputs_changed_during_check'],
    'pdf_hash_matches_catalog': audit['pdf_catalog_hash_match'],
    'four_inspected_files_match_snapshot': len(audit['snapshot_comparisons']) == 4 and all(x['same'] for x in audit['snapshot_comparisons']),
    'summary_count_617': audit['summary_means_checked'] == 617,
    'raw_samples_59': len(audit['raw_samples']) == 59,
    'all_raw_sample_checks_pass': all(all(x['checks'].values()) for x in audit['raw_samples']),
    'native_counts_match': audit['total_attempts'] == 7080 and audit['measured_attempts'] == 5310,
}
result = dict(
    scope='Local links, Markdown table structure, recorded source integrity and existing evidence outputs; no external URL availability test.',
    pass_all=all(checks.values()), checks=checks, document_count=len(documents), local_link_count=len(links),
    recorded_source_count=len(sources), broken_links=broken, unresolved_anchors=bad_anchors,
    table_issues=bad_tables, encoding_errors=encoding_errors, changed_sources=changed_sources,
    document_sha256=document_hashes,
)
output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
if not result['pass_all']:
    raise SystemExit(1)
