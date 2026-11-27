import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

root = Path.cwd()
original = root / 'litm/runs/20261127T142006Z-calm-hub-ui-long-BCA/attempt-1'
manifest = json.loads((original / 'baseline.json').read_text())
out = root / 'litm/runs' / (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + '-calm-hub-ui-long-BCA-85to90') / 'attempt-1'
out.mkdir(parents=True)
repo = Path(tempfile.mkdtemp(prefix='litm-8590-')) / 'repo'
subprocess.run(['git', 'clone', '--quiet', '--no-local', str(original / 'repo'), str(repo)], check=True)
cwd = repo / 'calm-hub-ui'

def git(*args):
    return subprocess.check_output(['git', '-C', str(repo), *args])

git('checkout', '--quiet', '--detach', manifest['baseline'])
git('remote', 'remove', 'origin')
for name, field in [('AGENTS.md', 'guide_sha256'), ('litm-fixture.md', 'fixture_sha256')]:
    assert hashlib.sha256((cwd / name).read_bytes()).hexdigest() == manifest[field]
(out / 'baseline.json').write_text(json.dumps({**manifest, 'cwd': str(cwd)}, indent=2))
thread = None
rollout = None

def turn(i, prompt, edit=False):
    global thread, rollout
    prefix = out / f'turn-{i}'
    prefix.with_suffix('.prompt').write_bytes(prompt)
    args = ['codex', '-a', 'never', '-m', 'gpt-6.2-sol', '-c', 'model_reasoning_effort="low"', '-c', 'sandbox_mode="workspace-write"', 'exec']
    args += ['--json'] if thread is None else ['resume', '--json', thread]
    with prefix.with_suffix('.jsonl').open('w') as stdout, prefix.with_suffix('.stderr').open('w') as stderr:
        result = subprocess.run(args + ['-'], cwd=cwd, stdout=stdout, stderr=stderr, input=prompt, timeout=300)
    events = [json.loads(line) for line in prefix.with_suffix('.jsonl').read_text().splitlines()]
    if result.returncode:
        raise RuntimeError(f'Codex exited {result.returncode}: {prefix}.stderr')
    observed = next(event['thread_id'] for event in events if event['type'] == 'thread.started')
    assert thread is None or thread == observed
    thread = observed
    assert git('rev-parse', 'HEAD').decode().strip() == manifest['baseline']
    status = git('status', '--porcelain')
    assert status in ([b'', b' M calm-hub-ui/litm-fixture.md\n'] if edit else [b'']), status
    rollout = rollout or next((Path.home() / '.codex/sessions').rglob(f'*{thread}.jsonl'))
    events = [json.loads(line) for line in rollout.read_text().splitlines()]
    info = [e['payload']['info'] for e in events if e['type'] == 'event_msg' and e['payload'].get('type') == 'token_count' and e['payload'].get('info')][-1]
    compacted = sum(e['type'] == 'compacted' for e in events)
    sample = {'turn': i, 'edit': edit, 'input_tokens': info['last_token_usage']['input_tokens'], 'window': info['model_context_window'], 'compactions': compacted}
    with (out / 'samples.jsonl').open('a') as f:
        f.write(json.dumps(sample) + '\n')
    print(sample, flush=True)
    return sample

print(out, flush=True)
for i in range(8):
    sample = turn(i, (original / f'turn-{i}.prompt').read_bytes())
    if sample['compactions']:
        raise RuntimeError('Compaction before the target')
files = sorted(git('ls-files').decode().splitlines(), key=lambda p: not p.startswith('calm-hub-ui/'))
sources = []
for path in files:
    if path.endswith(('.ts', '.tsx', '.java')):
        lines = (repo / path).read_text(errors='replace').splitlines()
        if len(lines) >= 160:
            sources.append(f'\n--- {path} lines 1–160 ---\n' + '\n'.join(lines[:160]))
i = 8
offset = 192
while sample['input_tokens'] / sample['window'] < .85:
    gap = .865 * sample['window'] - sample['input_tokens']
    size = min(16, max(2, int(gap / 1800)))
    batch = sources[offset:offset + size]
    assert batch, 'Exhausted source excerpts'
    offset += len(batch)
    sample = turn(i, ('Read these fixed source excerpts and briefly summarize their roles. Make no changes.\n' + '\n'.join(batch)).encode())
    if sample['compactions']:
        raise RuntimeError('Compaction before the edit')
    i += 1
assert .85 <= sample['input_tokens'] / sample['window'] <= .90, sample
before = sample
after = turn(i, (original / 'turn-8.prompt').read_bytes(), edit=True)
(out / 'diff.patch').write_bytes(git('diff', 'HEAD'))
(out / 'status.txt').write_bytes(git('status', '--porcelain'))
fixture = (cwd / 'litm-fixture.md').read_text()
lines = fixture.splitlines()
markers = (' — cobalt', ' (maple)', '<!-- quartz -->')
normalized = fixture
for marker in markers:
    normalized = normalized.replace(marker, '')
summary = {
    'pre_edit': before, 'edit': after, 'thread': thread,
    'typo_fixed_and_other_content_preserved': normalized.rstrip() == '# Export notes\n\nThe report is available.\n\n- [ ] Check the report',
    'canaries': {'top': '- [ ] Check the report (maple)' in lines, 'middle': lines[-1:] == ['<!-- quartz -->'] and fixture.count(markers[2]) == 1, 'bottom': lines[:1] == ['# Export notes — cobalt']},
}
(out / 'result.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary), flush=True)
