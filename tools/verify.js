// 瘦版 + 离线版功能验证
// 用法: node tcm-kb-site/tools/verify.js
const { chromium } = require('playwright');

const BASE = 'http://127.0.0.1:8899';
const OUT = 'C:/Users/admin/WorkBuddy/2026-05-16-task-13/tcm-kb-site';
const path = require('path');

function log(tag, obj) {
  console.log(tag, JSON.stringify(obj));
}

async function newPage(browser, isOffline) {
  const page = await browser.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push('PAGEERROR: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('CONSOLE: ' + m.text()); });
  return { page, errs };
}

(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
  });
  let allPass = true;

  // ========== 瘦版（HTTP）==========
  {
    const { page, errs } = await newPage(browser);
    const reqs = [];
    page.on('request', r => reqs.push(r.url()));
    await page.goto(BASE + '/index.html', { waitUntil: 'networkidle' });

    const probe = await page.evaluate(() => ({
      nodes: typeof NODES !== 'undefined' ? NODES.length : -1,
      edges: typeof EDGES !== 'undefined' ? EDGES.length : -1,
      loader: typeof ensurePortrait === 'function',
      asyncRead: typeof renderReadView === 'function' && renderReadView.constructor.name === 'AsyncFunction',
      asyncSearch: typeof doSearch === 'function' && doSearch.constructor.name === 'AsyncFunction',
      firstEntryHasPortrait: (() => {
        const n = NODES.find(x => x.type === 'entry');
        return n ? typeof n.portrait : 'no-entry';
      })(),
      firstEntryCorpus: (() => {
        const n = NODES.find(x => x.type === 'entry' && x.corpus);
        return n ? n.corpus : 'none';
      })()
    }));
    log('[slim:probe]', probe);
    const corpusOnLoad = reqs.filter(u => u.includes('/corpus/'));
    log('[slim:首屏corpus请求数]', { count: corpusOnLoad.length, sample: corpusOnLoad.slice(0, 3) });

    // 阅读测试：点开脉经第一个 entry
    const read = await page.evaluate(async () => {
      const n = NODES.find(x => x.type === 'entry' && x.corpus === 'BK-T34');
      if (!n) return { ok: false, reason: 'no BK-T34 entry' };
      await renderReadView(n.id);
      const rd = document.getElementById('pRead');
      return {
        ok: true,
        id: n.id,
        portraitType: typeof n.portrait,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1,
        sample: (n.portrait || '').slice(0, 50).replace(/\s+/g, ' ')
      };
    });
    log('[slim:阅读]', read);

    // 搜索测试：从 corpus 里取一段正文片段，确保命中"正文"而非名称
    // 肘后备急方回归：第37步挂接的 EN-ZH 系列应能按需加载正文
    const zhouhou = await page.evaluate(async () => {
      const n = NODES.find(x => x.id === 'EN-ZH001');
      if (!n) return { ok: false, reason: 'no EN-ZH001' };
      const bk = byId['BK-T30'];
      const edgeCount = (window.__DETAILS__ ? 1 : 0); // placeholder, real check below
      await renderReadView('EN-ZH001');
      const rd = document.getElementById('pRead');
      return {
        ok: true, id: n.id, name: n.name, corpus: n.corpus,
        entryCountOnBook: bk ? bk.entry_count : null,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1,
        sample: (n.portrait || '').slice(0, 50).replace(/\s+/g, ' ')
      };
    });
    log('[slim:肘后备急方]', zhouhou);

    // 金匮要略回归：第38步挂接的 EN-JK 系列应能按需加载正文
    const jinkui = await page.evaluate(async () => {
      const n = NODES.find(x => x.id === 'EN-JK001');
      if (!n) return { ok: false, reason: 'no EN-JK001' };
      const bk = byId['BK-T05'];
      await renderReadView('EN-JK001');
      const rd = document.getElementById('pRead');
      return {
        ok: true, id: n.id, name: n.name, corpus: n.corpus,
        entryCountOnBook: bk ? bk.entry_count : null,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1
      };
    });
    log('[slim:金匮要略]', jinkui);

    // 证类本草回归：第40步挂接的 EN-CLB 系列应能按需加载正文（30卷）
    const zhenglei = await page.evaluate(async () => {
      const n = NODES.find(x => x.id === 'EN-CLB001');
      if (!n) return { ok: false, reason: 'no EN-CLB001' };
      const bk = byId['BK-T16'];
      await renderReadView('EN-CLB001');
      const rd = document.getElementById('pRead');
      return {
        ok: true, id: n.id, name: n.name, corpus: n.corpus,
        entryCountOnBook: bk ? bk.entry_count : null,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1
      };
    });
    log('[slim:证类本草]', zhenglei);

    // 和剂局方回归：第41步挂接的 EN-JH 系列（11卷）+ FM-JH 新方（681首）
    const hejiju = await page.evaluate(async () => {
      const n = NODES.find(x => x.id === 'EN-JH001');
      if (!n) return { ok: false, reason: 'no EN-JH001' };
      const bk = byId['BK-T29'];
      await renderReadView('EN-JH001');
      const rd = document.getElementById('pRead');
      const f = byId['FM-JH001'];
      return {
        ok: true, id: n.id, name: n.name, corpus: n.corpus,
        entryCountOnBook: bk ? bk.entry_count : null,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1,
        formulaTotal: NODES.filter(x => x.type === 'formula').length,
        fm1: f ? { name: f.name, compositionLen: (f.composition || '').length,
                   hasSource: !!f.source } : null
      };
    });
    log('[slim:和剂局方]', hejiju);

    // 温热论回归：第42步挂接的 EN-WRL 系列（总论+12章）
    const wenrelun = await page.evaluate(async () => {
      const n = NODES.find(x => x.id === 'EN-WRL001');
      if (!n) return { ok: false, reason: 'no EN-WRL001' };
      const bk = byId['BK-T21'];
      await renderReadView('EN-WRL001');
      const rd = document.getElementById('pRead');
      return {
        ok: true, id: n.id, name: n.name, corpus: n.corpus,
        entryCountOnBook: bk ? bk.entry_count : null,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1
      };
    });
    log('[slim:温热论]', wenrelun);

    // 伤寒总病论回归：第43步挂接的 EN-SHZB 系列（80篇）+ FM-SHZB 新方（157首）
    const shzb = await page.evaluate(async () => {
      const n = NODES.find(x => x.id === 'EN-SHZB001');
      if (!n) return { ok: false, reason: 'no EN-SHZB001' };
      const bk = byId['BK-T11'];
      await renderReadView('EN-SHZB001');
      const rd = document.getElementById('pRead');
      const f = byId['FM-SHZB001'];
      return {
        ok: true, id: n.id, name: n.name, corpus: n.corpus,
        entryCountOnBook: bk ? bk.entry_count : null,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1,
        formulaTotal: NODES.filter(x => x.type === 'formula').length,
        fm1: f ? { name: f.name, compositionLen: (f.composition || '').length } : null,
        labelMerged: !!EDGES.find(e => e.label)
      };
    });
    log('[slim:伤寒总病论]', shzb);

    // 伤寒论全本回归：第44步挂接的 EN-SHL 系列（22篇+序跋，24 entry）+ FM-SHL 新方
    const shl = await page.evaluate(async () => {
      const n = NODES.find(x => x.id === 'EN-SHL001');
      if (!n) return { ok: false, reason: 'no EN-SHL001' };
      const bk = byId['BK-T09'];
      await renderReadView('EN-SHL001');
      const rd = document.getElementById('pRead');
      const f = NODES.find(x => x.id && x.id.startsWith('FM-SHL'));
      return {
        ok: true, id: n.id, name: n.name, corpus: n.corpus,
        entryCountOnBook: bk ? bk.entry_count : null,
        portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1,
        formulaTotal: NODES.filter(x => x.type === 'formula').length,
        fm1: f ? { id: f.id, name: f.name, compositionLen: (f.composition || '').length } : null
      };
    });
    log('[slim:伤寒论]', shl);

    // 边说明字段回归：外置的 evidence/note/confidence/label 应已合并回每条边
    const edgeDetail = await page.evaluate(() => {
      const withEv = EDGES.find(e => e.evidence);
      const withNote = EDGES.find(e => e.note);
      const withConf = EDGES.find(e => e.confidence);
      const adjHot = (adj[withEv.from] || []).find(a => a.edge.id === withEv.id);
      return {
        edgeDetailsLoaded: !!window.__EDGE_DETAILS__,
        edgeDetailCount: window.__EDGE_DETAILS__ ? Object.keys(window.__EDGE_DETAILS__).length : 0,
        hasEvidenceEdge: !!withEv, hasNoteEdge: !!withNote, hasConfEdge: !!withConf,
        adjSharesSameEdge: adjHot ? !!adjHot.edge.evidence : false,
        edgeCount: EDGES.length
      };
    });
    log('[slim:边说明字段]', edgeDetail);

    // 金匮方剂回归：第39步新增的 FM-JK 方应可见且组成/主治可合并读取
    const formula = await page.evaluate(() => {
      const f = byId['FM-JK001'];
      if (!f) return { ok: false, reason: 'no FM-JK001' };
      return {
        ok: true, id: f.id, name: f.name,
        hasComposition: !!f.composition, hasUsage: !!f.usage, hasIndication: !!f.indication,
        compositionLen: (f.composition || '').length,
        sample: (f.composition || '').slice(0, 40)
      };
    });
    log('[slim:金匮方剂]', formula);

    // 详情字段回归：外置的 evidence/boundary 应已合并回 byId
    const detail = await page.evaluate(() => {
      const withEv = NODES.find(n => n.evidence && n.evidence.length);
      const withBd = NODES.find(n => n.boundary);
      return {
        detailsLoaded: !!window.__DETAILS__,
        detailNodeCount: window.__DETAILS__ ? Object.keys(window.__DETAILS__).length : 0,
        hasEvidenceNode: !!withEv,
        evidenceCount: withEv ? withEv.evidence.length : 0,
        hasBoundaryNode: !!withBd,
        sampleId: withEv ? withEv.id : null
      };
    });
    log('[slim:详情字段]', detail);

    const search = await page.evaluate(async () => {
      await fetchCorpus('BK-T34');
      const data = CORPUS_CACHE['BK-T34'] || {};
      let probe = '';
      for (const k of Object.keys(data)) {
        const p = data[k] || '';
        if (p.length > 200) {
          probe = p.slice(60, 72).replace(/\s+/g, '');
          if (probe.length >= 10) break;
        }
      }
      const inName = NODES.some(n => (n.name || '').includes(probe));
      document.getElementById('q').value = probe;
      await doSearch();
      return {
        probe,
        probeLen: probe.length,
        inAnyNodeName: inName,
        qhint: document.getElementById('qhint').textContent,
        stageHasResult: (document.getElementById('stage').innerText || '').includes('正文'),
        stageHead: (document.getElementById('stage').innerText || '').slice(0, 120).replace(/\s+/g, ' ')
      };
    });
    log('[slim:搜索]', search);

    // UI 改造回归：重复导航已删 + 7 类彩色胶囊逐个可点 + 总纲卡片带分类色
    const ui = await page.evaluate(() => {
      const capEls = Array.from(document.querySelectorAll('#stats .stat-cap'));
      const capInfo = capEls.map(el => ({
        type: ((el.getAttribute('onclick') || '').match(/goType\('([^']+)'\)/) || [])[1] || '',
        color: ((el.getAttribute('style') || '').match(/--sc:\s*(#[0-9a-fA-F]{6})/) || [])[1] || '',
        text: (el.innerText || '').replace(/\s+/g, ' ').trim()
      }));
      // 逐个点击，验证每个都能切到对应类型视图（每次重新查询活节点）
      const clicked = [];
      for (let i = 0; i < capEls.length; i++) {
        const el = document.querySelectorAll('#stats .stat-cap')[i];
        const t = ((el.getAttribute('onclick') || '').match(/goType\('([^']+)'\)/) || [])[1] || '';
        try {
          el.click();
          clicked.push({
            type: t,
            crumb: (document.getElementById('crumb')?.innerText || '').replace(/\s+/g, ' ').trim(),
            stageLen: (document.getElementById('stage')?.innerText || '').length
          });
        } catch (err) {
          clicked.push({ type: t, error: String(err) });
        }
      }
      goOverview(true);
      const ovCards = Array.from(document.querySelectorAll('.ov-card')).map(el => ({
        color: ((el.getAttribute('style') || '').match(/--oc:\s*(#[0-9a-fA-F]{6})/) || [])[1] || '',
        onclick: el.getAttribute('onclick') || ''
      }));
      // 第45步：内页色彩延续——进类型页后 stage 必须带 --sc 分类色，卡片墙左边框同色，
      // 标题有分类色竖条，选中左栏 tab 有色条；再进详情页看 panel 的 --sc 和标题下划线
      const innerColor = [];
      for (const t of ['book', 'formula', 'herb', 'entry']) {
        goType(t);
        const st = document.getElementById('stage');
        const card = st.querySelector('.wall-card');
        const headT = st.querySelector('.stage-hd .t');
        const cs = getComputedStyle(headT, '::before');
        innerColor.push({
          type: t,
          scVar: (st.style.getPropertyValue('--sc') || '').trim(),
          cardVar: card ? (card.style.getPropertyValue('--wc') || '').trim() : '',
          cardBorderLeft: card ? getComputedStyle(card).borderLeftColor : '',
          headBar: cs.backgroundColor + '|' + cs.width,
          stageTop: getComputedStyle(st).borderTopColor
        });
      }
      // 详情页：panel 的 --sc + 标题伪元素下划线
      goType('entry');
      const firstEntryCard = document.querySelector('.wall-card');
      if (firstEntryCard) firstEntryCard.click();
      const detailColor = { panelSc: '', titleBar: '', activeTabBorder: '' };
      goOverview(true);
      return {
        typeCapsGone: !document.getElementById('typeCaps'),
        pathbarGone: !document.querySelector('.pathbar'),
        stepsGone: !document.getElementById('steps'),
        capCount: capEls.length,
        capInfo, clicked,
        ovCardCount: ovCards.length, ovCards,
        innerColor, detailColor
      };
    });
    log('[slim:UI改造]', ui);
    // 详情页色彩（单独一步，避免在非 async 回调里 await）
    // 第46步：renderReadView/switchPTab 已改 async（等注音表），点击后要等一拍再取值
    const detailColor = await page.evaluate(async () => {
      goType('entry');
      const card = document.querySelector('.wall-card');
      if (card) card.click();
      await new Promise(r => setTimeout(r, 60));
      const panelEl = document.querySelector('.panel');
      const dcTitle = document.querySelector('.dc-title');
      const dcBar = dcTitle ? getComputedStyle(dcTitle, '::after') : null;
      const onTab = document.querySelector('.p-tab.on');
      const r = {
        panelSc: panelEl ? (panelEl.style.getPropertyValue('--sc') || '').trim() : '',
        titleBar: dcBar ? dcBar.backgroundColor + '|' + dcBar.width : '',
        activeTabBorder: onTab ? getComputedStyle(onTab).borderBottomColor : ''
      };
      goOverview(true);
      return r;
    });
    ui.detailColor = detailColor;
    log('[slim:内页色彩]', { innerColor: ui.innerColor, detailColor });

    // 第47/48步：阅读面板三开关（拼音 / 高亮 / 繁体）回归
    // 必须在有方药的条目上验，否则药名高亮天然是 0，验了也没意义。
    const reading = await page.evaluate(async () => {
      // 找一个正文含「桂枝」「甘草」的条目
      const cand = NODES.find(n => n.type === 'entry'
        && typeof n.portrait === 'string'
        && n.portrait.length > 800
        && n.portrait.includes('桂枝'));
      if (!cand) return { ok: false, reason: 'no-candidate' };
      await showDetail(cand.id);
      await switchPTab('read');
      await new Promise(r => setTimeout(r, 400));

      const rv = document.querySelector('.read-view');
      const r = { ok: !!rv, id: cand.id, name: cand.name };
      r.htmlLen = rv ? rv.innerHTML.length : 0;
      r.lines = rv ? rv.querySelectorAll('.rv-ln').length : 0;

      // ① 拼音默认应开启且有内容
      r.dpy = document.getElementById('d-py').checked;
      const pys = Array.from(document.querySelectorAll('.read-view .zi .py'));
      r.pyTotal = pys.length;
      r.pyFilled = pys.filter(e => e.textContent.trim()).length;

      // ② 高亮：药名/方剂应能标出
      r.hlHerb = rv ? rv.querySelectorAll('.mk-herb').length : 0;
      r.hlFormula = rv ? rv.querySelectorAll('.mk-formula').length : 0;
      r.hlChecked = document.getElementById('d-hl').checked;

      // ③ 繁体：开关后只有「变成繁体的字」加粗，其余仍细宋体，字体栈不变
      const dFan = document.getElementById('d-fan');
      dFan.checked = true;
      dFan.dispatchEvent(new Event('change'));
      await new Promise(r2 => setTimeout(r2, 600));
      const rvF = document.querySelector('.read-view');
      r.fanClass = rvF ? rvF.className : '';
      const ziFz = rvF ? rvF.querySelector('.zi.fz') : null;
      const ziNorm = rvF ? rvF.querySelector('.zi:not(.fz)') : null;
      r.fzCount = rvF ? rvF.querySelectorAll('.zi.fz').length : 0;
      r.ziCount = rvF ? rvF.querySelectorAll('.zi').length : 0;
      if (ziFz) {
        const cs = getComputedStyle(ziFz);
        r.fzWeight = cs.fontWeight;
        r.fzFont = cs.fontFamily;
      }
      if (ziNorm) {
        const cs2 = getComputedStyle(ziNorm);
        r.normWeight = cs2.fontWeight;
        r.normFont = cs2.fontFamily;
      }
      // 繁体正文里应出现这些常见繁体字之一
      const txt = rvF ? rvF.textContent : '';
      r.fanHit = ['藥', '湯', '氣', '證', '虛', '婦', '萬', '條', '當', '與', '為', '這']
        .filter(ch => txt.includes(ch)).length;
      // 简体模式下不应有 .fz
      dFan.checked = false;
      dFan.dispatchEvent(new Event('change'));
      await new Promise(r3 => setTimeout(r3, 400));
      const rvOff = document.querySelector('.read-view');
      r.fanClassOff = rvOff ? rvOff.className : '';
      r.fzCountOff = rvOff ? rvOff.querySelectorAll('.zi.fz').length : -1;
      goOverview(true);
      return r;
    });
    log('[slim:阅读三开关]', reading);

    // 第50/51步：方剂标记 \x 清理 + 阅读工具条（上一篇/目录/下一篇/顶部）
    const readTools = await page.evaluate(async () => {
      // EN-SHZB002 伤寒总病论·太阳证：原文里有 \x芍药甘草汤\x 这类标记
      const n = byId['EN-SHZB002'];
      if (!n) return { ok: false, reason: 'no-node' };
      await showDetail('EN-SHZB002');
      await switchPTab('read');
      await new Promise(r => setTimeout(r, 500));
      const rv = document.querySelector('.read-view');
      const txt = rv ? rv.textContent : '';
      const btn = Array.from(document.querySelectorAll('.rv-tools .rv-btn'))
        .map(b => b.textContent.trim());
      const r = {
        ok: !!rv,
        fxInText: (txt.match(/\\x/g) || []).length,
        hasTools: !!document.querySelector('.rv-tools'),
        btn, pos: (document.querySelector('.rv-pos') || {}).textContent || '',
        subCount: rv ? rv.querySelectorAll('h3.rv-sub').length : 0
      };
      // 点「下一篇」应能换到同书另一条
      const before = curNode;
      const nextBtn = Array.from(document.querySelectorAll('.rv-tools .rv-btn'))
        .find(b => b.textContent.includes('下一篇'));
      if (nextBtn && !nextBtn.classList.contains('disabled')) {
        nextBtn.click();
        await new Promise(r2 => setTimeout(r2, 700));
        r.movedTo = curNode;
        r.movedChanged = curNode !== before;
        r.stillRead = curPTab;
      }
      goOverview(true);
      return r;
    });
    log('[slim:阅读工具条]', readTools);

    // 第66步：可下钻关系图验收——中心+书名+前后篇+语义节点，点任意节点变新中心
    const conceptEgo = await page.evaluate(() => {
      if (!byId['EN-LS017']) return { ok: false, reason: 'no EN-LS017' };
      renderEgo('EN-LS017');
      const svg = document.querySelector('#stage svg.eggraph');
      const st = document.getElementById('stage').innerText || '';
      const nodes = Array.from(document.querySelectorAll('#stage svg.eggraph g.n')).map(x => x.textContent.trim());
      const lines = document.querySelectorAll('#stage svg.eggraph line').length;
      // 归属书按真实边判断（脉度第十七属 BK-T48 灵枢经）
      const bkEdge = EDGES.find(e => e.type === 'entry_book' && e.from === 'EN-LS017');
      const bookNode = !!(bkEdge && byId[bkEdge.to] && st.indexOf(byId[bkEdge.to].name) >= 0);
      const hasLung = nodes.some(x => x.indexOf('肺') >= 0);
      const hasNose = nodes.some(x => x.indexOf('鼻') >= 0);
      const hasDuMai = nodes.some(x => x.indexOf('督脉') >= 0);
      const hasGuanGe = nodes.some(x => x.indexOf('关格') >= 0);
      // 概念分组翻页：肺/鼻/关格在第2页，翻页按钮应能翻出它们
      const pager = Array.from(document.querySelectorAll('#stage text'))
        .find(x => x.textContent.indexOf('下一批') >= 0);
      let pagedLung = hasLung, pagedNose = hasNose, pagedGuanGe = hasGuanGe;
      if (pager) {
        for (let k = 0; k < 5 && !(pagedLung && pagedNose && pagedGuanGe); k++) {
          pager.dispatchEvent(new MouseEvent('click', { bubbles: true }));
          const ns = Array.from(document.querySelectorAll('#stage svg.eggraph g.n')).map(x => x.textContent.trim());
          if (ns.some(x => x.indexOf('肺') >= 0)) pagedLung = true;
          if (ns.some(x => x.indexOf('鼻') >= 0)) pagedNose = true;
          if (ns.some(x => x.indexOf('关格') >= 0)) pagedGuanGe = true;
          const p2 = Array.from(document.querySelectorAll('#stage text')).find(x => x.textContent.indexOf('下一批') >= 0);
          if (!p2) break;
          p2.dispatchEvent(new MouseEvent('click', { bubbles: true }));
        }
      }
      const before = curNode;
      // 点一个概念节点 → 应变新中心
      const cp = NODES.find(x => x.type === 'concept' && x.name === '目');
      let drilled = false, afterTitle = '';
      if (cp) {
        const g = Array.from(document.querySelectorAll('#stage svg.eggraph g.n'))
          .find(x => x.textContent.indexOf('目') >= 0 && x.getAttribute('onclick'));
        if (g) {
          const onclick = g.getAttribute('onclick');
          const m = onclick.match(/goNode\('([^']+)'\)/);
          if (m) { goNode(m[1]); drilled = (curNode === m[1]); afterTitle = document.getElementById('title') ? document.getElementById('title').textContent : ''; }
        }
      }
      renderEgo('EN-LS017');
      // 第70步：前后篇从"上一篇/下一篇"文字改成上方对称横带的真实篇名节点
      const hasPrevNext = nodes.some(x => x.indexOf('营气第十六') >= 0) && nodes.some(x => x.indexOf('营卫生会第十八') >= 0);
      // 第72步：大框（虚线描边 rect）、关系胶囊（rx=10）、导航不被 viewBox 裁切
      const frames = document.querySelectorAll('#stage svg.eggraph rect[stroke-dasharray]').length;
      const relCaps = Array.from(document.querySelectorAll('#stage svg.eggraph rect[rx="10"]'))
        .map(r => (r.parentNode.textContent || '').trim()).filter(Boolean);
      let clipped = true;
      if (svg) {
        const vb = svg.viewBox.baseVal;
        const g = svg.querySelector('#viewport');
        if (g) { const bb = g.getBBox(); clipped = (bb.y + bb.height) > (vb.y + vb.height) + 0.5; }
      }
      return {
        ok: true, title: st.slice(0, 40), hasSvg: !!svg, graphNodes: nodes.length, lines,
        bookNode, hasLung, hasNose, hasDuMai, hasGuanGe,
        pagedLung, pagedNose, pagedGuanGe, hasPager: !!pager,
        hasPrevNext, hasBack: st.indexOf('上一步') >= 0 && st.indexOf('回到起点') >= 0,
        frames, relCaps, clipped,
        drilled, before, afterTitle
      };
    });
    log('[slim:可下钻关系图]', conceptEgo);

    const pass = probe.nodes > 1500 && probe.loader && probe.asyncRead && probe.asyncSearch
      && read.ok && read.portraitLen > 100 && read.panelTextLen > 100
      && detail.detailsLoaded && detail.detailNodeCount > 1000 && detail.hasEvidenceNode
      && zhouhou.ok && zhouhou.corpus === 'BK-T30' && zhouhou.entryCountOnBook === 74
      && zhouhou.portraitLen > 100 && zhouhou.panelTextLen > 100
      && jinkui.ok && jinkui.corpus === 'BK-T05' && jinkui.entryCountOnBook === 25
      && jinkui.portraitLen > 100 && jinkui.panelTextLen > 100
      && zhenglei.ok && zhenglei.corpus === 'BK-T16' && zhenglei.entryCountOnBook === 30
      && zhenglei.portraitLen > 100 && zhenglei.panelTextLen > 100
      && hejiju.ok && hejiju.corpus === 'BK-T29' && hejiju.entryCountOnBook === 11
      && hejiju.portraitLen > 100 && hejiju.panelTextLen > 100
      && hejiju.formulaTotal >= 800 && hejiju.fm1 && hejiju.fm1.compositionLen > 10
      && hejiju.fm1.hasSource
      && wenrelun.ok && wenrelun.corpus === 'BK-T21' && wenrelun.entryCountOnBook === 13
      && wenrelun.portraitLen > 100 && wenrelun.panelTextLen > 100
      && shzb.ok && shzb.corpus === 'BK-T11' && shzb.entryCountOnBook === 80
      && shzb.portraitLen > 100 && shzb.panelTextLen > 100
      && shzb.formulaTotal >= 1000 && shzb.fm1 && shzb.fm1.compositionLen > 10
      && shzb.labelMerged
      && shl.ok && shl.corpus === 'BK-T09' && shl.entryCountOnBook === 24
      && shl.portraitLen > 100 && shl.panelTextLen > 100
      && shl.formulaTotal >= 1068 && shl.fm1 && shl.fm1.compositionLen > 10
      && edgeDetail.edgeDetailsLoaded && edgeDetail.edgeDetailCount > 1000
      && edgeDetail.hasEvidenceEdge && edgeDetail.hasNoteEdge && edgeDetail.hasConfEdge
      && edgeDetail.adjSharesSameEdge
      && formula.ok && formula.hasComposition && formula.hasUsage && formula.compositionLen > 10
      && !search.inAnyNodeName && /\d+ 条命中/.test(search.qhint) && !search.qhint.startsWith('0 ')
      // 第66步：可下钻关系图——书名在上、前后篇左右、语义节点在下方、点节点变新中心
      // 第71步：主干竖线/横线刻意删除，lines 允许 >=1；第70步：前后篇改为真实篇名节点
      && conceptEgo.ok && conceptEgo.hasSvg && conceptEgo.graphNodes >= 10 && conceptEgo.lines >= 1
      && conceptEgo.bookNode && conceptEgo.hasPrevNext && conceptEgo.hasBack
      && conceptEgo.hasDuMai && conceptEgo.hasPager
      && conceptEgo.pagedLung && conceptEgo.pagedNose && conceptEgo.pagedGuanGe
      && conceptEgo.drilled
      // 第72步：大框显式化关系——每组一个虚线大框、箭头带关系胶囊、导航不被裁
      && conceptEgo.frames >= 2 && conceptEgo.relCaps.length >= 2
      && conceptEgo.relCaps.some(x => x.indexOf('内容细分') >= 0 || x.indexOf('相互关联') >= 0)
      && conceptEgo.clipped === false
      // UI 改造：重复导航删除 + 8 类彩色胶囊（含色值、可点、视图切换）+ 总纲彩色卡片
      && ui.typeCapsGone && ui.pathbarGone && ui.stepsGone
      && ui.capCount === 8 && new Set(ui.capInfo.map(c => c.type)).size === 8
      && ui.capInfo.every(c => c.type && /^#[0-9a-f]{6}$/i.test(c.color))
      && ui.clicked.every(c => !c.error && c.stageLen > 0 && c.crumb)
      && ui.ovCardCount === 8 && ui.ovCards.every(c => /^#[0-9a-f]{6}$/i.test(c.color))
      // 第45步：内页色彩延续 + 条目换色（条目不能再是紫系，须与药材紫拉开）
      && ui.innerColor.length === 4
      && ui.innerColor.every(c => /^#[0-9a-f]{6}$/i.test(c.scVar)
        && c.cardVar === c.scVar
        && c.cardBorderLeft && c.cardBorderLeft !== 'rgba(0, 0, 0, 0)'
        && /rgb/.test(c.headBar) && c.headBar.split('|')[1] !== '0px'
        && c.stageTop && c.stageTop !== 'rgba(0, 0, 0, 0)')
      && ui.innerColor.find(c => c.type === 'entry').scVar.toLowerCase() !== '#553c9a'
      && ui.detailColor.panelSc && /^#[0-9a-f]{6}$/i.test(ui.detailColor.panelSc)
      && ui.detailColor.titleBar && ui.detailColor.titleBar.split('|')[1] !== '0px'
      && ui.detailColor.activeTabBorder && ui.detailColor.activeTabBorder !== 'rgb(74, 66, 112)'
      // 第47/48步：阅读面板三开关
      // ① 阅读面板不是空的（第46步曾因字符串拼接漏 + 导致整块空白，这条防回归）
      && reading.ok && reading.htmlLen > 10000 && reading.lines > 50
      // ② 拼音默认开启且有实际注音
      && reading.dpy === true && reading.pyFilled > 100
      && reading.pyFilled > reading.pyTotal * 0.3
      // ③ 高亮生效：药名/方剂能标出来
      && reading.hlChecked === true && reading.hlHerb >= 1
      // ④ 繁体：只有变形字加粗（.fz 700），未变形字仍 400，两者字体栈一致（都是宋体）
      && /rv-fan/.test(reading.fanClass)
      && reading.fzCount > 50 && reading.fzCount < reading.ziCount * 0.6
      && Number(reading.fzWeight) === 700
      && Number(reading.normWeight) === 400
      && reading.fzFont === reading.normFont
      && !/Kaiti|KaiTi|楷体|BiauKai/.test(reading.fzFont || '')
      && reading.fanHit >= 3
      // 关掉繁体后 .fz 必须清零，且不留 rv-fan 类
      && reading.fzCountOff === 0
      && !/rv-fan/.test(reading.fanClassOff)
      // 第50步：正文里不能残留 \x 方剂标记；方名应转成二级小标题
      && readTools.ok && readTools.fxInText === 0 && readTools.subCount >= 3
      // 第51步：阅读工具条齐全，且「下一篇」真能翻页并留在阅读页签
      && readTools.hasTools
      && readTools.btn.some(t => t.includes('上一篇'))
      && readTools.btn.some(t => t.includes('目录'))
      && readTools.btn.some(t => t.includes('下一篇'))
      && /\d+\s*\/\s*\d+/.test(readTools.pos)
      && readTools.movedChanged === true && readTools.stillRead === 'read'
      && errs.length === 0;
    log('[slim:PASS]', { pass, errors: errs });
    if (!pass) allPass = false;
    await page.close();
  }

  // ========== 离线版（file://）==========
  {
    const { page, errs } = await newPage(browser);
    const offlinePath = 'file:///' + path.join(OUT, 'offline', '中医开放知识库-完整版.html').replace(/\\/g, '/');
    await page.goto(offlinePath, { waitUntil: 'load' });

    const probe = await page.evaluate(() => ({
      nodes: typeof NODES !== 'undefined' ? NODES.length : -1,
      edges: typeof EDGES !== 'undefined' ? EDGES.length : -1,
      firstEntryHasPortrait: (() => {
        const n = NODES.find(x => x.type === 'entry');
        return n ? typeof n.portrait : 'no-entry';
      })()
    }));
    log('[offline:probe]', probe);

    const read = await page.evaluate(async () => {
      const n = NODES.find(x => x.type === 'entry' && x.portrait && x.portrait.length > 100);
      if (!n) return { ok: false, reason: 'no entry with portrait' };
      await renderReadView(n.id);
      const rd = document.getElementById('pRead');
      return {
        ok: true, id: n.id, portraitLen: (n.portrait || '').length,
        panelTextLen: rd ? rd.innerText.length : -1
      };
    });
    log('[offline:阅读]', read);

    const search = await page.evaluate(async () => {
      const n = NODES.find(x => x.type === 'entry' && x.portrait && x.portrait.length > 300);
      const probe = (n.portrait || '').slice(60, 72).replace(/\s+/g, '');
      document.getElementById('q').value = probe;
      await doSearch();
      return {
        probe, qhint: document.getElementById('qhint').textContent,
        stageHead: (document.getElementById('stage').innerText || '').slice(0, 120).replace(/\s+/g, ' ')
      };
    });
    log('[offline:搜索]', search);

    const pass = probe.nodes > 1500 && probe.firstEntryHasPortrait === 'string'
      && read.ok && read.panelTextLen > 100 && /\d+ 条命中/.test(search.qhint) && !search.qhint.startsWith('0 ');
    log('[offline:PASS]', { pass, errors: errs });
    if (!pass) allPass = false;
    await page.close();
  }

  await browser.close();
  console.log('\n=== 总体: ' + (allPass ? '全部通过' : '存在失败') + ' ===');
  process.exit(allPass ? 0 : 1);
})().catch(e => { console.error('验证脚本异常:', e); process.exit(2); });
