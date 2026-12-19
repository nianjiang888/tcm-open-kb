#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第79步：统计汇总。

把 stats/pending/ 下的事件 JSON（前端 fireStat 落下来的）按 天 / 类型 / bookId
汇总成 stats/agg/<day>.json 与 stats/agg/downloads.json，供前端「统计面板」直接读。

设计原则：
- 纯标准库，无第三方依赖（GitHub Actions ubuntu-latest 直接跑）。
- 事件文件是前端 fire-and-forget 写进来的，格式 {type, ts, day, payload:{bookId?}}。
- pending/ 里的文件处理完后保留（不删，留作审计），agg/ 是幂等重算的派生层。
- 隐私：只记录次数，不记录任何用户身份；事件里也不带 IP / cookie。
"""
import json, os, glob, re, argparse, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PENDING_DIR = os.path.join(ROOT, 'data', 'stats', 'pending')
AGG_DIR = os.path.join(ROOT, 'data', 'stats', 'agg')


def load_events():
    """读 pending/ 下所有 .json，返回事件列表（坏文件跳过）。"""
    evts = []
    if not os.path.isdir(PENDING_DIR):
        return evts
    for fn in glob.glob(os.path.join(PENDING_DIR, '*.json')):
        try:
            with open(fn, 'r', encoding='utf-8') as f:
                txt = f.read().strip()
            if not txt:
                continue
            # 允许一个文件里是单对象或 JSON 数组
            obj = json.loads(txt)
            if isinstance(obj, list):
                evts.extend(obj)
            else:
                evts.append(obj)
        except Exception as e:
            print('  [跳过坏文件] %s: %s' % (os.path.basename(fn), e))
    return evts


def day_of(ts, fallback_day):
    """事件里 day 字段优先，其次从 ts ISO 解析，最后 fallback。"""
    if ts and re.match(r'^\d{4}-\d{2}-\d{2}$', str(ts)):
        return ts[:10]
    if fallback_day and re.match(r'^\d{4}-\d{2}-\d{2}$', str(fallback_day)):
        return fallback_day
    return None


def aggregate(lookback_days):
    events = load_events()
    print('pending 事件总数: %d' % len(events))

    # 全量下载计数（bookId -> 次数）
    downloads = {}
    # 按天：day -> {pv:int, downloads:dict}
    per_day = {}

    for e in events:
        if not isinstance(e, dict):
            continue
        etype = e.get('type')
        ts = e.get('ts')
        day = day_of(ts, e.get('day'))
        payload = e.get('payload') or {}
        if etype == 'download':
            bid = payload.get('bookId') or payload.get('book')
            if bid:
                downloads[bid] = downloads.get(bid, 0) + 1
            if day:
                d = per_day.setdefault(day, {'pv': 0, 'downloads': {}})
                d['downloads'][bid] = d['downloads'].get(bid, 0) + 1
        elif etype == 'pv':
            if day:
                d = per_day.setdefault(day, {'pv': 0, 'downloads': {}})
                d['pv'] += 1

    # 只保留 lookback_days 内的天
    today = datetime.date.today().isoformat()
    cutoff = (datetime.date.today() - datetime.timedelta(days=lookback_days)).isoformat()
    keep_days = {d: v for d, v in per_day.items() if cutoff <= d <= today}

    os.makedirs(AGG_DIR, exist_ok=True)
    # 写 downloads.json（全量累计）
    with open(os.path.join(AGG_DIR, 'downloads.json'), 'w', encoding='utf-8') as f:
        json.dump({
            'total': sum(downloads.values()),
            'downloads': downloads,
            'updated_at': today,
        }, f, ensure_ascii=False, indent=2)
    # 写 agg/<day>.json（按天，仅保留近 lookback 天）
    for d, v in keep_days.items():
        with open(os.path.join(AGG_DIR, d + '.json'), 'w', encoding='utf-8') as f:
            json.dump({'pv': v.get('pv', 0), 'downloads': v.get('downloads', {})},
                      f, ensure_ascii=False, indent=2)
    print('agg 汇总完成: 下载累计 %d 次 / %d 部典籍, 近 %d 天 %d 天有事件' % (
        sum(downloads.values()), len(downloads), lookback_days, len(keep_days)))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--lookback-days', type=int, default=14)
    args = ap.parse_args()
    aggregate(args.lookback_days)
