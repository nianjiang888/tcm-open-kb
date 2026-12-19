#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中医开放知识库 · 站点构建器
一份源数据 → 瘦版(index.html) + 离线版(offline/完整版.html) + corpus + search index

用法： python tcm-kb-site/tools/build.py
"""
import json, os, re, pathlib

# 仓库内相对路径：脚本在 tools/ 下，父目录即仓库根
ROOT = str(pathlib.Path(__file__).resolve().parent.parent)
KB   = ROOT + '/source'
SITE = ROOT
ORIGINAL_BUILDER = ROOT + '/builder/_build_tcm_network.py'


def jload(p):
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)


def jdump(obj, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def wtext(s, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


def rep_once(s, old, new, label):
    cnt = s.count(old)
    if cnt != 1:
        raise RuntimeError('锚点 [%s] 出现 %d 次，期望 1 次' % (label, cnt))
    return s.replace(old, new, 1)


# ---------- 1. 读源数据 ----------
print('[1] 读取源数据')
nodes = jload(KB + '/data/nodes.json')
edges = jload(KB + '/data/edges.json')
display = jload(KB + '/data/_step7_display.json')
# 第47步：补齐高亮词表（药/方/证/法 全量）与繁体单字表（615→1757）
# 覆盖 step7 的旧版本，前端逻辑不变，只是词更全、繁体真能转。
_hl47 = KB + '/data/_step47_hl.json'
_fan47 = KB + '/data/_step47_fan_char.json'
if os.path.exists(_hl47):
    display['hl'] = jload(_hl47)['hl']
    print('    高亮词表已升级: ' + ' / '.join(
        '%s %d' % (k, len(v)) for k, v in display['hl'].items()))
if os.path.exists(_fan47):
    display['fan_char'] = jload(_fan47)
    print('    繁体单字表已升级: %d 字' % len(display['fan_char']))

# 第48步：整句繁体映射 341 KB，是全站 display 里最大的一块，但只有详情页的
# T() 会用到，首屏完全不需要。外置成 data/fan_sent.js，切繁体时再 fetch。
# 瘦版腾出的 300+ KB 余量给后续数据增长留空间（现仅剩 38 KB 太紧）。
fan_sent = display.pop('fan', {})
if fan_sent:
    wtext('window.__FAN_SENT__ = ' + json.dumps(
        fan_sent, ensure_ascii=False, separators=(',', ':')) + ';',
        SITE + '/data/fan_sent.js')
    print('    整句繁体表外置: %d 条 / %.0f KiB' % (
        len(fan_sent), os.path.getsize(SITE + '/data/fan_sent.js') / 1024))

print('    节点 %d / 边 %d' % (len(nodes['nodes']), len(edges['edges'])))

# ---------- 2. 拆正文 ----------
print('[2] 拆分正文 corpus')
book_of = {}
for ed in edges['edges']:
    if ed.get('type') == 'entry_book':
        book_of[ed['from']] = ed['to']

# 纯详情展示字段：首屏渲染不用，点开详情/阅读才需要。
# 外置到 details.js，主脚本前同步加载并合并回 byId，前端逻辑零改动。
STRIP_DETAIL = {
    'evidence','boundary','source_book','usage','contributor','indication','effect',
    'ingredients_raw','neijing_source','review_state','full_text_ref','netdisk_path',
    'demoted_from','entry_id','formula_kind','comment','remark',
    # 第39步补方后新增的详情展示字段（搜索/关系图都不用，点开详情才读）
    'composition','cross_check','chapter','meridian','formula_type',
    'indication_source','effect_source','source_type','status','formula_count_from_entries','formula_note',
    # 第41步：681 首和剂局方新方让骨架破 1.5M 红线。source 全在详情/阅读渲染用，
    # 首屏关系图与搜索只用 name/alias/portrait/category，外置 source 到 details.js。
    'source','question','content_filled',
}

groups = {}       # bid -> {entry_id: portrait}
manifest = {}     # entry_id -> {book, len}
skeleton = []
details = {}      # node_id -> 详情字段（外置）
for node in nodes['nodes']:
    y = dict(node)
    p = y.pop('portrait', None)
    if isinstance(p, str) and p:
        bid = book_of.get(node['id'], '_orphan')
        groups.setdefault(bid, {})[node['id']] = p
        y['portrait_len'] = len(p)
        y['corpus'] = bid
        manifest[node['id']] = {'book': bid, 'len': len(p)}
    d = {k: y.pop(k) for k in STRIP_DETAIL if k in y}
    if d:
        details[node['id']] = d
    skeleton.append(y)

for bid, entries in groups.items():
    jdump(entries, SITE + '/data/corpus/' + bid + '.json')
jdump({'count': len(manifest), 'entries': manifest}, SITE + '/data/manifest.json')
# 详情字段外置：主脚本前同步加载，合并回 byId（前端逻辑零改动）
wtext('window.__DETAILS__ = ' + json.dumps(details, ensure_ascii=False, separators=(',', ':')) + ';',
      SITE + '/data/details.js')
print('    corpus %d 个文件 / %d 篇正文' % (len(groups), len(manifest)))
print('    details.js %d 节点 / %.2f MiB' % (
    len(details), os.path.getsize(SITE + '/data/details.js') / 1024 / 1024))

# 第46步：逐字注音表外置。阅读面板逐字注音需要 5000+ 汉字的单字拼音，
# 塞进 HTML 会撑爆瘦版 1.5 MiB 红线，所以写成独立 data/char_pinyin.js，
# 前端进阅读视图时才 fetch（ensureCharPinyin），不进首屏。
char_py_path = KB + '/data/_step46_char_pinyin.json'
if os.path.exists(char_py_path):
    chpy = jload(char_py_path)
    wtext('window.__CHPY__ = ' + json.dumps(chpy, ensure_ascii=False, separators=(',', ':')) + ';',
          SITE + '/data/char_pinyin.js')
    print('    char_pinyin.js %d 字 / %.1f KiB' % (
        len(chpy), os.path.getsize(SITE + '/data/char_pinyin.js') / 1024))
else:
    print('    [警告] 缺 data/_step46_char_pinyin.json，阅读面板注音将退化为词表兜底')
for bid in sorted(groups, key=lambda b: -len(groups[b])):
    print('      %-10s %4d 篇  %6.2f MiB' % (
        bid, len(groups[bid]),
        sum(len(v) for v in groups[bid].values()) * 3 / 1024 / 1024))

# ---------- 3. 提取原模板 ----------
print('[3] 提取原构建器 HTML 模板')
src = open(ORIGINAL_BUILDER, encoding='utf-8').read()
m = re.search(r"HTML = r'''(.*?)'''", src, re.S)
if not m:
    raise RuntimeError('无法从原构建器提取 HTML 模板')
tpl = m.group(1)
# 内联空 favicon，避免浏览器 404（离线版/在线版共用）
tpl = tpl.replace('<meta charset="utf-8">',
                  '<meta charset="utf-8">\n<link rel="icon" href="data:,">', 1)
print('    模板 %d 字符' % len(tpl))

# ---------- 4. 瘦版模板 patch ----------
print('[4] 注入按需加载逻辑')
# 第79步：统计事件入口（Cloudflare Worker）。部署后把 URL 填进 .stats_endpoint（一行纯文本），
# 否则置空（前端 fireStat 静默跳过，不影响功能）。用空串占位替换，绝不把 token/URL 硬进模板。
_endpoint_file = os.path.join(ROOT, '.stats_endpoint')
_stats_endpoint = ''
if os.path.exists(_endpoint_file):
    with open(_endpoint_file, 'r', encoding='utf-8') as _f:
        _stats_endpoint = _f.read().strip()
    print('    统计入口: %s' % (_stats_endpoint or '(空)'))

LOADER = r"""
// ===== 正文按需加载（瘦版）=====
const CORPUS_CACHE = {};
let ALL_LOADED = false;
async function fetchCorpus(bookId){
  if(Object.prototype.hasOwnProperty.call(CORPUS_CACHE, bookId)) return CORPUS_CACHE[bookId];
  let data = {};
  try{
    const resp = await fetch('data/corpus/' + bookId + '.json');
    if(!resp.ok) throw new Error('HTTP ' + resp.status);
    data = await resp.json();
  }catch(err){
    console.warn('[corpus] 加载失败', bookId, err);
  }
  CORPUS_CACHE[bookId] = data;
  return data;
}
async function ensurePortrait(id){
  const n = byId[id];
  if(!n) return '';
  if(typeof n.portrait === 'string') return n.portrait;
  if(!n.corpus) return '';
  const data = await fetchCorpus(n.corpus);
  n.portrait = data[id] || '';
  return n.portrait;
}
async function loadAllCorpus(){
  if(ALL_LOADED) return;
  const books = Array.from(new Set(NODES.filter(n=>n.corpus).map(n=>n.corpus)));
  await Promise.all(books.map(fetchCorpus));
  NODES.forEach(n=>{
    if(n.corpus && typeof n.portrait !== 'string'){
      n.portrait = (CORPUS_CACHE[n.corpus]||{})[n.id] || '';
    }
  });
  ALL_LOADED = true;
}
"""

online = rep_once(tpl,
    "const NODES = DATA.nodes, EDGES = DATA.edges;",
    "const NODES = DATA.nodes, EDGES = DATA.edges;\n" + LOADER,
    'loader 注入点')

# 第48步：原「renderReadView 注入 ensurePortrait」的处理已并入主构建器源码
# （_build_tcm_network.py 的 renderReadView 自带 await ensurePortrait + 渲染序号防竞态），
# 这里不再二次注入，否则会把 async 函数包坏。

online = rep_once(online,
    "if(!baiMode()&&n.portrait){\n      const txt=String(n.portrait).replace(/\\s+/g,'');",
    "if(!baiMode()&&(n.portrait||n.portrait_len)){\n"
    "      const txt=String(n.portrait||('正文已外置（'+n.portrait_len+'字），点下方「查看全文」加载')).replace(/\\s+/g,'');",
    '详情摘要')

online = rep_once(online,
    "function doSearch(){\n  const rawQ=$('q').value.trim();if(!rawQ){$('qhint').textContent='';return}",
    "async function doSearch(){\n  const rawQ=$('q').value.trim();if(!rawQ){$('qhint').textContent='';return}\n"
    "  if(!ALL_LOADED){$('qhint').textContent='正在加载全文索引…';await loadAllCorpus();}",
    'doSearch')

# 详情字段外置：主 <script> 前插入 details.js，byId 填充后立即合并
online = rep_once(online,
    "<script>\nconst DATA = __DATA__;",
    "<script src=\"data/details.js\"></script>\n<script src=\"data/edge_details.js\"></script>\n<script>\nconst DATA = __DATA__;",
    'details.js 加载（含边说明）')

online = rep_once(online,
    "NODES.forEach(n=>{byId[n.id]=n;(byType[n.type]||(byType[n.type]=[])).push(n)});",
    "NODES.forEach(n=>{byId[n.id]=n;(byType[n.type]||(byType[n.type]=[])).push(n)});\n"
    "// 合并外置详情字段（details.js 已在主脚本前同步加载）\n"
    "if(window.__DETAILS__){for(const _id in window.__DETAILS__){const _n=byId[_id];if(_n)Object.assign(_n,window.__DETAILS__[_id]);}}",
    'details 合并')

online = rep_once(online,
    "EDGES.forEach(e=>{\n  (adj[e.from]||(adj[e.from]=[])).push({peer:e.to,edge:e,dir:'out'});",
    "// 合并外置的边说明字段（edge_details.js 已同步加载）\n"
    "EDGES.forEach(e=>{if(window.__EDGE_DETAILS__&&window.__EDGE_DETAILS__[e.id])Object.assign(e,window.__EDGE_DETAILS__[e.id]);});\n"
    "EDGES.forEach(e=>{\n  (adj[e.from]||(adj[e.from]=[])).push({peer:e.to,edge:e,dir:'out'});",
    '边说明合并')

# ---------- 5. 生成瘦版 ----------
print('[5] 生成瘦版 index.html')
# 边上的说明字段（evidence/note/confidence/label）关系图渲染不用，只在详情面板读。
# 外置到 edge_details.js，前端在 byId/adj 建好后合回每条边。
# 第43步加 label：全局搜过 JS 代码（去数据段）零处读取 e.label / e['label']，
# 安全外置，每条边省约 8 字节，给瘦版腾 1.5M 红线余量。
EDGE_STRIP = ('evidence', 'note', 'confidence', 'label')
slim_edges = []
edge_details = {}
for i, ed in enumerate(edges['edges']):
    e2 = dict(ed)
    d = {k: e2.pop(k) for k in EDGE_STRIP if k in e2}
    if d:
        edge_details[ed['id']] = d
    slim_edges.append(e2)
wtext('window.__EDGE_DETAILS__ = ' + json.dumps(edge_details, ensure_ascii=False, separators=(',', ':')) + ';',
      SITE + '/data/edge_details.js')
print('    边说明字段外置: %d 条 / %.2f MiB' % (
    len(edge_details), os.path.getsize(SITE + '/data/edge_details.js') / 1024 / 1024))
payload_slim = {'nodes': skeleton, 'edges': slim_edges, 'meta': nodes['meta']}
html_slim = online.replace('__DATA__', json.dumps(payload_slim, ensure_ascii=False))
html_slim = html_slim.replace('__DISPLAY__', json.dumps(display, ensure_ascii=False, separators=(',', ':')))
# 第79步：填入统计入口 URL（空串则前端 fireStat 静默跳过，不影响功能）
html_slim = html_slim.replace('__STATS_ENDPOINT__', _stats_endpoint)
assert '__STATS_ENDPOINT__' not in html_slim, 'STATS_ENDPOINT 占位未被替换'
wtext(html_slim, SITE + '/index.html')
slim_size = os.path.getsize(SITE + '/index.html')
print('    瘦版 %.2f MiB' % (slim_size / 1024 / 1024))

# ---------- 6. 生成离线版 ----------
print('[6] 生成离线版（全内嵌）')
payload_full = {'nodes': nodes['nodes'], 'edges': edges['edges'], 'meta': nodes['meta']}
html_full = tpl.replace('__DATA__', json.dumps(payload_full, ensure_ascii=False))
html_full = html_full.replace('__DISPLAY__', json.dumps(display, ensure_ascii=False, separators=(',', ':')))
# 第79步：离线版走 file://，fetch 会被 CORS 拦，入口置空即可（fireStat 静默跳过）
html_full = html_full.replace('__STATS_ENDPOINT__', '')
assert '__STATS_ENDPOINT__' not in html_full, 'STATS_ENDPOINT 占位未被替换（offline）'
# 第46步：离线版走 file:// 打开，fetch('data/char_pinyin.js') 会被 CORS 拦掉，
# 所以注音表直接内嵌，ensureCharPinyin 看到 CHPY 已存在就不再请求。
if os.path.exists(char_py_path):
    chpy_inline = json.dumps(jload(char_py_path), ensure_ascii=False, separators=(',', ':'))
    html_full = html_full.replace(
        "let CHPY=null;",
        "let CHPY=" + chpy_inline + ";", 1)
# 第48步：整句繁体表也要内嵌（离线版 file:// 下 fetch 会被 CORS 拦）
if fan_sent:
    fs_inline = json.dumps(fan_sent, ensure_ascii=False, separators=(',', ':'))
    html_full = html_full.replace(
        "<script>\nconst DATA = __DATA__;",
        "<script>window.__FAN_SENT__ = " + fs_inline + ";</script>\n<script>\nconst DATA = __DATA__;", 1)
wtext(html_full, SITE + '/offline/中医开放知识库-完整版.html')
full_size = os.path.getsize(SITE + '/offline/中医开放知识库-完整版.html')
print('    离线版 %.2f MiB' % (full_size / 1024 / 1024))

print('')
print('=== 构建完成 ===')
print('瘦版: %s' % (SITE + '/index.html'))
print('离线版: %s' % (SITE + '/offline/中医开放知识库-完整版.html'))
print('首屏降幅: %.1f%%' % ((1 - slim_size / full_size) * 100))
