"""Read-only aggregation of existing evidence; writes only alongside this script.

No Trinity import, experiment, solver, training, test or replay is executed.
Run from any directory using the project's existing Python interpreter.
"""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean, median
import csv
import hashlib
import json
import math
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
inputs = {}


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def register(path):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    inputs[str(path.relative_to(ROOT)).replace('\\', '/')] = sha(path)
    return path


def readj(path):
    return json.loads(register(path).read_text(encoding='utf-8-sig'))


def readcsv(path):
    with register(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def number(v):
    if v in ('True', True):
        return 1.0
    if v in ('False', False):
        return 0.0
    return float(v)


def same(a, b):
    return math.isclose(number(a), number(b), rel_tol=1e-10, abs_tol=1e-12)


catalog = readj('publication/tu/results_20261114_v001/catalog.json')
edition = ROOT / 'output/pdf/Trinity_TU_Resultados_20261114_v007'
summary = readcsv(edition / 'data/summary.csv')
native = {}
campaigns = []
raw_samples = []
failures = []
for entry in catalog['primary_bundles']:
    cid = entry['condition']
    bundle = ROOT / 'results/tu_main_program_20261113_v001/campaigns' / cid / 'main'
    manifest = readj(bundle / 'manifest.json')
    cfg = readj(bundle / 'config.json')
    audit = readj(bundle / 'audit.json')
    replay = readj(bundle / 'replay/replay.json')
    source = readj(bundle / 'source.json')
    readj(bundle / 'preregister.json')
    analysis = readj(bundle / 'analysis/v001/analysis.json')
    attempts = readcsv(bundle / 'analysis/v001/attempts.csv')
    native[cid] = attempts
    runner_records = [readj(p) for p in bundle.parent.glob('*.process/supervisor.json')]
    runner_s = sum(r['wall_time_s'] for r in runner_records if len(r.get('command', [])) > 3 and r['command'][3] == 'run')
    campaigns.append(dict(condition=cid, status=manifest['status'], instances=cfg['instances'],
        repetitions=cfg['repetitions'], controls=cfg['controls'],
        attempts=len(manifest['attempts']), measured=len(attempts),
        statuses=dict(Counter(x['status'] for x in manifest['attempts'].values())),
        confirmation=manifest.get('confirmation'), audit_pass=audit['pass'],
        replay_pass=replay['pass'], replay_n=len(replay['rows']), replay_scope=replay['scope'],
        elapsed_s=manifest['elapsed_s'], runner_s=runner_s, source_hash=entry['source_hash']))
    for control in cfg['controls']:
        candidates = [x for x in attempts if x['control'] == control and x['instance'] == '0' and x['repeat'] == '0']
        if not candidates:
            coverage = [c for c in analysis['coverage'] if c['control'] == control]
            if coverage and all(c['condition_status'] == 'UNSUPPORTED' for c in coverage):
                continue
            failures.append([cid, control, 'raw_sample_missing']); continue
        row = candidates[0]
        raw = bundle / 'raw' / row['id']
        job, result, supervisor = (readj(raw / f) for f in ['job.json', 'result.json', 'supervisor.json'])
        checks = {k: same(v, row[k]) for k, v in result.get('primary', {}).items()
                  if k in row and row[k] != '' and isinstance(v, (float, int, bool))}
        checks.update({k: same(result[k], row[k]) for k in ['success', 'correct']})
        checks['logical_hash'] = result['logical_hash'] == row['logical_hash']
        checks['wall_s'] = same(supervisor['wall_time_s'], row['wall_s'])
        checks['source_unit'] = job['instance'] == 0 and job['repeat'] == 0 and not job['warmup']
        raw_samples.append(dict(condition=cid, control=control, job=row['id'], checks=checks))
        if not all(checks.values()): failures.append([cid, control, 'raw_mismatch', checks])

recomputed = []
for row in summary:
    grouped = defaultdict(list)
    for a in native[row['condition']]:
        if a['control'] == row['control'] and a.get(row['metric'], '') != '':
            grouped[a['instance']].append(number(a[row['metric']]))
    values = [mean(v) for v in grouped.values()]
    got = mean(values)
    passed = same(got, row['mean']) and len(values) == int(row['n']) and all(len(v) == 3 for v in grouped.values())
    recomputed.append({**row, 'recomputed_mean': got, 'pass': passed})
    if not passed: failures.append(['summary', row, got])
with (OUT / 'tu_medias_verificadas.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(recomputed[0])); w.writeheader(); w.writerows(recomputed)

historical = {}
for key, path in [('poisson_v03','results/poisson_v0_3_run03/manifest.json'),
                  ('poisson_v04','artifacts/poisson_v0_4_regional_validation/validation.json'),
                  ('poisson_v056','artifacts/trinity_optimization_run01_validation.json'),
                  ('localized','experiments/evidence/poisson_localized_v1/summary.json'),
                  ('sid_crc','results/sid_crc_v0_2_program_run01/program.json'),
                  ('qcd','results/qcd_full_20261111/analysis/summary.json'),
                  ('p6','results/p6_full_20261111_run05/analysis.json')]:
    d = readj(path)
    historical[key] = {k:d[k] for k in ['accepted','status','attempts','measured','failures','raw_rows','invalid_rows',
        'campaign_status','confirmation','confirmatory','gate','classification','advantage_observed','verification'] if k in d}

qcd_groups = defaultdict(lambda: defaultdict(list))
with register('results/qcd_full_20261111/analysis/runs.csv').open(encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f):
        if r['problem_id'] in ['P1','P2'] and r['kind'] == 'batch' and r['variant_id'] in ['joint-C2','best-fixed','executor-scalar','classical-mlp']:
            k=(r['problem_id'],r['family'],r['variant_id'],r['quality_primary_name'])
            qcd_groups[k][r['independent_unit_id']].append(float(r['quality_primary']))
qcd_means = [dict(problem=k[0],family=k[1],variant=k[2],metric=k[3],n=len(v),mean=mean(mean(x) for x in v.values())) for k,v in sorted(qcd_groups.items())]
if len(qcd_means) != 11:
    failures.append(['qcd_reaggregation_count', len(qcd_means)])

tu7 = 'TU-T07-50-low-6459ffb6ec'
units = defaultdict(list)
for r in native[tu7]:
    units[r['instance'],r['control']].append(float(r['utility']))
cells = {k:mean(v) for k,v in units.items()}
interaction = [cells[str(i),'C4']-cells[str(i),'C3']-cells[str(i),'C2']+cells[str(i),'C1'] for i in range(30)]
native7 = readj(ROOT/'results/tu_main_program_20261113_v001/campaigns'/tu7/'main/analysis/v001/analysis.json')
stored_interaction = next(r for r in native7['interactions'] if r['metric']=='utility')
if not same(mean(interaction),stored_interaction['estimate']):
    failures.append(['interaction_mismatch'])
snapshot_comparisons = []
for rel in ['src/trinity/platform/tu/policies.py','src/trinity/platform/tu/selection.py','src/trinity/platform/tu/analysis.py','src/trinity/sid/store.py']:
    live=register(rel)
    frozen=register(ROOT/'results/tu_main_program_20261113_v001/campaigns'/tu7/'main/source_snapshot'/rel)
    snapshot_comparisons.append(dict(path=rel,live_sha256=sha(live),frozen_sha256=sha(frozen),same=sha(live)==sha(frozen)))

benchmarks = {}
for kind in ['sid','crc']:
    rows=readcsv(f'results/sid_crc_v0_2_program_run01/{kind}-canonical/benchmark.csv')
    measured=[r for r in rows if r.get('warmup','False') == 'False']
    benchmarks[kind]=dict(rows=len(rows), measured=len(measured), failed=sum(r['passed']!='True' for r in rows),
        models=sorted(set(r['model'] for r in rows)),sizes=sorted(set(int(r['size']) for r in rows)),
        seeds=len(set(r['seed'] for r in rows)),repetitions=sorted(set(r['repetition'] for r in rows),key=int))

pdf_entry=catalog['artifacts']['Trinity_TU_Resultados_Al_Corte_v1.pdf']
pdf_hash=sha(register(pdf_entry['path']))
report=dict(method='Existing CSV aggregation, native manifests and deterministic raw spot-checks; no campaign or replay executed.',
    campaigns=campaigns, total_attempts=sum(x['attempts'] for x in campaigns),
    measured_attempts=sum(x['measured'] for x in campaigns),
    manifest_hours=sum(x['elapsed_s'] for x in campaigns)/3600,
    runner_hours=sum(x['runner_s'] for x in campaigns)/3600,
    summary_means_checked=len(recomputed),raw_samples=raw_samples,
    pdf_sha256=pdf_hash,pdf_catalog_hash_match=pdf_hash==pdf_entry['sha256'],
    historical=historical,qcd_reaggregated=qcd_means,canonical_benchmarks=benchmarks,
    t07_interaction=dict(estimate=mean(interaction),n=30,negative=sum(v<0 for v in interaction),positive=sum(v>0 for v in interaction),native=stored_interaction),
    snapshot_comparisons=snapshot_comparisons,failures=failures)
changed=[p for p,h in inputs.items() if sha(ROOT/p)!=h]
report['inputs_changed_during_check']=changed
(OUT/'auditoria_ligera.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'hashes_insumos.json').write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['raw_samples','campaigns','historical']},ensure_ascii=False,indent=2))
if failures or changed:
    raise SystemExit(1)
