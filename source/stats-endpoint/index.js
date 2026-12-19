// 第79步：统计事件入口（Cloudflare Worker）
// 角色：接收前端 fireStat 的 POST，把事件 append 进 GitHub 仓库 stats/pending/<day>.json。
// 部署：cloudflarify / wrangler，设两个 secret：
//   REPO = nianjiang888/tcm-open-kb
//   GH_TOKEN = 一个有 repo 写权限的 PAT（github_pat_... 或 ghp_...）
// 端点：POST /event  body: {type:'pv'|'download', bookId?}
// 返回：204 No Content（fire-and-forget，前端不关心结果）
// 幂等：每次 POST 读当前 pending 文件 → 追加 → 写回；并发写有极小概率丢一条，
//      对"计数"场景可接受（丢几条不影响趋势）。要绝对不丢可加 KV 缓冲，先不上。

const GH = 'https://api.github.com';

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS' || url.pathname === '/') {
      return new Response('tcm-stats-endpoint ok', {
        headers: { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type' },
      });
    }
    if (url.pathname !== '/event' || req.method !== 'POST') {
      return new Response('not found', { status: 404 });
    }
    try {
      let body;
      try { body = await req.json(); } catch (e) { body = {}; }
      const etype = (typeof body.type === 'string' && body.type === 'download') ? 'download' : 'pv';
      const bookId = (etype === 'download' && body.bookId) ? String(body.bookId).slice(0, 32) : undefined;
      const ev = { type: etype, ts: new Date().toISOString(), day: new Date().toISOString().slice(0, 10), payload: {} };
      if (bookId) ev.payload.bookId = bookId;

      const repo = env.REPO;
      const day = ev.day;
      const path = 'data/stats/pending/' + day + '.json';
      const headers = {
        'Authorization': 'Bearer ' + env.GH_TOKEN,
        'Accept': 'application/vnd.github+json',
        'Content-Type': 'application/json',
        'User-Agent': 'tcm-stats-endpoint',
      };
      // 读现有 pending 文件
      let existing = [];
      const got = await fetch(GH + '/repos/' + repo + '/contents/' + path, { headers, method: 'GET' });
      if (got.ok) {
        const j = await got.json();
        if (j.content) {
          const txt = atob(j.content);
          try { existing = JSON.parse(txt) || []; } catch (e) { existing = []; }
          if (!Array.isArray(existing)) existing = [existing];
        }
      }
      existing.push(ev);
      // 防膨胀：单文件保留最近 20000 条
      if (existing.length > 20000) existing = existing.slice(existing.length - 20000);
      const b64 = btoa(unescape(encodeURIComponent(JSON.stringify(existing, null, 1))));
      const put = await fetch(GH + '/repos/' + repo + '/contents/' + path, {
        method: 'PUT', headers,
        body: JSON.stringify({ content: b64, message: 'stats: append event ' + day + ' (' + existing.length + ')' }),
      });
      // 不阻断：写失败也返回 204（前端 fire-and-forget，丢了就丢了）
      return new Response(null, { status: 204, headers: { 'Access-Control-Allow-Origin': '*' } });
    } catch (e) {
      return new Response(null, { status: 204, headers: { 'Access-Control-Allow-Origin': '*' } });
    }
  },
};
