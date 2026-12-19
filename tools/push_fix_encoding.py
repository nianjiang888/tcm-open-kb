# -*- coding: utf-8 -*-
"""
修复 push_batch.py 的编码错误：
上一版把文件 base64 编码后作为 tree entry 的 content 提交，
但 GitHub create-tree 的 content 字段只接受明文，不认 encoding。
结果远端全部存成了 base64 字符串文本（网页打开是乱码）。

本脚本用明文 content 重建全部文件，覆盖式提交（新 tree 用远端当前 tree 作 base_tree）。

沿用 push_batch.py 的分批策略（1MiB / 400 条）和断点续传。
跳过项保持一致：offline/、.github/workflows/、超大关系网 HTML。
"""
import os, sys, json, time, subprocess, urllib.request, urllib.error

REPO_DIR = 'C:/Users/admin/WorkBuddy/2026-05-16-task-13/_github_release/tcm-open-kb'
OWNER, REPO, BRANCH = 'nianjiang888', 'tcm-open-kb', 'main'
API = 'https://api.github.com/repos/%s/%s' % (OWNER, REPO)
CKPT = os.path.join(os.environ.get('TEMP', '/tmp'), 'tcm_kb_push_fix_encoding_v1.json')

SKIP_PREFIX = ('offline/', '.github/workflows/', '_encoding_test')
SKIP_FILES = {'中医开放知识库-关系网络.html'}
MAX_BATCH_CHARS = 900 * 1024      # 明文 JSON 转义后体积上限，保守取 900K
MAX_BATCH_ENTRIES = 300
COMMIT_MSG = 'fix: 修复批量推送编码错误，5909 个文件以明文重建（此前误存为 base64 文本）'


def get_token():
    url = subprocess.check_output(
        ['git', 'remote', 'get-url', 'origin'], cwd=REPO_DIR, text=True).strip()
    m = re.search(r'https://([^@]+)@github\.com', url)
    cred = m.group(1)
    return cred.split(':', 1)[1] if ':' in cred else cred


import re
TOKEN = get_token()


def api(path, method='GET', data=None, raw_url=None):
    url = raw_url or (API + path)
    body = json.dumps(data, ensure_ascii=False).encode('utf-8') if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        'Authorization': 'token ' + TOKEN,
        'Accept': 'application/vnd.github+json',
        'Content-Type': 'application/json',
        'User-Agent': 'tcm-kb-fix-encoding',
    })
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (403, 429) and attempt < 3:
                time.sleep(5 * (attempt + 1)); continue
            raise RuntimeError('HTTP %s %s -> %s' % (e.code, method, url, e.read()[:300].decode('utf-8', 'ignore')))
        except Exception as e:
            last = e
            if attempt < 3:
                time.sleep(3 * (attempt + 1)); continue
            raise
    raise last


def load_ckpt():
    if os.path.exists(CKPT):
        try:
            with open(CKPT, encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {'done': [], 'cur_tree': None, 'head_sha': None}


def save_ckpt(c):
    with open(CKPT, 'w', encoding='utf-8') as f:
        json.dump(c, f, ensure_ascii=False)


def main():
    dry = '--dry-run' in sys.argv
    ck = load_ckpt()

    print('[1] 读取远端当前 tree / head')
    if not ck.get('cur_tree') or not ck.get('head_sha'):
        ref = api('/git/ref/heads/%s' % BRANCH)
        head = ref['object']['sha']
        commit = api('/git/commits/' + head)
        ck['head_sha'] = head
        ck['cur_tree'] = commit['tree']['sha']
        save_ckpt(ck)
    print('    head=%s tree=%s' % (ck['head_sha'][:10], ck['cur_tree'][:10]))

    print('[2] 扫描本地待修文件')
    files = []
    for root, dirs, names in os.walk(REPO_DIR):
        dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__')]
        for n in names:
            full = os.path.join(root, n)
            rel = os.path.relpath(full, REPO_DIR).replace('\\', '/')
            if rel.startswith(SKIP_PREFIX) or rel in SKIP_FILES:
                continue
            if rel.startswith('.git/'):
                continue
            if rel.endswith('.pyc') or rel.endswith('.bak') or '.bak_step' in rel:
                continue
            if rel in ck['done']:
                continue
            # 只修这次被 base64 污染的那批：node/*.html + 根级关键文件 + data/* + tools/*
            # 稳妥起见修全部（跳过项除外），已正确的明文文件覆盖写不会变坏
            size = os.path.getsize(full)
            if size > 4 * 1024 * 1024:
                continue
            files.append((rel, full, size))
    print('    待修 %d 个文件' % len(files))
    if dry:
        print('    （干跑结束）'); return

    batches, buf, buf_n = [], [], 0
    for rel, full, sz in files:
        with open(full, 'r', encoding='utf-8', errors='strict') as f:
            text = f.read()
        n = len(text.encode('utf-8'))
        if buf and (buf_n + n > MAX_BATCH_CHARS or len(buf) >= MAX_BATCH_ENTRIES):
            batches.append(buf); buf, buf_n = [], 0
        buf.append({'path': rel, 'mode': '100644', 'type': 'blob', 'content': text})
        buf_n += n
    if buf:
        batches.append(buf)
    print('    分 %d 批' % len(batches))

    print('[3] 逐批建 tree（链式 base_tree）')
    for i, batch in enumerate(batches, 1):
        if all(e['path'] in ck['done'] for e in batch):
            print('    [%d/%d] 已做过，跳过' % (i, len(batches))); continue
        payload = {'base_tree': ck['cur_tree'], 'tree': batch}
        nt = api('/git/trees', 'POST', payload)
        ck['cur_tree'] = nt['sha']
        ck['done'].extend(e['path'] for e in batch)
        save_ckpt(ck)
        print('    [%d/%d] OK  累计 %d 文件' % (i, len(batches), len(ck['done'])))

    print('[4] 提交')
    c = api('/git/commits', 'POST',
            {'message': COMMIT_MSG, 'tree': ck['cur_tree'], 'parents': [ck['head_sha']]})
    api('/git/refs/heads/%s' % BRANCH, 'PATCH', {'sha': c['sha']})
    print('    完成 commit:', c['sha'][:12])


if __name__ == '__main__':
    main()
