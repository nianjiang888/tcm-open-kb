# -*- coding: utf-8 -*-
"""
中医开放知识库 v2.5 · 关系网络 HTML 构建器
v2.1 改动：
  1) 显式两条路径：主线(证候→治法→方剂→药材→性味归经) + 溯源线(节点→条目→著作/原文)
  2) 全节点名称显示 + 径向朝外标签 + 白描边防压线
  3) SVG 滚轮缩放 / 拖拽平移 / 缩放按钮 / 复位
  4) 面包屑路径 + 每节点在主路径的位置
  5) 边按关系类型着色，环上标关系名与数量
"""
import json, os

import pathlib
ROOT = str(pathlib.Path(__file__).resolve().parent.parent)
DATA = ROOT + '/source/data'
OUT = ROOT + '/中医开放知识库-关系网络.html'

nodes = json.load(open(DATA + '/nodes.json', encoding='utf-8'))
edges = json.load(open(DATA + '/edges.json', encoding='utf-8'))
# 第7步显示层资源（拼音/繁简/高亮词表），由 _step7_display_assets.py 生成
display = json.load(open(DATA + '/_step7_display.json', encoding='utf-8'))
payload = {'nodes': nodes['nodes'], 'edges': edges['edges'], 'meta': nodes['meta']}

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>中医开放知识库 · 关系网络</title>
<style>
:root{
  --ink:#1c1c2e; --ink2:#26243a; --paper:#f6f5f1; --card:#fff;
  --muted:#71717f; --soft:#9a9aa6; --line:#e6e4de;
  --book:#2f6f9e; --therapy:#8b5e3c; --syndrome:#b03a3a;
  --formula:#3a7d5d; --herb:#8a6d3b; --diet:#b07d2f; --entry:#5a5a7a;
  --shadow:0 1px 3px rgba(20,20,40,.06),0 8px 24px rgba(20,20,40,.05);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--paper);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
  font-size:14px;line-height:1.6;-webkit-font-smoothing:antialiased}
.top{background:linear-gradient(135deg,#1c1c2e,#26203a 55%,#2f2742);
  color:#f3f2f8;padding:18px 30px 16px;position:relative;overflow:hidden}
.top:after{content:"";position:absolute;right:-40px;top:-70px;width:300px;height:300px;
  border-radius:50%;background:rgba(88,74,132,.42);filter:blur(10px)}
.top-in{position:relative;z-index:1;max-width:1440px;margin:0 auto}
.brand{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap}
.brand h1{margin:0;font-size:21px;letter-spacing:.5px;font-weight:650}
.brand .ver{font-size:12px;color:#b9b4cf;border:1px solid #4a4468;border-radius:20px;padding:1px 10px}
.brand .sub{font-size:13px;color:#c8c4da}
.stats{display:flex;gap:10px;margin-top:14px;flex-wrap:wrap;align-items:center}
.stat{display:flex;align-items:baseline;gap:6px}
.stat b{font-size:20px;font-weight:680}
.stat span{font-size:12px;color:#b9b4cf}
.stat .dot{width:8px;height:8px;border-radius:50%;display:inline-block;margin-right:2px}
/* 分类计色胶囊：色块+亮色数字，每个可点；深墨底上用半透明亮色描边 */
.stat-cap{position:relative;align-items:center;gap:7px;padding:5px 12px 5px 11px;border-radius:9px;
  border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.05);cursor:pointer;transition:.15s}
.stat-cap:hover{background:rgba(255,255,255,.13);border-color:var(--sc);transform:translateY(-1px)}
.stat-cap.on{background:rgba(255,255,255,.17);border-color:var(--sc);box-shadow:inset 0 0 0 1px var(--sc)}
.stat-chip{width:10px;height:22px;border-radius:3px;background:var(--sc);flex:none;
  box-shadow:0 0 10px -2px var(--sc)}
.stat-cap b{font-size:20px;font-weight:700;color:var(--sc);font-variant-numeric:tabular-nums}
.stat-cap.on b{filter:brightness(1.15)}
.stat-cap span{font-size:12px;color:#e4e0f0}

/* ===== 主路径 stepper ===== */
.pathbar{background:#fff;border-bottom:1px solid var(--line);padding:14px 30px 12px}
.pathbar-in{max-width:1440px;margin:0 auto}
.path-hd{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:10px}
.path-hd .lb{font-size:13px;font-weight:680}
.path-hd .hint{font-size:12px;color:var(--muted)}
.steps{display:flex;align-items:stretch;gap:0;flex-wrap:wrap}
.step{display:flex;align-items:center;gap:8px;padding:7px 13px;border:1px solid var(--line);
  border-radius:10px;cursor:pointer;background:#fcfbf9;transition:.15s;min-width:118px}
.step:hover{border-color:#b9b4cf;background:#faf9fc}
.step.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.step.done{border-color:#cfcbd9;background:#f4f2f8}
.step .sn{width:19px;height:19px;border-radius:50%;background:#eceaf0;color:#5a5a7a;
  font-size:11px;display:flex;align-items:center;justify-content:center;flex:none;font-weight:700}
.step.on .sn{background:#fff;color:var(--ink)}
.step .sl{font-size:13px;font-weight:600;white-space:nowrap}
.step .sc{font-size:11px;color:var(--soft);font-variant-numeric:tabular-nums}
.step.on .sc{color:#c8c4da}
.parrow{display:flex;align-items:center;padding:0 7px;color:#b4b0bc;font-size:14px}
.path-foot{font-size:12px;color:var(--muted);margin-top:9px}
.path-foot b{color:var(--ink)}
.proof{display:flex;align-items:center;gap:8px;margin-top:9px;font-size:12px;color:var(--muted);
  border-top:1px dashed var(--line);padding-top:9px;flex-wrap:wrap}
.proof .pl{font-weight:600;color:var(--ink)}
.proof .pbtn{border:1px solid var(--line);border-radius:14px;padding:2px 10px;cursor:pointer;background:#faf9f6}
.proof .pbtn:hover{border-color:#b9b4cf}

.wrap{max-width:1440px;margin:0 auto;padding:18px 30px 60px}
.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:10px}
.search{flex:1;min-width:260px;display:flex;align-items:center;gap:8px;background:var(--card);
  border:1px solid var(--line);border-radius:12px;padding:9px 14px;box-shadow:var(--shadow)}
.search input{border:0;outline:0;flex:1;font-size:14px;background:transparent;color:var(--ink)}
.btn{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:9px 14px;
  cursor:pointer;font-size:13px;color:var(--ink);transition:.15s}
.btn:hover{border-color:#c9c4bb;background:#fbfaf7}
.btn.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.hint{font-size:12px;color:var(--soft)}
.crumb{font-size:12px;color:var(--muted);margin:0 0 12px;display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.crumb .citem{cursor:pointer;color:#5a6f9e}
.crumb .citem:hover{text-decoration:underline}
.crumb .cnow{color:var(--ink);font-weight:600}
.crumb .csep{color:#c4c1ba}
.layout{display:flex;gap:0;align-items:stretch;position:relative}
/* 第63步：stage 不再随右栏高度拉伸（否则底部留大片死白），改为按自身内容高度 */
.layout > .stage{flex:1;min-width:0;align-self:flex-start}
.layout > .panel{width:360px;flex:none}
/* 第46步：专注阅读——右栏放宽到 58%，给正文留够每行的字数 */
.layout.read-wide > .panel{width:58%;min-width:520px}
.layout.read-wide > .stage{flex:1;min-width:0;opacity:.55;transition:opacity .18s}
.layout > .resizer{width:8px;flex:none;cursor:col-resize;position:relative;margin:0 -3px;z-index:10}
.layout > .resizer::after{content:'';position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);
  width:3px;height:36px;border-radius:2px;background:var(--line);transition:background .15s}
.layout > .resizer:hover::after{background:#b9b4cf}
@media(max-width:900px){.layout{flex-direction:column}.layout > .panel{width:auto}}
.side,.panel,.stage{background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow)}
.side{display:none}
/* 类型色卡条（顶部） */
.typecaps{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 4px;padding:0 4px}
.typecap{display:flex;align-items:center;gap:6px;font-size:11px;color:var(--muted);
  padding:3px 10px;border-radius:14px;border:1px solid var(--line);background:#fff;cursor:pointer;transition:.12s}
.typecap:hover{border-color:#b9b4cf;background:#faf9fc}
.typecap .tc-dot{width:8px;height:8px;border-radius:50%;flex:none}
.typecap .tc-num{font-weight:650;color:var(--ink);font-variant-numeric:tabular-nums}
.tab{display:flex;align-items:center;gap:9px;padding:9px 10px;border-radius:10px;cursor:pointer;
  font-size:13px;transition:.12s;margin-bottom:3px}
.tab:hover{background:#f5f4f0}
.tab.on{background:#efeee9;font-weight:600;box-shadow:inset 3px 0 0 var(--tc,transparent)}
.tab .cdot{width:10px;height:10px;border-radius:50%;flex:none}
.tab .cn{flex:1}
.tab .num{font-size:12px;color:var(--soft);font-variant-numeric:tabular-nums}
.layersep{font-size:11px;color:var(--soft);padding:10px 8px 4px;border-top:1px dashed var(--line);margin-top:8px}
/* 第63步：stage 高度随内容自适应——原来写死 min-height:600px，
   拖动 resizer 改变 stage 宽度时，SVG 等比缩放带动 stage 总高度跳变，底部留出大片死白。
   改法：① stage 不再撑高（min-height:0 + align-self:flex-start）；
        ② svg.net 给固定视口高度（宽度仍 100%），推拉时图区高度恒定，页面不跳。 */
.stage{min-height:0;position:relative;overflow:hidden}
/* 第45步：内页色彩延续——stage 级分类色只做细线/小色块点缀，不铺底 */
.stage{border-top:3px solid var(--sc,transparent)}
.stage-hd{padding:14px 18px;border-bottom:1px solid var(--line);display:flex;
  justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.stage-hd .t{font-size:15px;font-weight:650;display:flex;align-items:center;gap:8px}
.stage-hd .t::before{content:"";width:4px;height:15px;border-radius:2px;background:var(--sc,var(--line));flex:none}
.stage-hd .d{font-size:12px;color:var(--muted)}
.stagepath{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:9px 18px;
  background:#faf9fc;border-bottom:1px solid var(--line);font-size:12px}
.stagepath .now{background:var(--ink);color:#fff;border-radius:12px;padding:2px 10px;font-weight:600}
.stagepath .sp{padding:2px 9px;border:1px solid var(--line);border-radius:12px;cursor:pointer;background:#fff}
.stagepath .sp:hover{border-color:#b9b4cf}
.stagepath .fin{color:#9c6b1f;background:#faf3e3;border-radius:12px;padding:2px 10px}
.svgwrap{width:100%;position:relative}
/* 第63步：viewBox 高宽比固定 1100:720，SVG 高度不再随 stage 宽度漂移，
   resizer 推拉时图区高度恒定（之前 height:auto 会让 stage 拉宽时整体变高，
   底部被顶出死白）。 */
svg.net{display:block;width:100%;height:auto;aspect-ratio:1100/720;cursor:grab;touch-action:none}
/* 第63步：条目节点的周边关系改卡片式——环形图对 437 个"卷篇带上百方"的条目
   是灾难（一个环塞不下），对只有 2 条边的条目又是浪费。
   卡片布局：著作归属行 → 前后篇导航 → 语义关联实体（方剂/药材，分组折叠）→ 空态。 */
.eg-cards{display:flex;flex-direction:column;gap:10px;padding:14px 18px 16px}
.eg-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12px;color:var(--muted)}
.eg-row .crumb-like{display:inline-flex;align-items:center;gap:6px;color:var(--ink)}
.eg-nav{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.eg-nav .rv-btn{font-size:12px;padding:4px 10px}
.eg-group{border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff}
.eg-group-hd{display:flex;align-items:center;gap:8px;padding:8px 12px;cursor:pointer;
  font-size:12px;font-weight:600;color:#33333f;background:#faf9f6;user-select:none}
.eg-group-hd .gd{margin-left:auto;font-size:11px;color:var(--soft);transition:transform .15s}
.eg-group.closed .gd{transform:rotate(-90deg)}
.eg-group-bd{display:flex;flex-wrap:wrap;gap:6px;padding:10px 12px;border-top:1px solid var(--line)}
.eg-group.closed .eg-group-bd{display:none}
.eg-chip{display:inline-flex;align-items:center;gap:5px;font-size:12px;padding:3px 9px;
  border:1px solid var(--line);border-radius:14px;cursor:pointer;background:#fff;transition:.12s;
  max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.eg-chip:hover{border-color:var(--sc,#4a4270);background:#f7f5fb}
.eg-formula-card{display:flex;flex-direction:column;gap:2px;border:1px solid var(--line);
  border-radius:9px;padding:8px 10px;cursor:pointer;background:#fff;transition:.12s;min-width:180px;flex:1 1 200px}
.eg-formula-card:hover{border-color:#3a7d5d;background:#f4faf6}
.eg-formula-card .fc-n{font-size:13px;font-weight:600;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.eg-formula-card .fc-c{font-size:11px;color:var(--soft);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.eg-peek{font-size:12px;color:var(--soft);padding:2px 2px 0;cursor:pointer}
.eg-peek:hover{color:var(--ink)}
/* 第65步：内容细分——概念六组 + 文中概念关联 */
.cg-wrap{border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff}
.cg-hd{display:flex;align-items:center;gap:8px;padding:8px 12px;cursor:pointer;font-size:12px;font-weight:600;color:#33333f;background:#faf9f6;user-select:none}
.cg-hd .gd{margin-left:auto;font-size:11px;color:var(--soft)}
.cg-wrap.closed .gd{transform:rotate(-90deg)}
.cg-bd{padding:10px 12px;border-top:1px solid var(--line);display:flex;flex-direction:column;gap:9px}
.cg-wrap.closed .cg-bd{display:none}
.cg-line{display:flex;align-items:flex-start;gap:9px;font-size:12px}
.cg-line .cg-lb{flex:0 0 64px;color:var(--soft);font-size:11px;padding-top:4px;text-align:right}
.cg-line .cg-chips{display:flex;flex-wrap:wrap;gap:5px}
.cg-chip{display:inline-flex;align-items:center;font-size:12px;padding:3px 9px;border:1px solid var(--line);
  border-left:3px solid var(--cc,#888);border-radius:6px;cursor:pointer;background:#fff;transition:.12s}
.cg-chip:hover{background:#f7f5fb;border-color:var(--cc,#888)}
.cg-rel{display:flex;flex-wrap:wrap;gap:6px}
.cg-rel>span{display:inline-flex;align-items:center;gap:5px;font-size:12px;padding:3px 9px;
  border:1px solid #e6dce9;border-radius:14px;background:#fdfaff;cursor:pointer;color:#5b3a6b}
.cg-rel>span:hover{border-color:#b83280;background:#faf3fb}
.cg-rel .arw{color:#b83280;font-weight:700}
.cp-list{display:flex;flex-direction:column;gap:6px}
.cp-item{display:flex;align-items:center;gap:8px;font-size:12px;padding:6px 10px;border:1px solid var(--line);
  border-radius:8px;cursor:pointer;background:#fff;transition:.12s}
.cp-item:hover{border-color:var(--sc,#4a4270);background:#f7f5fb}
svg.net.dragging{cursor:grabbing}
.search svg{flex:none}
.zoomctl{position:absolute;right:12px;top:12px;display:flex;flex-direction:column;gap:5px;z-index:3}
.zoomctl button{width:30px;height:30px;border:1px solid var(--line);background:#fff;border-radius:8px;
  cursor:pointer;font-size:16px;color:var(--ink);box-shadow:var(--shadow);line-height:1}
.zoomctl button:hover{background:#f4f2f8}
.zoomctl button.zr{font-size:10px;height:26px}
.ztip{position:absolute;left:12px;bottom:10px;font-size:11px;color:var(--soft);background:rgba(255,255,255,.82);
  border-radius:8px;padding:3px 8px;pointer-events:none}
/* 第67/68步：周边关系图排版（框宽自适应 / 正交树连线 / 关系胶囊 / 精进） */
.stage.ego-stage{display:flex;flex-direction:column}
.ego-wrap{position:relative;flex:1;min-height:0;display:flex;flex-direction:column;background:#fbfaf7}
.ego-wrap .eggraph{flex:1;min-height:0;display:block;width:100%;height:100%;cursor:grab;touch-action:none}
.ego-wrap .eggraph.dragging{cursor:grabbing}
/* 第68步：连线更细、更柔 */
.egedge{stroke:#d3d0c6;stroke-width:1;fill:none}
.egbox{transition:stroke .12s ease,filter .12s ease}
g.n:hover .egbox{stroke:#191921 !important;filter:drop-shadow(0 2px 6px rgba(20,20,40,.10))}
.ego-legend{display:flex;gap:14px;flex-wrap:wrap;align-items:center;padding:8px 18px;
  border-top:1px solid var(--line);font-size:11px;color:var(--muted);flex:none}
.ego-legend i{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:5px}
.legend{display:flex;gap:14px;flex-wrap:wrap;padding:10px 18px;border-top:1px solid var(--line);font-size:12px;color:var(--muted)}
.legend i{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:5px}
.node{cursor:pointer}
.node:hover circle{stroke-width:3}
.node text{pointer-events:none}
.nlbl{font-size:10px;fill:#33333f;paint-order:stroke;stroke:#fff;stroke-width:3px;
  stroke-linejoin:round;pointer-events:none}
.nlbl.sm{font-size:9px}
.ringlbl{font-size:11px;fill:#7a7686;paint-order:stroke;stroke:#fff;stroke-width:4px;
  stroke-linejoin:round;pointer-events:none;font-weight:600}
.edge{stroke:#c9c7c0;stroke-width:1.3;transition:opacity .18s}
.edge.weak{stroke-dasharray:4 4}
.edge.hot{stroke-width:1.8}
.panel{max-height:90vh;overflow:hidden;display:flex;flex-direction:column;position:sticky;top:12px}
.p-tabbar{display:flex;gap:2px;border-bottom:1px solid var(--line);padding:0 12px;flex-shrink:0;background:#fff}
.p-tab{padding:9px 14px;font-size:12px;color:var(--muted);cursor:pointer;border-bottom:2px solid transparent;transition:.15s}
.p-tab.on{color:var(--ink);border-bottom-color:var(--sc,#4a4270);font-weight:600}
.p-tab-count{font-size:10px;color:var(--soft);margin-left:3px}
.p-tab-body{flex:1;overflow:auto;padding:12px 16px 16px}
/* 右栏设置按钮 */
.p-setting{padding:9px 10px;font-size:14px;color:var(--muted);cursor:pointer;transition:.15s;line-height:1}
.p-setting:hover{color:var(--ink)}
.p-setting-panel{display:none;position:absolute;right:8px;top:40px;z-index:20;background:#fff;
  border:1px solid var(--line);border-radius:10px;padding:10px 14px;box-shadow:0 4px 16px rgba(0,0,0,.08);
  font-size:12px;min-width:180px}
.p-setting-panel.open{display:block}
.p-setting-panel label{display:flex;align-items:center;gap:6px;padding:4px 0;cursor:pointer}
.p-setting-panel input{margin:0}
.psp-title{font-weight:650;font-size:12px;color:var(--ink);margin-bottom:6px;padding-bottom:6px;
  border-bottom:1px solid var(--line)}
.psp-note{font-size:10px;color:var(--soft);margin-top:8px;line-height:1.5;border-top:1px dashed var(--line);padding-top:6px}
/* 第47步：高亮词类筛选 */
.psp-sub{font-size:11px;color:var(--soft);margin:8px 0 4px;padding-top:6px;border-top:1px dashed var(--line)}
.psp-hlgrid{display:grid;grid-template-columns:1fr 1fr;gap:2px 8px;margin-bottom:6px}
.psp-hlgrid label{padding:2px 0;font-size:12px}
.hlsw{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:2px;vertical-align:middle}
.p-empty{color:var(--soft);font-size:13px;padding:20px 6px;line-height:1.8}
.p-badge{display:inline-block;font-size:11px;color:#fff;border-radius:6px;padding:2px 9px;margin-bottom:8px}
.p-title{font-size:18px;font-weight:680;margin:0 0 4px}
.p-sub{font-size:12px;color:var(--muted);margin-bottom:12px}
.p-sec{margin:14px 0 0}
.p-sec .lb{font-size:11px;color:var(--soft);letter-spacing:.5px;margin-bottom:4px}
.p-sec .tx{font-size:13px;color:#33333f;background:#faf9f6;border:1px solid var(--line);
  border-radius:8px;padding:9px 11px;line-height:1.7}
.p-kv{display:grid;grid-template-columns:64px 1fr;gap:4px 8px;font-size:12px;margin-top:6px}
.p-kv .k{color:var(--soft)}
.p-kv .v{color:#33333f}
.rel{display:flex;align-items:center;gap:7px;padding:7px 8px;border:1px solid var(--line);
  border-radius:8px;margin-bottom:5px;cursor:pointer;font-size:12px;transition:.12s}
.rel:hover{background:#f7f6f2;border-color:#cdc9c0}
.rel .rt{color:var(--soft);font-size:11px;white-space:nowrap}
.rel .rn{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rel .ar{color:var(--soft)}
.weak-tag{font-size:10px;color:#8a6d3b;background:#f6f0e2;border-radius:4px;padding:0 5px}
.wait{font-size:12px;color:#9c6b1f;background:#faf3e3;border:1px solid #ecdcb8;
  border-radius:8px;padding:8px 10px;line-height:1.65}
.stepbox{font-size:12px;border:1px solid #d8d4e2;border-radius:8px;padding:9px 11px;
  background:#f7f5fb;line-height:1.7}
.stepbox b{color:#4a4270}
/* 第77步：全局关系图 */
.atlas-wrap{padding:8px 18px;overflow:auto}
.atlas-svg{display:block;width:100%;max-width:980px;height:auto;margin:0 auto;aspect-ratio:980/680}
.atlas-node:hover circle{stroke-width:3;filter:drop-shadow(0 2px 5px rgba(0,0,0,.12))}
.wall{padding:14px 18px;max-height:660px;overflow:auto}
/* 第77步：类型页筛选框 */
.wall-filter{padding:10px 18px 0;display:flex;align-items:center;gap:10px}
.wall-filter input{flex:1;max-width:420px;border:1px solid var(--line);border-radius:8px;padding:7px 11px;font-size:12.5px;background:#fff;color:var(--ink);outline:none}
.wall-filter input:focus{border-color:#b9b4cf;box-shadow:0 0 0 3px rgba(185,180,207,.18)}
.wall-qn{font-size:11px;color:var(--soft)}
.wall-group.hide{display:none}
.wall-card.hide{display:none}
.wall-group{margin-bottom:16px}
.wall-gh{display:flex;align-items:center;gap:8px;font-size:13px;padding:5px 0 8px;
  border-bottom:1px dashed var(--line);margin-bottom:8px;position:sticky;top:0;background:#fff;z-index:2}
.wall-gh b{font-weight:650}
.wall-gn{font-size:11px;color:var(--soft);background:#f1efe9;border-radius:10px;padding:1px 8px}
.wall-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:6px}
.wall-card{display:flex;flex-direction:column;gap:3px;border:1px solid var(--line);border-radius:8px;
  border-left:3px solid var(--wc,transparent);
  padding:8px 10px 7px;background:#fcfbf9;cursor:pointer;font-size:12px;transition:.12s;min-width:0;position:relative}
.wall-card:hover{border-color:#b9b4cf;border-left-color:var(--wc,transparent);background:#faf9fc;transform:translateY(-1px)}
.wc-dot{display:none}
.wc-name{font-size:13px;font-weight:600;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.4;padding-right:22px}
.wc-meta{font-size:10px;color:var(--soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* 卡片墙分组标题的小色点也跟分类色走 */
.wall-gh .cdot{width:9px;height:9px;border-radius:50%;flex:none;opacity:.9}
.diet-tag{color:#b07d2f;background:#faf2e2;border-radius:4px;padding:1px 5px}
.pending-tag{color:#8a6d3b;background:#f6f0e2;border-radius:4px;padding:1px 5px}
.wc-deg{font-size:10px;color:#8a8794;background:#f0eee8;border-radius:8px;padding:0 6px;position:absolute;top:7px;right:8px}
.ov-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;padding:18px}
@media(max-width:760px){.ov-grid{grid-template-columns:repeat(2,1fr)}}
.ov-card{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:14px;padding:16px;cursor:pointer;transition:.15s;background:#fcfbf9}
.ov-card::before{content:"";position:absolute;left:0;top:0;right:0;height:4px;background:var(--oc)}
.ov-card:hover{transform:translateY(-2px);box-shadow:var(--shadow);border-color:var(--oc)}
.ov-card .hd{display:flex;align-items:center;gap:9px}
.ov-card .hd .cdot{width:14px;height:14px;border-radius:4px}
.ov-card .hd .nm{font-size:15px;font-weight:650}
.ov-card .hd .tag{font-size:10px;color:var(--soft);border:1px solid var(--line);border-radius:8px;padding:1px 7px;margin-left:auto}
.ov-card .big{font-size:30px;font-weight:700;margin:10px 0 0;font-variant-numeric:tabular-nums;color:var(--oc)}
.ov-card .desc{font-size:12px;color:var(--muted);margin-top:2px}
.ov-card .bar{height:5px;border-radius:3px;margin-top:10px;opacity:.85}
.chain-wrap{padding:18px}
.chain-step{border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin-bottom:10px;background:#fcfbf9}
.chain-step .cs-hd{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--soft);margin-bottom:6px}
.chain-step .cs-hd .cdot{width:9px;height:9px;border-radius:50%}
.chain-step .cs-name{font-size:14px;font-weight:600;margin-bottom:5px}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{font-size:12px;border:1px solid var(--line);border-radius:16px;padding:3px 10px;cursor:pointer;background:#fff}
.chip:hover{border-color:#b9b4cf;background:#faf9fc}
.chip.wait{color:#9c6b1f;border-color:#ecdcb8;background:#faf3e3}
.arrow{text-align:center;color:var(--soft);font-size:18px;line-height:1;margin:-4px 0 6px}
.note-box{margin-top:14px;font-size:12px;color:var(--muted);background:#faf9f6;
  border:1px solid var(--line);border-radius:10px;padding:11px 13px;line-height:1.75}
.note-box b{color:var(--ink)}
.gate{margin-top:14px;border-top:1px solid var(--line);padding-top:12px}
.gate textarea{width:100%;min-height:64px;border:1px solid var(--line);border-radius:8px;
  padding:9px 10px;font-size:12px;resize:vertical;font-family:inherit;color:var(--ink)}
.gate .go{margin-top:8px;display:flex;gap:8px;align-items:center}
.gate .msg{font-size:12px;margin-top:7px;line-height:1.6}

/* ===== 阅读视图（第46步·古籍版式） ===== */
/* 定位：把原来"一坨黑字"改成能久读的经籍版式——逐字注音、按语义断行、米白纸底。
   参考的是古籍阅读器的通用做法：拼音独立栅格对齐、短句独占一行、长句在逗号处均分。 */
.read-view{
  font-size:20px;line-height:1.3;color:#2b2621;word-break:break-word;
  background:#fbf8f1;border:1px solid #e2dbcb;border-radius:4px;
  padding:26px 30px 30px;font-family:"Songti SC","SimSun","STSong","Noto Serif SC",serif;
}
.read-view h2.rv-title{
  font-size:24px;font-weight:700;margin:26px 0 18px;color:#9b2c22;
  letter-spacing:1px;padding-bottom:10px;border-bottom:1px solid #d9d2c2;
  font-family:"Songti SC","SimSun","STSong",serif;
}
.read-view h2.rv-title:first-child{margin-top:4px}
.read-view h3.rv-sub{
  font-size:19px;font-weight:700;margin:22px 0 14px;color:#a8763c;
  padding-left:12px;border-left:3px solid #a8763c;letter-spacing:.5px;
}
/* 一段 = 若干语义行 */
.read-view p.rv-par{margin:0 0 16px;text-indent:0;line-height:1.3}
.read-view .rv-plain{margin:0 0 16px}
.read-view .rv-source{font-size:11px;color:#8d8377;margin-bottom:14px;
  padding-bottom:10px;border-bottom:1px dashed #d9d2c2}
.read-view .rv-bookcrumb{font-size:12px;color:#8d8377;margin-bottom:8px}
.read-view .rv-bookcrumb b{color:#9b2c22;font-weight:600}
/* 语义行：每行独立，行距靠 margin 控制 */
.rv-ln{display:block;margin-bottom:10px;white-space:normal}
.rv-ln:last-child{margin-bottom:0}
/* 每个字一格：拼音在上、汉字在下，纵向栅格对齐 */
.zi{display:inline-block;text-align:center;vertical-align:bottom;min-width:1em;position:relative}
.zi .py{
  display:block;font-family:"Times New Roman",Georgia,serif;
  font-size:11px;color:#97897a;font-weight:400;font-style:normal;
  line-height:1.15;letter-spacing:0;white-space:nowrap;margin-bottom:2px;
}
/* 第47步：没有拼音的字（标点/无注音字）不占注音那行高度 */
.zi .py:empty{display:none;margin:0}
.zi.pn{color:#6b6257}
/* 拼音关掉：字直接排成正常行，行距收紧 */
.rv-nopy .zi .py{display:none}
.rv-nopy .rv-ln{margin-bottom:2px;line-height:1.9}
/* 第47步：拼音开关关掉时，注音行是空 &#160; 占位，这里让它不占高度 */
.read-view .zi .py:empty,
.read-view.rv-nopy .zi .py{display:none}
/* 第49步：繁体显示——只加粗「真正变成繁体的字」，其余保持原样细宋体。
   做法：渲染时逐字比对，凡简体与繁体不同（气→氣、肾→腎）就挂 .fz 类，
   该类只做 font-weight:700，字体栈一律沿用正文宋体，不换字形。
   这样一页里只有变了形的字被强调出来，繁简差异一眼可辨，整页仍是一套宋体。 */
.read-view .zi.fz{font-weight:700}
/* 繁体字若落在高亮底色里，加粗后颜色再深一档，避免糊在底纹上 */
.read-view .mk-herb .zi.fz{color:#6f5228}
.read-view .mk-formula .zi.fz{color:#1d5f6b}
.read-view .mk-syndrome .zi.fz{color:#8d2a2a}
.read-view .mk-therapy .zi.fz{color:#7a4d13}

/* 第51步：阅读工具条——钉在阅读区顶部，滚多远都能翻页/回目录 */
.rv-tools{
  position:sticky;top:0;z-index:6;display:flex;align-items:center;gap:6px;flex-wrap:wrap;
  padding:8px 2px 9px;margin:-4px 0 10px;
  background:rgba(255,255,255,.94);backdrop-filter:blur(8px);
  border-bottom:1px solid var(--line);
}
.rv-btn{
  font-family:inherit;font-size:12px;color:var(--ink2,#5c5347);background:#fff;
  border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;
  transition:.12s;white-space:nowrap;
}
.rv-btn:hover{border-color:#a8763c;color:#a8763c}
.rv-btn.disabled{color:#c2bdb2;cursor:not-allowed;background:#faf9f6;border-color:#eee9dd}
.rv-btn.disabled:hover{border-color:#eee9dd;color:#c2bdb2}
.rv-pos{font-size:11px;color:var(--soft);font-variant-numeric:tabular-nums;padding:0 4px}
.rv-sp{flex:1}

/* 阅读视图目录 */
.rv-toc{margin-bottom:16px;border:1px solid var(--line);border-radius:10px;
  background:#fcfbf9;overflow:hidden}
.rv-toc-h{padding:8px 12px;font-size:12px;font-weight:600;color:#4a4270;
  background:#f7f5fb;border-bottom:1px solid var(--line);cursor:pointer;
  display:flex;align-items:center;justify-content:space-between}
.rv-toc-b{padding:8px 0;max-height:280px;overflow:auto;display:none}
.rv-toc.open .rv-toc-b{display:block}
.rv-toc-item{padding:5px 14px;font-size:12px;cursor:pointer;transition:.1s;
  border-left:2px solid transparent;color:#444}
.rv-toc-item:hover{background:#f0eee8;border-left-color:#b9b4cf}
.rv-toc-item.lvl-1{padding-left:14px;font-weight:600}
.rv-toc-item.lvl-2{padding-left:26px;font-size:12px;color:#555}

.read-empty{color:var(--soft);font-size:13px;padding:30px 10px;text-align:center;line-height:1.8}

/* ===== 第7步 显示层开关与效果 ===== */
.disp{display:flex;gap:14px;align-items:center;flex-wrap:wrap;background:#f7f5fb;
  border:1px solid var(--line);border-radius:10px;padding:7px 12px;margin-bottom:10px;font-size:12px}
.disp .dl{font-weight:600;color:#4a4270}
.disp label{display:flex;align-items:center;gap:4px;cursor:pointer;color:var(--muted);white-space:nowrap}
.disp input{accent-color:#5a5a7a;cursor:pointer}
.disp .dn{color:var(--soft);font-size:11px}
/* 拼音 */
.py{font-size:11px;color:#8a7fa8;letter-spacing:.3px;margin-bottom:3px;font-variant-numeric:tabular-nums}
/* 高亮：医家紫 / 经络蓝 / 脏腑绿 / 药棕 / 方青 / 证红 / 法橙
   第47步：阅读面板里的高亮只给字加底色，不动拼音行，
   所以规则要落在 .zi 上而不是 ruby，且底色要淡，别盖住纸感。 */
.mk-person{color:#6b4a9c;background:#f1ebfa;border-radius:3px;padding:0 2px}
.mk-meridian{color:#2f6f9e;background:#e9f2fa;border-radius:3px;padding:0 2px}
.mk-organ{color:#2f7d5a;background:#e7f5ee;border-radius:3px;padding:0 2px}
.mk-herb{color:#8a6d3b;background:#f7f0e2;border-radius:3px;padding:0 2px}
.mk-formula{color:#2e7d8a;background:#e6f4f6;border-radius:3px;padding:0 2px}
.mk-syndrome{color:#a83a3a;background:#fbeceb;border-radius:3px;padding:0 2px}
.mk-therapy{color:#9a6420;background:#fbf2e0;border-radius:3px;padding:0 2px}
/* 阅读面板内：高亮落在字上，拼音保持灰色 */
.read-view .mk-herb .zi,
.read-view .mk-formula .zi,
.read-view .mk-syndrome .zi,
.read-view .mk-therapy .zi,
.read-view .mk-meridian .zi,
.read-view .mk-organ .zi,
.read-view .mk-person .zi{background:transparent;padding:0}
.read-view .mk-herb{background:#f7f0e2;border-radius:3px}
.read-view .mk-formula{background:#e6f4f6;border-radius:3px}
.read-view .mk-syndrome{background:#fbeceb;border-radius:3px}
.read-view .mk-therapy{background:#fbf2e0;border-radius:3px}
.read-view .mk-meridian{background:#e9f2fa;border-radius:3px}
.read-view .mk-organ{background:#e7f5ee;border-radius:3px}
.read-view .mk-person{background:#f1ebfa;border-radius:3px}
.read-view .mk-herb .zi{color:#7a5f34}
.read-view .mk-formula .zi{color:#256b77}
.read-view .mk-syndrome .zi{color:#9a3232}
.read-view .mk-therapy .zi{color:#8a5a1c}
/* 白话折叠 */
.baihua{margin-top:9px;border:1px solid #d8d4e2;border-radius:8px;background:#faf9fc;overflow:hidden}
.baihua summary{cursor:pointer;font-size:11px;color:#4a4270;padding:6px 10px;font-weight:600;list-style:none}
.baihua summary::-webkit-details-marker{display:none}
.baihua summary:before{content:"▸ ";color:#8a7fa8}
.baihua[open] summary:before{content:"▾ "}
.baihua .bc{padding:0 10px 9px;font-size:12px;color:#33333f;line-height:1.7}
.baihua .src{font-size:10px;color:var(--soft);margin-top:5px}
/* 注家层（版本互校） */
.annot{margin-top:10px;border-top:1px dashed var(--line);padding-top:8px}
.annot .ah{font-size:11px;color:#8a6d3b;font-weight:600;margin-bottom:5px}
.annot .ar{font-size:11px;color:#5a5a6a;background:#faf9f6;border:1px solid var(--line);
  border-radius:6px;padding:5px 8px;margin-bottom:4px;line-height:1.6}
.annot .ar b{color:#4a4270}
.annot .ar .av{color:var(--soft)}
.axis-switch{display:inline-flex;align-items:center;gap:6px;margin-left:14px}
.ax-lb{font-size:12px;color:var(--muted)}
.ax-btn{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:5px 12px;border-radius:16px;font-size:12px;cursor:pointer}
.ax-btn.on{background:var(--book);color:#fff;border-color:var(--book)}
/* ===== 详情页卡片样式 ===== */
.dc-nav{display:flex;align-items:center;gap:8px;margin-bottom:10px;font-size:12px;color:var(--muted);flex-wrap:wrap}
.dc-back{display:inline-flex;align-items:center;gap:4px;cursor:pointer;padding:3px 10px;border:1px solid var(--line);border-radius:14px;background:#fff;transition:.12s;color:var(--muted)}
.dc-back:hover{border-color:#b9b4cf;color:var(--ink);background:#faf9fc}
.dc-back.disabled{opacity:.4;cursor:not-allowed}
.dc-crumb{display:flex;align-items:center;gap:4px;flex-wrap:wrap;font-size:12px}
.dc-crumb .ci{cursor:pointer;color:#5a6f9e}
.dc-crumb .ci:hover{text-decoration:underline}
.dc-crumb .cn{color:var(--ink);font-weight:600}
.dc-crumb .cs{color:#c4c1ba}
.dc-card{background:var(--card);border:1px solid var(--line);border-radius:8px;margin-bottom:12px;overflow:hidden}
.dc-card-hd{font-size:11px;color:var(--soft);letter-spacing:.5px;padding:8px 12px 6px;border-bottom:1px solid #f4f2ee;font-weight:600}
.dc-card-bd{padding:10px 12px;font-size:13px;color:#33333f;line-height:1.7}
.dc-card-bd.two-col{display:grid;grid-template-columns:1fr 1fr;gap:8px 14px}
.dc-card-bd .kv{display:contents}
.dc-card-bd .kv .k{color:var(--soft);font-size:12px}
.dc-card-bd .kv .v{color:#33333f;font-size:13px}
/* 第77步：详情标题行 + 收藏按钮 */
.dc-headrow{display:flex;align-items:flex-start;justify-content:space-between;gap:10px}
.fav-btn{flex:none;border:1px solid var(--line);background:#fff;color:var(--muted);border-radius:8px;
  padding:4px 9px;font-size:11.5px;cursor:pointer;transition:.12s}
.fav-btn:hover{border-color:#d8b25a;color:#a67c1e}
.fav-btn.on{border-color:#d8b25a;color:#a67c1e;background:#fdf7e8}
/* 第77步：笔记面板 */
.note-panel{font-size:12.5px}
.np-hd{font-weight:650;color:var(--ink);margin-bottom:8px;display:flex;gap:8px;align-items:center}
.np-list{display:flex;flex-direction:column;gap:4px;max-height:220px;overflow:auto}
.np-item{display:flex;align-items:center;gap:8px;padding:6px 8px;border:1px solid var(--line);border-radius:7px;background:#fcfbf9}
.np-dot{width:8px;height:8px;border-radius:50%;flex:none}
.np-name{flex:1;cursor:pointer;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.np-name:hover{color:#4a4270;text-decoration:underline}
.np-del{cursor:pointer;color:var(--soft);font-size:15px;line-height:1}
.np-del:hover{color:#c0392b}
.np-empty{color:var(--soft);font-size:12px;padding:10px;line-height:1.6}
.np-text{width:100%;min-height:140px;resize:vertical;border:1px solid var(--line);border-radius:8px;
  padding:9px 11px;font-size:12.5px;line-height:1.6;color:var(--ink);background:#fff;outline:none}
.np-text:focus{border-color:#b9b4cf}
.np-ops{display:flex;gap:8px;margin-top:8px}
.np-tip{font-size:11px;color:var(--soft);margin-top:10px;line-height:1.5}
.dc-title{font-size:18px;font-weight:680;margin:0 0 2px;color:var(--ink)}
/* 第45步：详情标题下加一道分类色短下划线，内页也能认出是哪个体系 */
.dc-title::after{content:"";display:block;width:36px;height:2px;border-radius:1px;
  background:var(--sc,var(--line));margin-top:7px;opacity:.75}
.dc-subline{font-size:12px;color:var(--muted);margin-bottom:2px;display:flex;gap:10px;flex-wrap:wrap}
.dc-subline span{white-space:nowrap}
.dc-wait{color:#9c6b1f;background:#faf3e3;border-radius:6px;padding:6px 10px;font-size:12px;line-height:1.6}
.dc-herb-link{color:#6b46c1;background:#f3eefa;border-radius:4px;padding:0 4px;cursor:pointer;font-weight:500}
.dc-herb-link:hover{background:#e6dff5;text-decoration:underline}
.dc-chips{display:flex;gap:6px;flex-wrap:wrap}
.dc-chip{font-size:12px;border-radius:14px;padding:3px 10px;border:1px solid var(--line);background:#fff;cursor:pointer;transition:.12s;display:inline-flex;align-items:center;gap:5px}
.dc-chip:hover{border-color:#b9b4cf;background:#faf9fc}
.dc-chip::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;opacity:.6}
.dc-chip.s-syndrome{color:#b03a3a;border-color:#f0d5d5;background:#fdf6f6}
.dc-chip.s-therapy{color:#8b5e3c;border-color:#ead9c9;background:#faf5f0}
.dc-chip.s-formula{color:#3a7d5d;border-color:#c9e2d5;background:#f4faf6}
.dc-chip.s-herb{color:#8a6d3b;border-color:#e6d9be;background:#faf6ed}
.dc-chip.s-book{color:#2f6f9e;border-color:#c8dcec;background:#f3f7fb}
.dc-rel-list .rel{margin-bottom:4px}
.dc-history{margin-top:14px;padding-top:10px;border-top:1px dashed var(--line)}
.dc-history .h-title{font-size:11px;color:var(--soft);letter-spacing:.5px;margin-bottom:6px;font-weight:600}
.dc-history .h-list{display:flex;flex-direction:column;gap:3px}
.dc-history .h-item{font-size:12px;cursor:pointer;padding:4px 8px;border-radius:6px;display:flex;align-items:center;gap:6px;color:var(--ink)}
.dc-history .h-item:hover{background:#f5f4f0}
.dc-history .h-item .ht{color:var(--soft);font-size:11px;min-width:36px}
.dc-history .h-item .hn{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dc-formula-grid{display:flex;flex-direction:column;gap:4px}
.dc-formula-grid .fg-item{display:flex;align-items:center;gap:6px;font-size:12px;cursor:pointer;padding:4px 8px;border-radius:6px}
.dc-formula-grid .fg-item:hover{background:#f5f4f0}
.dc-formula-grid .fg-item .fgn{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dc-boundary{font-size:12px;color:#9c6b1f;background:#faf3e3;border:1px solid #ecdcb8;border-radius:8px;padding:8px 10px;line-height:1.65}
.dc-badge{display:inline-block;font-size:11px;color:#fff;border-radius:6px;padding:2px 9px;margin-bottom:6px}
.dc-entry-evidence{display:flex;flex-direction:column;gap:6px}
.dc-entry-evidence .ev-item{font-size:12px;padding:6px 8px;background:#faf9f6;border:1px solid var(--line);border-radius:6px;line-height:1.5}
.dc-view-all{font-size:11px;color:#5a6f9e;cursor:pointer;margin-top:4px;display:inline-block}
.dc-view-all:hover{text-decoration:underline}
/* 第75步：使用说明弹窗 */
.hlp-mask{position:fixed;inset:0;background:rgba(18,17,26,.55);z-index:9999;display:none;align-items:center;justify-content:center;padding:24px}
.hlp-mask.on{display:flex}
.hlp-box{background:var(--card);border-radius:18px;max-width:920px;width:100%;max-height:88vh;display:flex;flex-direction:column;box-shadow:0 24px 70px rgba(0,0,0,.35);overflow:hidden}
.hlp-hd{display:flex;align-items:center;gap:12px;padding:18px 24px;border-bottom:1px solid var(--line);background:linear-gradient(135deg,#1c1c2e,#2f2742)}
.hlp-hd h2{margin:0;font-size:18px;color:#fff;font-weight:650;letter-spacing:.4px}
.hlp-hd .hlp-sub{font-size:12px;color:#c8c4da;flex:1}
.hlp-hd .hlp-x{cursor:pointer;color:#e4e0f0;font-size:22px;line-height:1;border:1px solid #4a4468;border-radius:8px;width:32px;height:32px;display:flex;align-items:center;justify-content:center;background:transparent}
.hlp-hd .hlp-x:hover{background:rgba(255,255,255,.12)}
.hlp-bd{padding:6px 26px 26px;overflow-y:auto;font-size:13.5px;line-height:1.8;color:var(--ink)}
.hlp-bd h3{font-size:15px;margin:22px 0 8px;padding-left:10px;border-left:3px solid #0f7b8a;color:#1c1c2e}
.hlp-bd h4{font-size:13.5px;margin:14px 0 5px;color:#2b2b3a}
.hlp-bd p{margin:7px 0}
.hlp-bd ul{margin:7px 0;padding-left:22px}
.hlp-bd li{margin:4px 0}
.hlp-bd .hlp-note{background:#faf3e3;border:1px solid #ecdcb8;border-radius:8px;padding:9px 13px;color:#7a5a20;font-size:12.5px;margin:12px 0}
.hlp-bd table{width:100%;border-collapse:collapse;margin:10px 0;font-size:12.5px}
.hlp-bd th,.hlp-bd td{border:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
.hlp-bd th{background:#f6f5f1;font-weight:600;color:#3a3a48}
.hlp-bd .sw{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:middle}
.hlp-bd .hlp-stage{background:#f6f8fa;border:1px dashed #c9d4dd;border-radius:10px;padding:12px 16px;margin:10px 0;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px;line-height:1.7;color:#2a4a63}
.hlp-bd code{background:#f0eeea;border-radius:4px;padding:1px 5px;font-size:12px}
/* 第78步：下载典籍区（列出 40 部有正文典籍，逐本下载逐字原文 JSON） */
.dl-mask{position:fixed;inset:0;background:rgba(18,17,26,.55);z-index:9998;display:none;align-items:center;justify-content:center;padding:24px}
.dl-mask.on{display:flex}
.dl-box{background:var(--card);border-radius:18px;max-width:680px;width:100%;max-height:88vh;display:flex;flex-direction:column;box-shadow:0 24px 70px rgba(0,0,0,.35);overflow:hidden}
.dl-hd{display:flex;align-items:center;gap:12px;padding:18px 24px;border-bottom:1px solid var(--line);background:linear-gradient(135deg,#1c1c2e,#2f2742)}
.dl-hd h2{margin:0;font-size:18px;color:#fff;font-weight:650;letter-spacing:.4px}
.dl-hd .dl-sub{font-size:12px;color:#c8c4da;flex:1}
.dl-hd .dl-x{cursor:pointer;color:#e4e0f0;font-size:22px;line-height:1;border:1px solid #4a4468;border-radius:8px;width:32px;height:32px;display:flex;align-items:center;justify-content:center;background:transparent}
.dl-hd .dl-x:hover{background:rgba(255,255,255,.12)}
.dl-search{padding:14px 22px 6px;display:flex;align-items:center;gap:10px;border-bottom:1px solid var(--line)}
.dl-search input{flex:1;border:1px solid var(--line);border-radius:9px;padding:8px 12px;font-size:13px;background:#fff;color:var(--ink);outline:none}
.dl-search input:focus{border-color:#0f7b8a}
.dl-search .dl-count{font-size:12px;color:var(--soft);white-space:nowrap}
.dl-list{overflow-y:auto;padding:8px 22px 20px}
.dl-note{padding:12px 24px;background:#faf3e3;border-top:1px solid #ecdcb8;color:#7a5a20;font-size:12px;line-height:1.6}
.dl-row{display:flex;align-items:center;gap:12px;padding:11px 14px;border-radius:10px;margin:6px 0;background:#f7f6f2;border:1px solid var(--line);transition:background .12s}
.dl-row:hover{background:#eef1f5}
.dl-row .dl-name{font-size:14px;font-weight:650;color:#1c1c2e;flex:1;cursor:pointer}
.dl-row .dl-name:hover{color:#0f7b8a;text-decoration:underline}
.dl-row .dl-era{font-size:11.5px;color:var(--soft);white-space:nowrap;max-width:120px;overflow:hidden;text-overflow:ellipsis}
.dl-row .dl-stat{font-size:11px;color:#4a4270;white-space:nowrap;font-variant-numeric:tabular-nums}
.dl-row .dl-dl{flex:none;border:1px solid #0f7b8a;color:#0f7b8a;background:transparent;border-radius:8px;padding:5px 11px;font-size:12px;cursor:pointer;font-weight:600}
.dl-row .dl-dl:hover{background:#0f7b8a;color:#fff}
.dl-row .dl-dl:active{transform:scale(.97)}
/* 第79步：统计面板（复用 dl-mask/dl-box 骨架，st- 前缀是内容样式） */
#stBody{padding:20px 24px}
#stBody h3{margin:2px 0 10px;font-size:15px;color:#1c1c2e;font-weight:650}
#stBody h4{margin:14px 0 8px;font-size:13px;color:#4a4470;font-weight:650}
.st-row{display:flex;align-items:center;justify-content:space-between;padding:9px 14px;background:#f7f6f2;border:1px solid var(--line);border-radius:9px;margin:7px 0;font-size:13px;color:var(--ink)}
.st-row b{font-size:15px;font-variant-numeric:tabular-nums;color:#0f7b8a;font-weight:700}
.st-table{width:100%;border-collapse:collapse;font-size:12.5px}
.st-table th,.st-table td{padding:7px 10px;text-align:left;border-bottom:1px solid var(--line)}
.st-table th{color:var(--soft);font-weight:600;font-size:11.5px}
.st-table td:last-child,.st-table th:last-child{text-align:right;font-variant-numeric:tabular-nums}
.st-empty{font-size:12.5px;color:var(--soft);padding:14px 0;line-height:1.6}
.st-note{font-size:11.5px;color:var(--soft);padding:12px 0 2px;line-height:1.6;border-top:1px dashed var(--line)}
</style>
</head>
<body>
<div class="top"><div class="top-in">
  <div class="brand">
    <h1>中医开放知识库</h1>
    <span class="ver" id="verTag">关系网络</span>
    <span class="sub">两条路径：主线走到药，溯源线走到原文</span>
  </div>
  <div class="stats" id="stats"></div>
</div></div>

<div class="wrap">
  <div class="bar">
    <div class="search">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9a9aa6" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
      <input id="q" placeholder="搜索名称 / 别名 / 正文关键词，如：桂枝汤、察舌、淡豆豉、瘀血" autocomplete="off">
      <span class="hint" id="qhint"></span>
    </div>
    <button class="btn" id="b-ov">总纲</button>
    <button class="btn" id="b-atlas" onclick="goAtlas()" title="一张图看全库主干关系">全局关系图</button>
    <button class="btn" id="b-random" onclick="goRandom()" title="随机跳到一个有原文的条目">随机漫游</button>
    <button class="btn" id="b-chain">证-法-方-药链</button>
    <button class="btn" id="b-gate">投稿闸门</button>
    <button class="btn" id="b-help" onclick="openHelp()">? 使用说明</button>
    <button class="btn" id="b-st" onclick="openStatsPanel()" title="查看下载量与访问统计">统计</button>
    <button class="btn primary" id="b-dl" onclick="openBookDownload()" title="下载典籍逐字原文">下载典籍</button>
  </div>
  <div class="crumb" id="crumb"></div>
  <div class="layout">
    <div class="stage" id="stage"></div>
    <div class="resizer" id="resizer" title="拖动调整右栏宽度"></div>
    <div class="panel" id="panel">
      <div class="p-tabbar" id="pTabbar">
        <div class="p-tab on" data-tab="rel" onclick="switchPTab('rel')">关系</div>
        <div class="p-tab" data-tab="read" onclick="switchPTab('read')">阅读</div>
        <div class="p-tab" data-tab="note" onclick="switchPTab('note')">笔记</div>
        <div style="flex:1"></div>
        <div class="p-setting" id="pWideBtn" onclick="toggleWide()" title="专注阅读：把右栏放宽">⇔</div>
        <div class="p-setting" id="pSettingBtn" onclick="togglePSetting()" title="显示设置">⚙</div>
        <div class="p-setting-panel" id="pSettingPanel">
          <div class="psp-title">显示设置</div>
          <label><input type="checkbox" id="d-py" checked> 拼音注释</label>
          <label><input type="checkbox" id="d-fan"> 繁体显示</label>
          <label><input type="checkbox" id="d-hl" checked> 原文高亮</label>
          <div class="psp-sub">高亮哪些词类</div>
          <div class="psp-hlgrid">
            <label><input type="checkbox" class="hlk" data-kind="formula" checked> <i class="hlsw mk-formula"></i>方剂</label>
            <label><input type="checkbox" class="hlk" data-kind="herb" checked> <i class="hlsw mk-herb"></i>药材</label>
            <label><input type="checkbox" class="hlk" data-kind="syndrome" checked> <i class="hlsw mk-syndrome"></i>证候</label>
            <label><input type="checkbox" class="hlk" data-kind="therapy" checked> <i class="hlsw mk-therapy"></i>治法</label>
            <label><input type="checkbox" class="hlk" data-kind="meridian" checked> <i class="hlsw mk-meridian"></i>经络</label>
            <label><input type="checkbox" class="hlk" data-kind="organ" checked> <i class="hlsw mk-organ"></i>脏腑</label>
            <label><input type="checkbox" class="hlk" data-kind="person" checked> <i class="hlsw mk-person"></i>医家</label>
          </div>
          <label><input type="checkbox" id="d-bai"> 白话折叠</label>
          <label><input type="checkbox" id="d-annot" checked> 注家层</label>
          <div class="psp-note">拼音/繁简为机器转换，仅辅助阅读；原文与出处为准。</div>
        </div>
      </div>
      <div class="p-tab-body" id="pRel">
        <div class="p-empty">点任一节点查看它的全部关系。<br><br>数据只写有出处的内容；药材性味归经本地无溯源数据，一律标<b>待考</b>，不编造。</div>
      </div>
      <div class="p-tab-body" id="pRead" style="display:none">
        <div class="read-empty">选中条目或著作节点后，在此查看原文正文。<br>支持分段、章节目录、前后篇跳转。</div>
      </div>
      <div class="p-tab-body" id="pNote" style="display:none">
        <div class="note-panel">
          <div class="np-hd">收藏的节点 <span id="npCount" class="wall-qn"></span></div>
          <div id="npList" class="np-list"></div>
          <div class="np-hd" style="margin-top:12px">我的笔记（自动保存在本机）</div>
          <textarea id="npText" class="np-text" placeholder="读到什么、想到什么，随手记在这里…" oninput="saveNote()"></textarea>
          <div class="np-ops">
            <button class="btn" onclick="exportNotes()" title="把收藏和笔记导出为 Markdown 文件">导出笔记</button>
            <button class="btn" onclick="clearNotes()" title="清空本机收藏和笔记">清空</button>
          </div>
          <div class="np-tip">收藏与笔记只存在当前浏览器，不上传；换设备不会同步。</div>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="hlp-mask" id="hlpMask" onclick="if(event.target===this)closeHelp()">
  <div class="hlp-box">
    <div class="hlp-hd">
      <h2>中医开放知识库 · 使用说明</h2>
      <span class="hlp-sub">怎么看这张关系图 · 点任意节点继续下钻</span>
      <span class="hlp-x" onclick="closeHelp()" title="关闭">×</span>
    </div>
    <div class="hlp-bd">
<h3>一、这个库是什么</h3>
<p>把中医古籍、教材里的知识拆成八类可追溯的"节点"，再用"关系"把它们连成一张网。所有内容只写有出处的信息，没有出处的标<b>待考</b>，不编造。它面向文献学习与检索，<b>不是诊疗工具</b>，具体用药与灸法须由执业医师辨证施行。</p>
<p>顶栏的彩色数字是八类节点，点任一色块进入该类体系：</p>
<table><tr><th>色块</th><th>类型</th><th>一句话说明</th></tr>
<tr><td><i class="sw" style="background:#7ab0e8"></i></td><td>著作</td><td>以著作时间线为经的古籍源头</td></tr>
<tr><td><i class="sw" style="background:#e8915c"></i></td><td>治法</td><td>治则八法与辨证法</td></tr>
<tr><td><i class="sw" style="background:#ec6a6a"></i></td><td>证候</td><td>教材标准证型</td></tr>
<tr><td><i class="sw" style="background:#63c69a"></i></td><td>方剂</td><td>经典方剂（伤寒/金匮/温病/文献）</td></tr>
<tr><td><i class="sw" style="background:#e7c15c"></i></td><td>食补</td><td>药酒/汤疗/粥疗，民间经验，非方剂非诊疗</td></tr>
<tr><td><i class="sw" style="background:#b18cf0"></i></td><td>药材</td><td>从方剂原料真实抽取</td></tr>
<tr><td><i class="sw" style="background:#4ec8d4"></i></td><td>条目</td><td>古籍辨读与教材篇目，正文按篇存放</td></tr>
<tr><td><i class="sw" style="background:#e879b8"></i></td><td>概念</td><td>理论概念，从正文逐字抽取，分六组</td></tr>
</table>
<p>页面有两条主路径：<b>证 → 法 → 方 → 药</b> 是主线（点工具条"证-法-方-药链"可看全链）；<b>溯源线</b>从条目/著作点"读原文"直达古籍正文。食补是旁支，可顺原料药单向进经典方，反向不通。</p>

<h3>二、页面怎么分</h3>
<ul>
<li><b>左栏（舞台）</b>：关系图、总纲、链路都画在这里，是主要的操作区。</li>
<li><b>右栏（面板）</b>：分"关系""阅读""笔记"三个页签。点左栏任一节点，右栏显示它的详情（出处、原文组成、白话解读、注家层等）；详情标题旁有"☆ 收藏"，可把节点存进笔记。</li>
<li><b>面包屑</b>（搜索框下那行"总纲 › …"）：显示当前位置，可逐级点回上级。</li>
<li><b>工具条</b>：<b>全局关系图</b>一张图看八类主干关系；<b>随机漫游</b>随机跳到一个有原文、有关系的条目，不知道从哪看起时点它；<b>证-法-方-药链</b>看主线全链；<b>投稿闸门</b>做合规自检。</li>
<li><b>类型页筛选</b>：进入任一体系后，卡片墙上方有筛选框，输入名称或别名即时收敛；手机上关系图支持单指拖动、双指捏合缩放。</li>
</ul>
<div class="hlp-note">"笔记"页签里的收藏和文字只存在当前浏览器（本机 localStorage），不上传、换设备不同步；可点"导出笔记"存成 Markdown 文件。</div>

<h3>三、关系图怎么读（重点）</h3>
<p>进入任一节点，左栏出现"XX · 周边关系"图。<b>中心那个大框就是当前节点</b>；点图上任意节点，它会变成新的中心，整圈关系重画。这是这张图最重要的用法——一路点下去就能在知识网里穿行。</p>
<div class="hlp-stage">        〔卷上〕　〔扁鹊心书〕　〔卷下〕   ← 上方：书名居中，左右是同书前后篇
                  (承接)   │ 属于   (承接)   ← 前后篇下方各有"承接"胶囊
              ┌─────●─────┐
              │  卷中(中心) │
              └─────┬─────┘
         应用传导 ↓     ↓ 物质组成   ← 下方：每个虚线大框是一类关系
       ┌────────┐  ┌────────┐
       │ 本篇方剂 │  │ 本篇药材 │
       └────────┘  └────────┘</div>
<h4>1. 上方横带：这本书的上下文</h4>
<ul>
<li><b>中间的书名</b>：当前篇目出自哪本书（关系胶囊写"属于"）。</li>
<li><b>左"卷上"/右"卷下"</b>（或"上一篇/下一篇"）：同一本书里紧挨着的前后篇，胶囊写"承接"。这就是你说的"上下游"——<b>它说的是书内篇目顺序</b>。</li>
</ul>
<h4>2. 下方大框：这个节点的各类关系</h4>
<p>每<b>一类</b>关系画一个虚线大框，框里的小框是具体节点，中心到大框的箭头上压着一个<b>关系胶囊</b>，写明到底是什么关系。点框里任一节点即可下钻。常见的分组：</p>
<ul>
<li><b>本篇方剂 / 本篇药材</b>：这一篇里提到的方和药。</li>
<li><b>关联证候 / 关联治法</b>：这一篇对应的证与法。</li>
<li><b>提到它的条目</b>（概念页）：全库哪些篇目提到这个概念。</li>
<li><b>文中固定搭配</b>（概念页）：如"肝开窍于目"这类成对出现的概念，胶囊写"相互关联"。</li>
<li><b>概念六组</b>（脏腑/官窍/经络/气血阴阳/病机状态/理论范畴）：颜色按图例区分，胶囊写"内容细分"。</li>
</ul>
<h4>3. 关系胶囊词典</h4>
<table><tr><th>胶囊文字</th><th>含义</th></tr>
<tr><td>属于</td><td>本篇目出自这本书</td></tr>
<tr><td>承接</td><td>同书的前一篇 / 后一篇</td></tr>
<tr><td>内容细分</td><td>概念归入某一理论组</td></tr>
<tr><td>应用传导</td><td>治法、方剂在正文中的应用</td></tr>
<tr><td>物质组成</td><td>方剂由哪些药材构成</td></tr>
<tr><td>文献支撑</td><td>哪些条目支撑这个概念</td></tr>
<tr><td>相互关联</td><td>正文中成对出现的概念搭配</td></tr>
<tr><td>证候对应 / 治法对应</td><td>证与法、法与证的对应</td></tr>
</table>
<h4>4. 操作</h4>
<ul>
<li><b>滚轮缩放 · 拖拽移动</b>：图大而密时先缩小看全局，再点感兴趣的节点下钻。</li>
<li>右侧 <b>＋ / － / 复位</b>：放大、缩小、回到初始视图。</li>
<li><b>读原文</b>（条目/著作页）：跳到右栏"阅读"页签看古籍正文。</li>
<li><b>← 上一步 / ↺ 回到起点</b>：退回上一个节点 / 回到总纲。</li>
</ul>
<div class="hlp-note">图下方若显示"此节点暂未抽出下游关系"，意思是：这个节点目前只挂了"出处 + 前后篇"这类骨架关系，还没从正文里抽出方剂/药材/概念等深层关系——不代表它没有上下文。新近补入的古籍多处于这种"骨架"状态，深层抽取会逐步补上。</div>

<h3>四、右栏阅读与显示设置</h3>
<ul>
<li><b>阅读页签</b>：正文按篇分节，带目录，可跳上一篇/下一篇；拼音注释、繁简切换、原文高亮、白话折叠、注家层都可在齿轮"显示设置"里开关。</li>
<li><b>高亮词类</b>：可单独开关方剂/药材/证候/治法/经络/脏腑/医家的彩色标记。</li>
</ul>
<div class="hlp-note">拼音与繁简为机器转换，仅辅助阅读；<b>原文与出处为准</b>。药材性味归经本地无溯源数据的一律标"待考"，不编造具体数值。</div>

<h3>五、数据来源与边界</h3>
<p>优先采用 IMA 知识库与用户提供的全本 txt，逐字照录，附出处。方剂组成、主治、医论均来自原文，非个性化建议。弱关联与待考项在统计条里单独计数，便于判断可信度。本库用于文献检索与学习，<b>不作为个体诊疗依据</b>。</p>
    </div>
  </div>
</div>

<!-- 第78步：下载典籍区 -->
<div class="dl-mask" id="dlMask" onclick="if(event.target===this)closeBookDownload()">
  <div class="dl-box">
    <div class="dl-hd">
      <h2>下载典籍</h2>
      <span class="dl-sub">40 部有正文的古籍 · 逐字原文 JSON</span>
      <span class="dl-x" onclick="closeBookDownload()" title="关闭">×</span>
    </div>
    <div class="dl-search">
      <input id="dlQ" placeholder="按书名 / 朝代筛选…" autocomplete="off">
      <span class="dl-count" id="dlCount"></span>
    </div>
    <div class="dl-list" id="dlList"></div>
    <div class="dl-note">每部书一个 JSON，键为条目 id、值为逐字正文（含卷目与前后篇顺序）。离线可用、可二次整理；本库只做文献检索与学习，<b>不作为个体诊疗依据</b>。</div>
  </div>
</div>

<!-- 第79步：统计面板（页面 PV + 典籍下载量，数据来自 GitHub Actions 汇总的 agg/） -->
<div class="dl-mask" id="stMask" onclick="if(event.target===this)closeStatsPanel()">
  <div class="dl-box">
    <div class="dl-hd">
      <h2>使用统计</h2>
      <span class="dl-sub">页面访问 · 典籍下载量（近 14 天）</span>
      <span class="dl-x" onclick="closeStatsPanel()" title="关闭">×</span>
    </div>
    <div class="dl-list" id="stBody"></div>
  </div>
</div>

<script>
const DATA = __DATA__;
const DISPLAY = __DISPLAY__;
// 第79步：统计事件入口（Cloudflare Worker）。线上部署后把 URL 填进来；
// 留空则前端 PV/下载事件不落库（不影响功能）。见 source/stats-endpoint/。
const STATS_ENDPOINT = '__STATS_ENDPOINT__';
const NODES = DATA.nodes, EDGES = DATA.edges;
const TC = {book:'著作',therapy:'治法',syndrome:'证候',formula:'方剂',diet:'食补',herb:'药材',entry:'条目',concept:'概念'};
const COLOR = {book:'#2b6cb0',therapy:'#c05621',syndrome:'#c53030',formula:'#2f855a',diet:'#b7791f',herb:'#6b46c1',entry:'#0f7b8a',concept:'#b83280'};
// 深墨底上的分类亮色：顶部统计条/总纲卡片用，保证对比度（数据点/色块点缀，不铺大面积底）
// 条目原为紫系(#553c9a/#9d8ce8)，与药材紫(#6b46c1/#b18cf0)过近，第45步改青色系拉开距离
const TOP_COLOR = {book:'#7ab0e8',therapy:'#e8915c',syndrome:'#ec6a6a',formula:'#63c69a',diet:'#e7c15c',herb:'#b18cf0',entry:'#4ec8d4',concept:'#e879b8'};
// 第65步：概念六组的小色块（只做点缀，不铺大面积底）
const CG_ORDER = ['脏腑','官窍','经络','气血阴阳','病机状态','理论范畴'];
const CG_COLOR = {'脏腑':'#c53030','官窍':'#2b6cb0','经络':'#2f855a','气血阴阳':'#b7791f','病机状态':'#805ad5','理论范畴':'#0f7b8a'};
const ET = {entry_book:'条目→著作',book_content:'著作收录',entry_therapy:'条目→治法',entry_syndrome:'条目→证候',
  entry_formula:'条目→方剂',entry_herb:'条目→药材',entry_next:'下一篇',entry_prev:'上一篇',formula_book:'方剂出自卷篇',formula_herb:'经典方含药',diet_ingredient:'食补含原料',
  entry_concept:'本篇概念',concept_concept:'文中概念关联',
  syndrome_therapy:'证候→辨证法',syndrome_method:'证候→治法(弱)',therapy_formula:'治法→方/食补(弱)'};
const EC = {entry_book:'#2b6cb0',book_content:'#2b6cb0',entry_therapy:'#c05621',entry_syndrome:'#c53030',
  entry_formula:'#c53030',entry_herb:'#6b46c1',entry_next:'#0f7b8a',entry_prev:'#0f7b8a',formula_book:'#b7791f',formula_herb:'#6b46c1',diet_ingredient:'#b7791f',syndrome_therapy:'#0f7b8a',
  entry_concept:'#b83280',concept_concept:'#b83280',
  syndrome_method:'#c05621',therapy_formula:'#2f855a'};
const DESC = {book:'以著作时间线为经',therapy:'治则八法与辨证法',syndrome:'教材标准证型',
  formula:'经典方剂（伤寒/金匮/温病/文献）',diet:'食补经验（药酒/汤疗/粥疗·非诊疗·非方剂）',herb:'从方剂原料真实抽取',entry:'古籍辨读与教材条目',
  concept:'理论概念（正文逐字抽取·六组）'};
const MAIN = ['syndrome','therapy','formula','herb'];
const MAIN_LABEL = {syndrome:'证候',therapy:'治法',formula:'方剂',herb:'药材',wait:'性味归经'};
const byId={}, byType={}, adj={};
NODES.forEach(n=>{byId[n.id]=n;(byType[n.type]||(byType[n.type]=[])).push(n)});
EDGES.forEach(e=>{
  (adj[e.from]||(adj[e.from]=[])).push({peer:e.to,edge:e,dir:'out'});
  (adj[e.to]||(adj[e.to]=[])).push({peer:e.from,edge:e,dir:'in'});
});
// 第8步核心：药/方/食补三分的可视过滤（renderEgo / relList / 详情计数统一走这里）
//  - 药材节点：只显示经典方配方边(formula_herb)，屏蔽食补原料边(diet_ingredient)
//    → 点药不再跳到粥/酒里，这是用户强反馈的根因修复。
//  - 方剂节点：屏蔽指向食补的反向边（本库无 formula→diet 边，护栏兜底）。
//  - 食补节点：保留全部 diet_ingredient（从食补可顺原料药二跳到经典方，单向可达）。
function visiblePeers(id){
  const list=adj[id]||[], n=byId[id];
  if(!n)return list;
  if(n.type==='herb')return list.filter(p=>p.edge.type!=='diet_ingredient');
  if(n.type==='formula')return list.filter(p=>{
    const q=byId[p.peer];
    return !(p.edge.type==='diet_ingredient' && q && q.type==='diet');
  });
  return list;
}
const typeOrder=['book','therapy','syndrome','formula','herb','diet','entry','concept'];
const weakCount=EDGES.filter(e=>e.confidence==='weak').length;
const allHerb=NODES.filter(n=>n.type==='herb').length;
const verifiedHerb=NODES.filter(n=>n.type==='herb'&&n.properties_verified===true).length;
const waitHerb=allHerb-verifiedHerb;  // 第4步已溯源 72，其余待考
// 第8步：食疗已独立为 diet 类型——药/方/食补三分，各算各的
const allFormula=NODES.filter(n=>n.type==='formula').length;   // 经典方 77
const dietFormula=NODES.filter(n=>n.type==='diet').length;     // 食补 135
const classicFormula=allFormula;
const dietIngredient=EDGES.filter(e=>e.type==='diet_ingredient').length;  // 405
const formulaHerb=EDGES.filter(e=>e.type==='formula_herb').length;        // 412

let mode='overview', curType=null, curNode=null, trail=[];
let bookAxis='era';  // 第12步：著作页双轴，era=年代 / school=学科
let zoomApi=null;
// 导航记忆系统：浏览历史栈 + 当前指针
const HISTORY_MAX=10;
let navHistory=[], navHistIdx=-1;
function pushHistory(id,name,type){
  // 截断指针之后的记录
  navHistory=navHistory.slice(0,navHistIdx+1);
  navHistory.push({id:id,name:name,type:type});
  if(navHistory.length>HISTORY_MAX)navHistory.shift();
  navHistIdx=navHistory.length-1;
}
function historyBack(){
  if(navHistIdx<=0)return false;
  navHistIdx--;
  const h=navHistory[navHistIdx];
  if(h.type==='__overview__'){goOverview(true);return true}
  if(byId[h.id]){goNode(h.id,true,true);return true}
  return false;
}
function historyForward(){
  if(navHistIdx>=navHistory.length-1)return false;
  navHistIdx++;
  const h=navHistory[navHistIdx];
  if(h.type==='__overview__'){goOverview(true);return true}
  if(byId[h.id]){goNode(h.id,true,true);return true}
  return false;
}
function renderHistoryBlock(){
  if(!navHistory.length)return '';
  const start=Math.max(0,navHistory.length-6);
  const items=navHistory.slice(start,navHistIdx).concat(navHistory.slice(navHistIdx+1));
  const recent=items.slice(-5).reverse();
  if(!recent.length)return '';
  let h='<div class="dc-history"><div class="h-title">最近浏览</div><div class="h-list">';
  recent.forEach(r=>{
    h+='<div class="h-item" onclick="goNode(\''+r.id+'\')"><span class="ht">'+TC[r.type]+'</span><span class="hn">'+esc(T(r.name))+'</span></div>';
  });
  h+='</div></div>';
  return h;
}
function renderDetailCrumb(n){
  const typeName=TC[n.type]||'';
  let backDisabled=navHistIdx<=0;
  let h='<div class="dc-nav">'+
    '<span class="dc-back'+(backDisabled?' disabled':'')+'" '+(backDisabled?'':'onclick="historyBack()"')+'>← 返回</span>'+
    '<span class="dc-crumb">'+
      '<span class="ci" onclick="goOverview()">总纲</span>'+
      '<span class="cs">›</span>'+
      '<span class="ci" onclick="goType(\''+n.type+'\')">'+typeName+'</span>'+
      '<span class="cs">›</span>'+
      '<span class="cn">'+esc(T(short(n.name,12)))+'</span>'+
    '</span>'+
    '</div>';
  return h;
}

/* ===== 第7步 显示层五功能 =====
   数据来自 DISPLAY：拼音 pypinyin 生成 / 繁简 zhconv 转换 / 高亮词表从真实节点抽取。
   白话不机器翻译，只用数据里本就是白话说明的字段；注家层只用 evidence 真实版本字段。 */
function on(id){const el=document.getElementById(id);return el&&el.checked}
// 白话开关开启时，正文不再重复展示白话字段，统一收进折叠区（同一数据不画两遍）
function baiMode(){return on('d-bai')}
// 繁简：查 DISPLAY.fan_sent 映射（Python 侧预转，真转换非空 CSS 类）
// 第48步：整句映射 341 KB 太大，外置到 data/fan_sent.js 按需加载；
// 阅读面板的逐字繁体走 fan_char 单字表（1756 字），不依赖整句表。
function T(s){
  if(!on('d-fan')||!s)return s;
  const sent=DISPLAY.fan_sent||window.__FAN_SENT__;
  if(sent&&sent[s])return sent[s];                // 整句优先（避多音/异体歧义）
  const fc=DISPLAY.fan_char||{};                  // 单字兜底：任意组合文本都能转
  return String(s).split('').map(ch=>fc[ch]||ch).join('');
}
// 切繁体时按需把整句表拉进来（离线版已内嵌为 window.__FAN_SENT__，不会发请求）
let fanSentLoading=null;
function ensureFanSent(){
  if(window.__FAN_SENT__||fanSentLoading)return fanSentLoading||Promise.resolve();
  fanSentLoading=fetch('data/fan_sent.js')
    .then(r=>r.text()).then(t=>{eval(t);})
    .catch(()=>{window.__FAN_SENT__={};});
  return fanSentLoading;
}
// 拼音：查 DISPLAY.pinyin（pypinyin 真注音）
function PY(name){
  if(!on('d-py')||!name)return '';
  const p=DISPLAY.pinyin[name]||DISPLAY.pinyin[T(name)];
  return p?'<div class="py">'+esc(p)+'</div>':'';
}
// 高亮：按长度降序替换，先转义再插标签，避免 XSS；词表来自真实实体
function HL(text){
  let raw=T(text)||'';
  if(!on('d-hl'))return esc(raw);
  const H=DISPLAY.hl;
  // 收集所有要标的词（带类别），长词优先；逐字扫描原文，只标未重叠位置，
  // 避免 split/join 的嵌套标签问题，也避开正则元字符转义。
  const marks=[];
  const groups=[['person','mk-person'],['formula','mk-formula'],['herb','mk-herb'],
                ['meridian','mk-meridian'],['organ','mk-organ']];
  groups.forEach(([k,cls])=>{
    (H[k]||[]).forEach(w=>{if(w&&w.length>=2)marks.push({w:T(w),cls:cls})});
  });
  marks.sort((a,b)=>b.w.length-a.w.length);
  const used=new Array(raw.length).fill(false);
  const hits=[];
  marks.forEach(m=>{
    let from=0,pos;
    while((pos=raw.indexOf(m.w,from))>=0){
      let free=true;
      for(let i=pos;i<pos+m.w.length;i++){if(used[i]){free=false;break}}
      if(free){
        for(let i=pos;i<pos+m.w.length;i++)used[i]=true;
        hits.push({p:pos,len:m.w.length,cls:m.cls,w:m.w});
      }
      from=pos+m.w.length;
    }
  });
  hits.sort((a,b)=>a.p-b.p);
  let out='',at=0;
  hits.forEach(h=>{
    out+=esc(raw.slice(at,h.p));
    out+='<span class="'+h.cls+'">'+esc(h.w)+'</span>';
    at=h.p+h.len;
  });
  return out+esc(raw.slice(at));
}
// 白话折叠：汇总数据里本就是白话说明的字段（hint/note/portrait），不机器翻译原文。
// 开启时正文对应字段隐藏，统一收进这里——同一份数据不画两遍。
function BAI(n){
  if(!baiMode())return '';
  const fields=[['hint','辨证提示'],['note','说明'],['portrait','辨读画像']];
  let rows='';
  fields.forEach(([f,label])=>{
    const v=n[f];
    if(!v||typeof v!=='string')return;
    if(/^（?详见原书|^（详见/.test(v))return;  // 索引占位不算白话
    rows+='<div class="bc"><b style="color:#4a4270">'+label+'：</b>'+HL(v)+'</div>';
  });
  if(!rows)return '<details class="baihua"><summary>白话解读</summary><div class="bc src">本节点无白话说明字段，只有原文与出处。</div></details>';
  return '<details class="baihua"><summary>白话解读（'+fields.filter(f=>n[f[0]]&&typeof n[f[0]]==='string'&&!/^（详见/.test(n[f[0]])).length+' 字段 · 非机器翻译）</summary>'+
    rows+'<div class="src">来源字段：'+esc(n.source||'')+' · 仅供研读，非诊疗依据</div></details>';
}
// 注家层：evidence 的 version/chapter/verify/author + cross_check 互校，全是真实字段
function ANNOT(n){
  if(!on('d-annot'))return '';
  const ev=n.evidence||[];
  let rows='';
  ev.forEach(e=>{
    const bits=[];
    if(e.author)bits.push('<b>'+esc(T(e.author))+'</b>');
    if(e.chapter)bits.push('篇：'+esc(T(e.chapter)));
    if(e.version)bits.push('版本：'+esc(T(e.version)));
    if(e.verify)bits.push('核验：'+esc(T(e.verify)));
    if(e.textbook)bits.push('教材：'+esc(T(e.textbook)));
    if(bits.length)rows+='<div class="ar">'+esc(T(e.source||''))+'　<span class="av">'+bits.join(' · ')+'</span></div>';
  });
  if(n.cross_check)rows+='<div class="ar"><b>版本互校</b>　'+esc(T(n.cross_check))+'</div>';
  if(!rows)return '';
  return '<div class="annot"><div class="ah">注家层 · 版本与互校 '+ev.length+' 条</div>'+rows+'</div>';
}

function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function $(id){return document.getElementById(id)}
function dot(t){return '<i class="cdot" style="background:'+COLOR[t]+'"></i>'}
function short(s,n){s=String(s||'');return s.length>n?s.slice(0,n)+'…':s}

function renderStats(){
  // 版本号从数据 meta 读取（第64步）：以前顶栏写死 v2.1，重建部署后页面仍显示旧版本，
  // 用户以为没更新。现在 meta.version 一改，页面顶栏自动跟着变。
  const vt=$('verTag');
  if(vt&&DATA.meta&&DATA.meta.version)vt.textContent=DATA.meta.version+' · 关系网络';
  const c={};NODES.forEach(n=>c[n.type]=(c[n.type]||0)+1);
  // 7 类做成彩色可点胶囊：色块+亮色数字，替代原搜索栏下重复的 typecaps。
  // 每个都能点开（goType），hover 有反馈；选中态用当前 curType 高亮。
  const typeStats = typeOrder.map(t=>{
    const on = (mode==='type'&&curType===t);
    return '<div class="stat stat-cap'+(on?' on':'')+'" style="--sc:'+TOP_COLOR[t]+'" onclick="goType(\''+t+'\')" title="查看'+TC[t]+'体系">'+
      '<span class="stat-chip"></span><b>'+c[t]+'</b><span>'+TC[t]+'</span></div>';
  }).join('');
  const plainStats =
    '<div class="stat"><b>'+EDGES.length+'</b><span>关系</span></div>'+
    '<div class="stat"><b>'+weakCount+'</b><span>弱关联</span></div>'+
    '<div class="stat"><b>'+waitHerb+'</b><span>药材待考</span></div>'+
    '<div class="stat"><b>'+verifiedHerb+'</b><span>药材已溯源</span></div>';
  $('stats').innerHTML = typeStats + plainStats;
}
// pathbar 与 typecaps 已移除，渲染函数保留空跑，避免残留调用点报错
function renderTypeCaps(){}
function renderSteps(){
  const el=$('steps');if(!el)return;
  el.innerHTML='';
}
function tabHTML(t){
  // 第45步：当前选中项加分类色左侧细条，让左栏也带一点身份色
  return '<div class="tab'+(mode==='type'&&curType===t?' on':'')+'" style="--tc:'+COLOR[t]+'" onclick="goType(\''+t+'\')">'+
    dot(t)+'<span class="cn">'+TC[t]+'</span><span class="num">'+(byType[t]||[]).length+'</span></div>';
}
function renderTabs(){
  // 旧版左侧栏 tabs，已由顶部色卡条替代；元素不存在则跳过
  const tm=$('tabsMain');if(tm)tm.innerHTML=MAIN.map(tabHTML).join('');
  // 第8步：食补独立成支线 tab，与著作/条目并列（旁支，不进证-法-方-药主线）
  const tp=$('tabsProof');if(tp)tp.innerHTML=['diet','book','entry'].map(tabHTML).join('');
}
function renderCrumb(){
  let h='<span class="citem" onclick="goOverview()">总纲</span>';
  trail.forEach((x,i)=>{
    h+='<span class="csep">›</span>';
    if(i===trail.length-1&&mode==='node') h+='<span class="cnow">'+esc(T(short(x.name,18)))+'</span>';
    else h+='<span class="citem" onclick="goNode(\''+x.id+'\',true)">'+esc(T(short(x.name,14)))+'</span>';
  });
  if(mode==='type'&&curType) h+='<span class="csep">›</span><span class="cnow">'+TC[curType]+'体系</span>';
  if(['chain','gate','search'].includes(mode)){
    h+='<span class="csep">›</span><span class="cnow">'+({chain:'证-法-方-药链',gate:'投稿闸门',search:'搜索'}[mode])+'</span>';
  }
  $('crumb').innerHTML=h;
}
function setBtns(){
  $('b-ov').classList.toggle('on',mode==='overview');
  $('b-atlas').classList.toggle('on',mode==='atlas');
  $('b-chain').classList.toggle('on',mode==='chain');
  $('b-gate').classList.toggle('on',mode==='gate');
}
function setBookAxis(ax){bookAxis=ax;render()}
function goOverview(suppressHistory){mode='overview';curType=null;curNode=null;trail=[];if(!suppressHistory)pushHistory('__overview__','总纲','__overview__');render()}
function goAtlas(){mode='atlas';curType=null;curNode=null;trail=[];pushHistory('__atlas__','全局关系图','__atlas__');render()}
function goType(t){mode='type';curType=t;curNode=null;trail=[];render()}
// 第77步：随机漫游——从有语义关系的条目里随机跳一个，降低 8 类节点的入门门槛
function goRandom(){
  const pool=(NODES||[]).filter(n=>n.type==='entry'&&(adj[n.id]||[]).some(a=>/entry_(formula|herb|concept)/.test(a.edge&&a.edge.type||'')));
  const use=pool.length?pool:(NODES||[]).filter(n=>n.type==='entry');
  if(!use.length)return;
  const pick=use[Math.floor(Math.random()*use.length)];
  goNode(pick.id);
}
function goNode(id,keepTrail,skipHistory){
  if(!byId[id]){goOverview();return}
  const n=byId[id];
  mode='node';curNode=id;
  if(!keepTrail){if(!trail.length||trail[trail.length-1].id!==id)trail.push({id:id,name:n.name})}
  else{trail=trail.slice(0,trail.findIndex(x=>x.id===id)+1)}
  if(!skipHistory)pushHistory(id,n.name,n.type);
  render();showDetail(id);
}
function goPrevNode(){
  if(trail.length>1){const prev=trail[trail.length-2];goNode(prev.id,true)}
  else if(curNode)goType(byId[curNode].type);
}
function stageNav(t){
  const idx=MAIN.indexOf(t);
  if(idx<0)return '';
  let h='<div class="stagepath"><span class="now">第 '+(idx+1)+' 站 · '+MAIN_LABEL[t]+'</span>';
  if(idx>0)h+='<span class="sp" onclick="goType(\''+MAIN[idx-1]+'\')">← 上一站 '+MAIN_LABEL[MAIN[idx-1]]+'</span>';
  if(idx<MAIN.length-1)h+='<span class="sp" onclick="goType(\''+MAIN[idx+1]+'\')">下一站 '+MAIN_LABEL[MAIN[idx+1]]+' →</span>';
  h+='<span class="fin">终点：性味归经（待考）</span></div>';
  return h;
}
function stepOfType(t){const i=MAIN.indexOf(t);return i<0?null:i+1}
function pathLoc(n){
  const i=stepOfType(n.type);
  if(n.type==='diet')return '<div class="p-sec"><div class="lb">路径定位</div><div class="stepbox">本节点在<b>食补支线</b>（民间经验，非方剂、非诊疗），独立于证-法-方-药主线。可顺原料药点进经典方，反向不可。</div></div>';
  if(i==null)return '<div class="p-sec"><div class="lb">路径定位</div><div class="stepbox">本节点在<b>证据层</b>：回答"这话有出处吗"。主路径在左侧「链路层」。</div></div>';
  return '<div class="p-sec"><div class="lb">路径定位</div><div class="stepbox">主路径第 <b>'+i+'</b> 站 · '+MAIN_LABEL[n.type]+
    (i<4?'　→ 下一站 <b>'+MAIN_LABEL[MAIN[i]]+'</b>':'　→ 终点 <b>性味归经（待考）</b>')+'</div></div>';
}

function render(){
  renderTabs();renderSteps();renderCrumb();setBtns();
  if(mode==='overview') renderOverview();
  else if(mode==='atlas') renderAtlas();
  else if(mode==='type') renderType(curType);
  else if(mode==='node') renderEgo(curNode);
  else if(mode==='chain') renderChain();
  else if(mode==='gate') renderGate();
  else if(mode==='search') renderSearch();
}

function renderOverview(){
  const c={};NODES.forEach(n=>c[n.type]=(c[n.type]||0)+1);
  const cards=typeOrder.map(t=>{
    const inMain=MAIN.indexOf(t)>=0;
    return '<div class="ov-card" style="--oc:'+TOP_COLOR[t]+'" onclick="goType(\''+t+'\')">'+
      '<div class="hd"><i class="cdot" style="background:'+TOP_COLOR[t]+'"></i><span class="nm">'+TC[t]+'</span>'+
      '<span class="tag">'+(inMain?'主线第'+(MAIN.indexOf(t)+1)+'站':(t==='diet'?'食补支线':(t==='book'?'时间线经':'证据层')))+'</span></div>'+
      '<div class="big">'+c[t]+'</div><div class="desc">'+DESC[t]+'</div>'+
      '<div class="bar" style="background:'+TOP_COLOR[t]+';width:'+Math.max(12,c[t]/Math.max(...typeOrder.map(x=>c[x]||0))*100)+'%"></div>'+
    '</div>';
  }).join('');
  $('stage').innerHTML='<div class="stage-hd"><div><div class="t">总纲 · 八大体系</div></div></div>'+
    '<div class="ov-grid">'+cards+'</div>'+
    '<div class="note-box" style="margin:0 18px 18px"><b>关系总量</b> '+EDGES.length+
    ' 条：真实字段 '+EDGES.filter(e=>e.confidence==='real').length+' 条，弱关联 '+weakCount+
    ' 条（虚线，关键词推断，待人工复核）。<b>诚实边界</b>：药材 '+allHerb+' 味中 '+verifiedHerb+' 味已溯源（《神农本草经》原文机器抽取+异名对账）、'+waitHerb+' 味待考；'+
    '经典方剂 '+classicFormula+' 首与食补 '+dietFormula+' 首已结构分离（食补含原料 '+dietIngredient+' 条、经典方含药 '+formulaHerb+' 条，互不混算）。食补非方剂、非诊疗，教材证型不作确诊依据。</div>';
}

// 第77步：全局关系图——8类节点环形排布，类间真实边聚合成连线（粗细=数量），点节点进该类体系
function renderAtlas(){
  const tc={};NODES.forEach(n=>tc[n.type]=(tc[n.type]||0)+1);
  const types=typeOrder.filter(t=>tc[t]);
  // 统计类间边
  const pair={};
  EDGES.forEach(e=>{
    const a=byId[e.from],b=byId[e.to];if(!a||!b)return;
    if(a.type===b.type)return;
    const k=[a.type,b.type].sort().join('|');
    pair[k]=(pair[k]||0)+1;
  });
  const W=980,H=680,cx=W/2,cy=H/2,R=232;
  const pos={};types.forEach((t,i)=>{
    const a=-Math.PI/2+i*2*Math.PI/types.length;
    pos[t]={x:cx+R*Math.cos(a),y:cy+R*Math.sin(a),a:a};
  });
  let s='<svg class="atlas-svg" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="xMidYMid meet">';
  // 类间连线（粗细按数量，去重画一次）
  const drawn={};
  Object.keys(pair).forEach(k=>{
    const [t1,t2]=k.split('|');if(!pos[t1]||!pos[t2])return;
    const cnt=pair[k];if(drawn[k])return;drawn[k]=1;
    const p1=pos[t1],p2=pos[t2];
    const w=Math.max(1,Math.min(9,Math.sqrt(cnt)/3));
    s+='<line x1="'+p1.x.toFixed(1)+'" y1="'+p1.y.toFixed(1)+'" x2="'+p2.x.toFixed(1)+'" y2="'+p2.y.toFixed(1)+
       '" stroke="#c9c4b8" stroke-width="'+w.toFixed(1)+'" stroke-opacity="'+(.28+Math.min(.5,cnt/2000)).toFixed(2)+'"/>';
    // 连线中点标数量胶囊
    const mx=(p1.x+p2.x)/2,my=(p1.y+p2.y)/2;
    s+='<g><rect x="'+(mx-20)+'" y="'+(my-9)+'" width="40" height="18" rx="9" fill="#fff" stroke="#e6e4de"/>'+
       '<text x="'+mx+'" y="'+(my+4)+'" text-anchor="middle" style="font-size:10px;fill:#7a7686">'+cnt+'</text></g>';
  });
  // 中心
  s+='<g><circle cx="'+cx+'" cy="'+cy+'" r="66" fill="#faf9fc" stroke="#d8d3c6" stroke-width="1.5"/>'+
     '<text x="'+cx+'" y="'+(cy-8)+'" text-anchor="middle" style="font-size:13px;font-weight:650;fill:#4a4270">全库</text>'+
     '<text x="'+cx+'" y="'+(cy+14)+'" text-anchor="middle" style="font-size:19px;font-weight:700;fill:#1c1c2e">'+NODES.length+'</text>'+
     '<text x="'+cx+'" y="'+(cy+32)+'" text-anchor="middle" style="font-size:10.5px;fill:#8b8b98">节点 · '+EDGES.length+' 关系</text></g>';
  // 类型节点
  types.forEach(t=>{
    const p=pos[t],col=TOP_COLOR[t]||COLOR[t];
    s+='<g class="atlas-node" onclick="goType(\''+t+'\')" style="cursor:pointer">'+
       '<circle cx="'+p.x.toFixed(1)+'" cy="'+p.y.toFixed(1)+'" r="42" fill="'+col+'" fill-opacity=".14" stroke="'+col+'" stroke-width="2"/>'+
       '<text x="'+p.x.toFixed(1)+'" y="'+(p.y-2).toFixed(1)+'" text-anchor="middle" style="font-size:20px;font-weight:700;fill:'+col+'">'+tc[t]+'</text>'+
       '<text x="'+p.x.toFixed(1)+'" y="'+(p.y+16).toFixed(1)+'" text-anchor="middle" style="font-size:12px;font-weight:600;fill:#4a4270">'+TC[t]+'</text></g>';
  });
  s+='</svg>';
  const topPairs=Object.keys(pair).sort((a,b)=>pair[b]-pair[a]).slice(0,5)
    .map(k=>{const [a,b]=k.split('|');return TC[a]+'↔'+TC[b]+' '+pair[k]}).join('、');
  $('stage').innerHTML='<div class="stage-hd"><div><div class="t">全局关系图 · 主干概览</div>'+
    '<div class="d">八类节点环形排布；连线粗细=两类之间的真实关系数，中点标数量。点任一节点进入该类体系。这是聚合视图，具体关系点开节点看。</div></div>'+
    '<button class="btn" onclick="goOverview()">返回总纲</button></div>'+
    '<div class="atlas-wrap">'+s+'</div>'+
    '<div class="note-box" style="margin:0 18px 18px"><b>关系最多的类间通路：</b>'+esc(topPairs)+
    '。同类节点之间没有虚构连线；这里只画跨类的真实关系。</div>';
}

function groupOf(n,t){
  if(t==='book'){
    // 第12步：双轴。era=年代段（按year数值分段），school=学科（伤寒/金匮/本草…聚在一起）
    if(bookAxis==='school')return n.school||'未分类';
    return n.era_band||'年代未详';
  }
  if(t==='formula'){
    // 第8步：食疗方已独立为 diet 类型，这里只剩经典方
    if(n.layer==='文献方')return '文献方';
    if(n.layer==='温病经典')return '温病经典方';
    if(n.layer==='经典经方')return '经典经方（伤寒/金匮）';
    const c=n.category||'未归类';
    // "XX篇"是书的篇章分类，不是病名——单列一组，避免 74 簇碎成渣
    if(/篇|举例|序/.test(c))return '篇章类（原书分类）';
    return c;
  }
  if(t==='diet'){
    // 第8步：食补按来源库分组（药酒/汤疗/粥疗），并统一标注非诊疗边界
    return (n.source||'民间经验')+'（非诊疗）';
  }
  if(t==='herb')return n.kind||'未分类';
  if(t==='syndrome')return (n.domain||'未归类').split('·')[0];
  if(t==='entry')return n.entry_type||'条目';
  if(t==='therapy')return parseInt(n.id.slice(3))<=8?'治则八法':'辨证与其他';
  return '其他';
}
// ===== 通用缩放平移 =====
function zoomControls(){
  return '<div class="zoomctl"><button title="放大" onclick="zoomApi&&zoomApi.in()">＋</button>'+
    '<button title="缩小" onclick="zoomApi&&zoomApi.out()">－</button>'+
    '<button class="zr" title="复位" onclick="zoomApi&&zoomApi.reset()">复位</button></div>'+
    '<div class="ztip">滚轮缩放 · 按住空白处拖拽移动 · 点节点下钻</div>';
}
function setupZoom(svg,contentR){
  const g=svg.querySelector('#viewport');if(!g)return;
  const vb0=svg.viewBox.baseVal;
  svg.style.aspectRatio=vb0.width+' / '+vb0.height;
  let v={k:1,tx:0,ty:0}, home={k:1,tx:0,ty:0};
  function apply(){g.setAttribute('transform','translate('+v.tx+','+v.ty+') scale('+v.k+')')}
  function toSvg(e){const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;return p.matrixTransform(svg.getScreenCTM().inverse())}
  function zoomAt(px,py,f){
    const nk=Math.max(.45,Math.min(9,v.k*f));
    v.tx=px-(px-v.tx)*(nk/v.k);v.ty=py-(py-v.ty)*(nk/v.k);v.k=nk;apply();
  }
  const vb=svg.viewBox.baseVal;
  // 按内容半径自动 fit：初始就把图放大到占满视图
  if(contentR){
    const k=Math.min((vb.width*.88)/(2*contentR),(vb.height*.86)/(2*contentR),3.2);
    home={k:k,tx:vb.width/2-vb.width/2*k,ty:vb.height/2-vb.height/2*k};
    v=Object.assign({},home);
  }
  zoomApi={
    in(){zoomAt(vb.width/2,vb.height/2,1.25)},
    out(){zoomAt(vb.width/2,vb.height/2,.8)},
    reset(){v=Object.assign({},home);apply()},
    focus(x,y){v.k=home.k*1.5;v.tx=vb.width/2-x*v.k;v.ty=vb.height/2-y*v.k;apply()}
  };
  apply();
  svg.addEventListener('wheel',e=>{e.preventDefault();const p=toSvg(e);zoomAt(p.x,p.y,e.deltaY<0?1.16:1/1.16)},{passive:false});
  let drag=null;
  svg.addEventListener('mousedown',e=>{
    if(e.target.closest('.node'))return;
    drag={x:e.clientX,y:e.clientY,tx:v.tx,ty:v.ty};svg.classList.add('dragging');
  });
  window.addEventListener('mousemove',e=>{
    if(!drag)return;
    const ctm=svg.getScreenCTM();if(!ctm)return;
    v.tx=drag.tx+(e.clientX-drag.x)/ctm.a;
    v.ty=drag.ty+(e.clientY-drag.y)/ctm.d;apply();
  });
  window.addEventListener('mouseup',()=>{if(drag){drag=null;svg.classList.remove('dragging')}});
  // 第77步：移动端触控——单指拖动 + 双指捏合缩放
  let pts=new Map(), pinch=null;
  svg.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pts.size===1&&!e.target.closest('.node'))drag={x:e.clientX,y:e.clientY,tx:v.tx,ty:v.ty};
    if(pts.size===2){drag=null;const a=[...pts.values()];pinch={d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y),k:v.k};}});
  svg.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'||!pts.has(e.pointerId))return;
    pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pts.size===2&&pinch){const a=[...pts.values()];const d=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);
      v.k=Math.max(.45,Math.min(6,pinch.k*(d/pinch.d)));apply();}
    else if(pts.size===1&&drag){const ctm=svg.getScreenCTM();if(!ctm)return;v.tx=drag.tx+(e.clientX-drag.x)/ctm.a;v.ty=drag.ty+(e.clientY-drag.y)/ctm.d;apply();}},{passive:true});
  const endPtr=e=>{pts.delete(e.pointerId);if(pts.size<2)pinch=null;if(pts.size===0)drag=null;};
  svg.addEventListener('pointerup',endPtr);svg.addEventListener('pointercancel',endPtr);
}
function radialLabel(x,y,r,a,name,sm){
  const out=r+7, ax=Math.cos(a-Math.PI/2), ay=Math.sin(a-Math.PI/2);
  const lx=x+out*ax, ly=y+out*ay+3;
  const anchor=ax>.3?'start':(ax<-.3?'end':'middle');
  return '<text x="'+lx+'" y="'+ly+'" text-anchor="'+anchor+'" class="nlbl'+(sm?' sm':'')+'">'+esc(name)+'</text>';
}

function renderType(t){
  const list=(byType[t]||[]).slice();
  const groups={};list.forEach(n=>{const g=groupOf(n,t);(groups[g]||(groups[g]=[])).push(n)});
  // 第12步：著作双轴的固定分组顺序
  const ERA_ORDER=['先秦','两汉','魏晋南北朝','隋唐','北宋','南宋','金元','明','清','近代','现代','海外医家'];
  const SCHOOL_ORDER=['内经学','难经学','伤寒学','金匮学','温病疫病','本草学','方剂学','诊断学','针灸学','妇儿科学','名家全书','医论医案综合'];
  const gkeys=Object.keys(groups).sort((a,b)=>{
    if(t==='book'){
      const ord=bookAxis==='school'?SCHOOL_ORDER:ERA_ORDER;
      const ia=ord.indexOf(a),ib=ord.indexOf(b);
      if(ia>=0&&ib>=0)return ia-ib;
      if(ia>=0)return -1;
      if(ib>=0)return 1;
      return a.localeCompare(b,'zh');
    }
    // 经典经方/温病/文献按固定顺序置顶，其余按数量排（第8步：食疗已独立，不在此列）
    const ord=t==='diet'
      ? ['药酒库（非诊疗）','汤疗库（非诊疗）','粥疗库（非诊疗）']
      : ['经典经方（伤寒/金匮）','温病经典方','文献方'];
    const ia=ord.indexOf(a),ib=ord.indexOf(b);
    if(ia>=0&&ib>=0)return ia-ib;
    if(ia>=0)return -1;
    if(ib>=0)return 1;
    return groups[b].length-groups[a].length;
  });
  const attrName=t==='book'?(bookAxis==='school'?'学科':'年代'):({formula:'支线/病类/篇章',diet:'来源库（非诊疗）',herb:'药/食',syndrome:'八纲/病位',entry:'条目类型',therapy:'法/辨证'}[t]||'属性');
  // 卡片墙：每个节点一张卡，名称直接可读，不再挤环形标签
  let html='';
  gkeys.forEach(g=>{
    // 第12步：著作组内按成书年排序，不按度数（度数与年代无关）
    const arr=groups[g].sort((a,b)=>t==='book'
      ? ((a.year||9999)-(b.year||9999) || a.name.localeCompare(b.name,'zh'))
      : ((adj[b.id]||[]).length-(adj[a.id]||[]).length));
    html+='<div class="wall-group"><div class="wall-gh">'+dot(t)+'<b>'+esc(g)+'</b><span class="wall-gn">'+arr.length+'</span></div><div class="wall-cards">';
    arr.forEach(n=>{
      const deg=(adj[n.id]||[]).length;
      let extra='';
      if(t==='herb'){
        // 第8步：卡片角标只数经典方，不把食补原料边算进来（药就是药）
        const fs=(adj[n.id]||[]).filter(p=>p.edge.type==='formula_herb').length;
        const ds=(adj[n.id]||[]).filter(p=>p.edge.type==='diet_ingredient').length;
        extra='<span class="wc-meta">入 '+fs+' 方</span>'+(ds?'<span class="wc-meta diet-tag">食补原料 '+ds+'</span>':'');
      }else if(t==='diet'){
        const ing=(adj[n.id]||[]).filter(p=>p.edge.type==='diet_ingredient').length;
        extra='<span class="wc-meta">原料 '+ing+' 味 · 非诊疗</span>';
      }else if(t==='formula'){
        if(n.layer==='文献方')extra='<span class="wc-meta">文献方</span>';
        else if(n.layer==='温病经典')extra='<span class="wc-meta">温病经典</span>';
        else if(n.layer==='经典经方')extra='<span class="wc-meta">经典经方</span>';
        else if(g==='篇章类（原书分类）')extra='<span class="wc-meta">'+esc(short(n.category||'',8))+'</span>';
      }else if(t==='entry'){
        extra='<span class="wc-meta">'+(n.evidence||[]).length+' 依据</span>';
      }else if(t==='book'){
        // 第9步：著作显示收录的方/药数；第12步：卡片带约年
        const bc=(adj[n.id]||[]).filter(p=>p.edge.type==='book_content').length;
        const eb=(adj[n.id]||[]).filter(p=>p.edge.type==='entry_book').length;
        const yr=n.year?(n.year<0?'公元前'+(-n.year):'约'+n.year):'';
        extra=(yr?'<span class="wc-meta">'+yr+'</span>':'')+(n.content_pending
          ? '<span class="wc-meta pending-tag">内容待补</span>'
          : '<span class="wc-meta">'+eb+' 条正文</span>');
      }
      // 第13步：卡片名被 ellipsis 截断，鼠标悬浮显示完整名称，方便选择
      // 第45步：卡片左侧 3px 分类色细边框，替代原被隐藏的 wc-dot（弱化但可见）
      const fullName=esc(T(n.name));
      html+='<div class="wall-card" style="--wc:'+COLOR[t]+'" title="'+fullName+'" onclick="goNode(\''+n.id+'\')">'+
        '<span class="wc-dot" style="background:'+COLOR[t]+'"></span>'+
        '<span class="wc-name" title="'+fullName+'">'+fullName+'</span>'+extra+
        '<span class="wc-deg" title="关系数">'+deg+'</span></div>';
    });
    html+='</div></div>';
  });
  const degSorted=list.slice().sort((a,b)=>(adj[b.id]||[]).length-(adj[a.id]||[]).length).slice(0,6);
  let extraNote='';
  if(t==='herb'){
    extraNote='<div class="wait" style="margin-top:12px"><b>为什么不按寒热分？</b><br>本库 '+allHerb+' 味药中 '+verifiedHerb+' 味已按《神农本草经》原文溯源填性味/功效，另 '+waitHerb+' 味的性味、归经、功效、剂量仍标<b>待考</b>——没有可溯源数据就不编。按寒热/功能分类需要《中国药典》或教材作依据，谁填谁附出处，填一条改一条。现在能诚实给出的只有：药/食分类、已溯源部分，以及这味药真实出现在几首经典方里（点卡片看全部关联；第8步起食补原料边已从药材主链路移除，不再跳粥酒）。</div>';
  }
  const typeNote=(t==='formula')?' · 仅经典方 '+classicFormula+' 首；食疗 '+dietFormula+' 首已独立为「食补」支线，非方剂、非诊疗'
    :(t==='herb'?' · 点药材只看经典方配方，不再跳到粥/酒等食补原料'
    :(t==='diet'?' · 食补按来源库分组，非方剂、非诊疗；顺原料药可点到经典方，反向不可':''));
  // 第45步：把分类色挂到 stage 上，供 CSS 的 --sc 使用（标题竖条/当前页签/顶边）
  $('stage').style.setProperty('--sc', COLOR[t]);
  $('stage').innerHTML='<div class="stage-hd"><div><div class="t">'+TC[t]+'体系 · '+list.length+' 节点 · '+gkeys.length+' 簇</div>'+
    '<div class="d">'+(DESC[t]||'')+' · 按'+attrName+'分簇 · 名称直接可读，点卡片看周边关系'+typeNote+'</div></div>'+
    (t==='book'?'<div class="axis-switch"><span class="ax-lb">排列</span>'+
      '<button class="ax-btn'+(bookAxis==='era'?' on':'')+'" onclick="setBookAxis(\'era\')">按年代</button>'+
      '<button class="ax-btn'+(bookAxis==='school'?' on':'')+'" onclick="setBookAxis(\'school\')">按学科</button></div>':'')+
    '<button class="btn" onclick="goOverview()">返回总纲</button></div>'+
    stageNav(t)+
    '<div class="wall-filter"><input id="wallQ" type="text" placeholder="筛选本类名称或别名…" oninput="filterWall()" autocomplete="off"><span id="wallQn" class="wall-qn"></span></div>'+
    '<div class="wall">'+html+'</div>'+
    '<div class="note-box" style="margin:0 18px 18px"><b>关系最多：'+degSorted.map(x=>esc(T(x.name))+'('+(adj[x.id]||[]).length+')').join('、')+
    '</b><br>同类节点之间没有虚构连线；它们的关系在跨类边上（点卡片看周边）。'+extraNote+'</div>';
}

// 第77步：类型页卡片墙前端筛选（名称/别名/title 属性），不动数据、不动渲染逻辑
function filterWall(){
  const q=($('wallQ')&&$('wallQ').value||'').trim().toLowerCase();
  const wall=document.querySelector('.wall');if(!wall)return;
  let shown=0,total=0;
  wall.querySelectorAll('.wall-group').forEach(g=>{
    let gs=0;
    g.querySelectorAll('.wall-card').forEach(c=>{
      total++;
      const hay=((c.getAttribute('title')||'')+' '+(c.textContent||'')).toLowerCase();
      const ok=!q||hay.indexOf(q)>=0;
      c.classList.toggle('hide',!ok);
      if(ok){gs++;shown++}
    });
    g.classList.toggle('hide',gs===0);
  });
  const n=$('wallQn');if(n)n.textContent=q?('命中 '+shown+' / '+total):'';
}

// ===== 第66步：周边关系——可下钻的关系图（用户确认的形态）=====
// 用户反馈：卡片列表"根本体现不了关系"；要的是图——中心一个节点，
// 四周用线连着关系，点哪个哪个变新中心、连线整圈重画。
// 布局：书名在中心上方（竖向连线标"属于"）；前后篇左右；概念/方剂/药材在下方分组。
// 语义节点翻页显示，避免"目"(900+关系)这类节点一次画爆。
let egoPage={};
let egoZoom=null;
function egoTurn(id,gk,delta,maxPage){
  egoPage[id]=egoPage[id]||{};
  const p=Math.max(0,Math.min((maxPage-1),(egoPage[id][gk]||0)+delta));
  egoPage[id][gk]=p;renderEgo(id);
}
// ── 排版工具：按文字实际宽度估算（中文 1em、拉丁/数字 0.56em）──
function egoTextW(s,fs){let w=0;for(const ch of String(s||'')){w+=/[\u2e80-\u9fff\u3000-\u303f\uff00-\uffef]/.test(ch)?fs:(ch===' '?fs*0.34:fs*0.56);}return w;}
// 第68步：颜色浅化/加深（hex→rgb→mix）
function egoTint(hex,f){let h=hex.replace('#','');if(h.length===3)h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2];
  const r=parseInt(h.substr(0,2),16),g=parseInt(h.substr(2,2),16),b=parseInt(h.substr(4,2),16);
  return'rgb('+Math.round(r+(255-r)*f)+','+Math.round(g+(255-g)*f)+','+Math.round(b+(255-b)*f)+')';}
function egoShade(hex,f){let h=hex.replace('#','');if(h.length===3)h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2];
  const r=parseInt(h.substr(0,2),16),g=parseInt(h.substr(2,2),16),b=parseInt(h.substr(4,2),16);
  return'rgb('+Math.round(r*(1-f))+','+Math.round(g*(1-f))+','+Math.round(b*(1-f))+')';}
// 第68步：叶子——白底/浅色底 + 主色点 + 文字（带 letter-spacing 更舒朗）；opts.tint=true 时浅底
function egoLeaf(x,y,name,color,id,opts){
  opts=opts||{};
  const fs=opts.fs||13.5,pad=14,dotR=3.5,dotGap=11;
  const label=opts.label||name;
  const subW=opts.sub?egoTextW(opts.sub,11)+16:0;
  const w=Math.max(opts.minw||58,egoTextW(label,fs)+pad+dotR*2+dotGap+pad+subW);
  const h=opts.h||34;
  const gx=x-w/2, gy=y-h/2;
  const fill=opts.tint?egoTint(color,0.94):'#fff';
  const stroke=opts.stroke||(opts.tint?color:'#e3e0d8');
  const sw=opts.strokeW||1;
  const so=opts.tint?'.32':'1';
  let s='<g class="n" style="cursor:pointer" onclick="goNode(\''+id+'\')">';
  s+='<rect class="egbox" x="'+gx+'" y="'+gy+'" width="'+w+'" height="'+h+'" rx="9" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'" stroke-opacity="'+so+'"/>';
  s+='<circle cx="'+(gx+pad+dotR)+'" cy="'+y+'" r="'+dotR+'" fill="'+color+'"/>';
  s+='<text x="'+(gx+pad+dotR*2+dotGap)+'" y="'+(y+fs*0.35)+'" style="font-size:'+fs+'px;fill:#23232b;letter-spacing:.3px">'+esc(label)+'</text>';
  if(opts.sub)s+='<text x="'+(gx+w-pad)+'" y="'+(y+fs*0.35)+'" text-anchor="end" style="font-size:11px;fill:#8b8b98;letter-spacing:.2px">'+esc(opts.sub)+'</text>';
  s+='</g>';
  return {svg:s,w:w,h:h,x:x,y:y};
}
// 第68步：组头——浅底胶囊，色点在左侧内边缘（不压字），文字居中偏右让位
function egoGrpHead(x,y,text,color,w){
  const fs=12.5,pad=14,dotGap=10;
  const W=w||(egoTextW(text,fs)+pad*2+dotGap);
  const fill=egoTint(color,0.92);
  const gx=x-W/2;
  const s='<g><rect x="'+gx+'" y="'+(y-13.5)+'" width="'+W+'" height="27" rx="13.5" fill="'+fill+'" stroke="'+color+'" stroke-width="1" stroke-opacity=".3"/>'+
    '<circle cx="'+(gx+12)+'" cy="'+y+'" r="3.5" fill="'+color+'"/>'+
    '<text x="'+(gx+12+dotGap+ (W-12-dotGap)/2 )+'" y="'+(y+fs*0.35)+'" text-anchor="middle" style="font-size:'+fs+'px;font-weight:650;fill:'+egoShade(color,0.15)+';letter-spacing:.2px">'+esc(text)+'</text></g>';
  return {svg:s,w:W,h:27,x:x,y:y};
}
// 第68步：中心卡——主色浅底 + 主色粗描边 + 名称加宽字距 + 副行（副行用主色系加深）
function egoCenter(x,y,name,sub,color){
  const fs=18,pad=20;
  const w=Math.max(210,Math.max(egoTextW(name,fs),egoTextW(sub||'',11.5))+pad*2+18);
  const h=sub?70:56;
  const gx=x-w/2,gy=y-h/2;
  const fill=egoTint(color,0.93);
  let s='<g class="n">';
  s+='<rect class="egbox" x="'+gx+'" y="'+gy+'" width="'+w+'" height="'+h+'" rx="16" fill="'+fill+'" stroke="'+color+'" stroke-width="2"/>';
  s+='<circle cx="'+(gx+pad+5)+'" cy="'+(gy+(sub?30:28))+'" r="5" fill="'+color+'"/>';
  s+='<text x="'+(gx+pad+18)+'" y="'+(gy+(sub?35:35))+'" style="font-size:'+fs+'px;font-weight:680;fill:#191921;letter-spacing:.4px">'+esc(name)+'</text>';
  if(sub)s+='<text x="'+(gx+pad)+'" y="'+(gy+h-18)+'" style="font-size:11.5px;fill:'+egoShade(color,0.12)+';letter-spacing:.2px">'+esc(sub)+'</text>';
  s+='</g>';
  return {svg:s,w:w,h:h,x:x,y:y};
}
// 第68步：关系胶囊——白底 + 浅灰描边 + 文字加宽字距
function egoCap(x,y,text){
  const fs=10.5,pad=9;
  const W=egoTextW(text,fs)+pad*2,H=19;
  const s='<g><rect x="'+(x-W/2)+'" y="'+(y-H/2)+'" width="'+W+'" height="'+H+'" rx="9.5" fill="#fff" stroke="#e6e4de" stroke-width="1"/>'+
    '<text x="'+x+'" y="'+(y+fs*0.35)+'" text-anchor="middle" style="font-size:'+fs+'px;fill:#7a7686;letter-spacing:.2px">'+esc(text)+'</text></g>';
  return {svg:s,w:W,h:H,x:x,y:y};
}
// 第72步：关系语义——把每条边类型翻成大白话，回答"到底是什么关系"
function egoRelLabel(gk,ntype){
  const M={
    book:'归属',prev:'承接',next:'承接',
    in:'文献支撑',cc:'相互关联',
    fm:'应用传导',hb:'物质组成',sy:'证候对应',th:'治法对应',
    rel:'关联',entry:'关联'
  };
  if(gk&&gk.indexOf('cp-')===0)return '内容细分';
  return M[gk]||'关联';
}
// 第72步：关系箭头胶囊——带主色的关系标签，压在指向大框的箭头上
function egoRelCap(x,y,text,color){
  const fs=10.5,pad=10;
  const W=egoTextW(text,fs)+pad*2,H=20;
  const s='<g><rect x="'+(x-W/2)+'" y="'+(y-H/2)+'" width="'+W+'" height="'+H+'" rx="10" fill="'+egoTint(color,0.9)+'" stroke="'+color+'" stroke-width="1" stroke-opacity=".5"/>'+
    '<text x="'+x+'" y="'+(y+fs*0.35)+'" text-anchor="middle" style="font-size:'+fs+'px;font-weight:600;fill:'+egoShade(color,0.18)+'">'+esc(text)+'</text></g>';
  return {svg:s,w:W,h:H};
}
// 第72步：分组大框——浅主色底+主色虚线描边，把该组所有小框框进来
function egoGroupFrame(x,y,w,h,color,title,sub){
  const gx=x-w/2;
  let s='<g><rect x="'+gx+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="18" fill="'+egoTint(color,0.95)+'" stroke="'+color+'" stroke-width="1.5" stroke-opacity=".4" stroke-dasharray="6 4"/>';
  s+='<text x="'+(gx+18)+'" y="'+(y+23)+'" style="font-size:12.5px;font-weight:650;fill:'+egoShade(color,0.15)+'">'+esc(title)+'</text>';
  if(sub)s+='<text x="'+(gx+w-18)+'" y="'+(y+23)+'" text-anchor="end" style="font-size:10.5px;fill:#8b8b98">'+esc(sub)+'</text>';
  s+='</g>';
  return {svg:s,x:x,y:y,w:w,h:h};
}
// 横线：x1/x2 自动排序；arrow='L' 箭头在左端、'R' 在右端；arrow='' 无箭头（叶子连线用）
function egoEdgeH(x1,x2,y,gap,arrow){
  const a=Math.min(x1,x2),b=Math.max(x1,x2),m=(a+b)/2;
  const mark=(arrow==='L'?' marker-start="url(#egah)"':arrow==='R'?' marker-end="url(#egah)"':'');
  let s='';
  if(gap>0){
    s+='<line class="egedge" x1="'+a+'" y1="'+y+'" x2="'+(m-gap/2)+'" y2="'+y+'"/>';
    s+='<line class="egedge" x1="'+(m+gap/2)+'" y1="'+y+'" x2="'+b+'" y2="'+y+'"'+mark+'/>';
  }else s+='<line class="egedge" x1="'+a+'" y1="'+y+'" x2="'+b+'" y2="'+y+'"'+mark+'/>';
  return s;
}
// 竖线：y1/y2 自动排序；arrow='T' 箭头在上端、'B' 在下端；arrow='' 无箭头
function egoEdgeV(y1,y2,x,gap,arrow){
  const a=Math.min(y1,y2),b=Math.max(y1,y2),m=(a+b)/2;
  const mark=(arrow==='T'?' marker-start="url(#egah)"':arrow==='B'?' marker-end="url(#egah)"':'');
  let s='';
  if(gap>0){
    s+='<line class="egedge" x1="'+x+'" y1="'+a+'" x2="'+x+'" y2="'+(m-gap/2)+'"/>';
    s+='<line class="egedge" x1="'+x+'" y1="'+(m+gap/2)+'" x2="'+x+'" y2="'+b+'"'+mark+'/>';
  }else s+='<line class="egedge" x1="'+x+'" y1="'+a+'" x2="'+x+'" y2="'+b+'"'+mark+'/>';
  return s;
}
// 第69步：叶子连线——无箭头的简单横线（语义：从组干伸出到叶子，不需要方向）
function egoLeafEdge(stemX,leafX,y){
  return '<line class="egedge" x1="'+stemX+'" y1="'+y+'" x2="'+leafX+'" y2="'+y+'"/>';
}
function renderEgoGraph(n){
  const id=n.id, peers=adj[id]||[];
  const uniq=a=>Array.from(new Set(a));
  const pick=(types,dir,ptype)=>uniq(peers.filter(p=>{
    const q=byId[p.peer];
    return q&&types.indexOf(p.edge.type)>=0&&(!dir||p.dir===dir)&&(!ptype||q.type===ptype);
  }).map(p=>p.peer));
  const book=pick(['entry_book'],'out');
  const prev=pick(['entry_prev'],'out'), next=pick(['entry_next'],'out');
  let groups=[];
  if(n.type==='entry'){
    const cps=pick(['entry_concept'],null,'concept');
    const cpGroups={};
    // pick 返回的是 id 字符串，group 必须回 byId 取，否则全部落进"其他"（第67步修）
    cps.forEach(cid=>{const q=byId[cid];if(!q)return;const g=q.group||'其他';(cpGroups[g]||(cpGroups[g]=[])).push(cid)});
    CG_ORDER.forEach(g=>{if(cpGroups[g]&&cpGroups[g].length)groups.push({k:'cp-'+g,name:g,items:cpGroups[g],color:CG_COLOR[g]||'#805ad5'})});
    Object.keys(cpGroups).forEach(g=>{if(CG_ORDER.indexOf(g)<0&&cpGroups[g].length)groups.push({k:'cp-'+g,name:g,items:cpGroups[g],color:'#805ad5'})});
    const fm=uniq([...pick(['entry_formula'],null,'formula'),...pick(['formula_book'],null,'formula')]);
    if(fm.length)groups.push({k:'fm',name:'本篇方剂',items:fm,color:COLOR.formula});
    const hb=pick(['entry_herb'],null,'herb');
    if(hb.length)groups.push({k:'hb',name:'本篇药材',items:hb,color:COLOR.herb});
    const sy=pick(['entry_syndrome']);if(sy.length)groups.push({k:'sy',name:'关联证候',items:sy,color:COLOR.syndrome});
    const th=pick(['entry_therapy']);if(th.length)groups.push({k:'th',name:'关联治法',items:th,color:COLOR.therapy});
  }else if(n.type==='concept'){
    const ins=uniq(peers.filter(p=>p.edge.type==='entry_concept'&&p.dir==='in'&&byId[p.peer]).map(p=>p.peer));
    if(ins.length)groups.push({k:'in',name:'提到它的条目',items:ins,color:COLOR.entry});
    // 文中固定搭配：带关系词（气通于 / 开窍于…），单独成组
    const ccRaw=peers.filter(p=>p.edge.type==='concept_concept'&&byId[p.peer]);
    if(ccRaw.length){
      const ccMap={};   // peerId -> {label,cnt}
      ccRaw.forEach(p=>{
        const lbl=p.edge.label||'关联';
        const other=p.dir==='in'?p.edge.from:p.edge.to;
        if(!byId[other])return;
        const prev=ccMap[other];
        ccMap[other]={label:lbl,cnt:prev?(prev.cnt+1):1};
      });
      const ccList=Object.keys(ccMap);
      groups.push({k:'cc',name:'文中固定搭配',items:ccList,labels:ccMap,color:COLOR.concept});
    }
  }else{
    const fm=pick(['formula_book','formula_herb','entry_formula','therapy_formula']);
    if(fm.length)groups.push({k:'rel',name:'相关节点',items:fm,color:COLOR.formula});
    const es=pick(['entry_formula','entry_herb','book_content','entry_book']);
    if(es.length)groups.push({k:'entry',name:'相关条目/著作',items:es,color:COLOR.entry});
  }
  const PER=(n.type==='concept')?16:6;
  // 计算每组当前页
  groups.forEach(g=>{
    const page=egoPage[id]&&egoPage[id][g.k]?egoPage[id][g.k]:0;
    const maxPage=Math.max(1,Math.ceil(g.items.length/PER));
    g.shown=g.items.slice(page*PER,(page+1)*PER);
    g.page=page;g.maxPage=maxPage;
  });
  const G=[]; const B={minX:1e9,minY:1e9,maxX:-1e9,maxY:-1e9};
  const track=(x,y,w,h)=>{B.minX=Math.min(B.minX,x-w/2);B.maxX=Math.max(B.maxX,x+w/2);B.minY=Math.min(B.minY,y-h/2);B.maxY=Math.max(B.maxY,y+h/2);};
  const cx=0, cy=0;
  const cColor=COLOR[n.type]||'#0f7b8a';
  // 概念节点没有 inCount 字段，实时统计有多少条目提到它
  let inCount=0;
  if(n.type==='concept'){
    inCount=(adj[id]||[]).filter(p=>p.edge.type==='entry_concept'&&p.dir==='in'&&byId[p.peer]).length;
  }
  const sub=(n.type==='concept')?((n.group||'未分类')+' · 全库 '+inCount+' 篇提到'):'';
  const cc=egoCenter(cx,cy,T(n.name),sub,cColor);
  G.push(cc.svg); track(cc.x,cc.y,cc.w,cc.h);
  const CTOP=cy-cc.h/2, CBOT=cy+cc.h/2;

  // 第70步：上方对称横带——书名居中，前后篇分列左右（无连线，纯对称）
  if(book.length&&byId[book[0]]||prev.length||next.length){
    const by=CTOP-72;
    let bookW=0;
    // 书名居中
    if(book.length&&byId[book[0]]){
      const b=byId[book[0]];
      const bl=egoLeaf(cx,by,T(b.name),'#2b6cb0',b.id,{h:34,fs:13.5,tint:true});
      G.push(bl.svg); track(cx,by,bl.w,34);
      bookW=bl.w;
      G.push(egoCap(cx,(by+17+CTOP)/2,'属于').svg); // 第77步：修历史bug，原推对象被 join 成 [object Object]
      G.push(egoEdgeV(CTOP,by+17,cx,29,'T'));
    }
    // 前后篇：对称分布在书名左右（无书名时以 90 为基准宽）
    const symY=by;
    const centerHalf=bookW/2||90;
    if(prev.length&&byId[prev[0]]){
      const q=byId[prev[0]];
      const lw=egoTextW(T(q.name),13.5)+44;
      const lx=cx-centerHalf-60-lw/2;
      const l2=egoLeaf(lx,symY,T(q.name),COLOR.entry,prev[0],{h:36,fs:13.5});
      G.push(l2.svg); track(lx,symY,l2.w,36);
      G.push(egoCap(lx,symY+32,'承接').svg); // 第77步：承接关系胶囊，与说明一致
    }
    if(next.length&&byId[next[0]]){
      const q=byId[next[0]];
      const lw=egoTextW(T(q.name),13.5)+44;
      const rx=cx+centerHalf+60+lw/2;
      const l2=egoLeaf(rx,symY,T(q.name),COLOR.entry,next[0],{h:36,fs:13.5});
      G.push(l2.svg); track(rx,symY,l2.w,36);
      G.push(egoCap(rx,symY+32,'承接').svg); // 第77步：承接关系胶囊，与说明一致
    }
  }

  if(groups.length){
    // 第72步：每组一个大框（浅主色底+虚线描边）把小框全包进来，框间用带关系胶囊的箭头连接
    // 用户原话："一大类画一个大框，大框里面有现在这样的小框框，然后箭头指向大框，表明到底是什么关系"
    const VSTEP=44, GAP=56, PAD=18, HEADH=30, COLS=(n.type==='concept')?4:3;
    let boxTop=CBOT+58, anchorY=CBOT;   // anchorY：上一段箭头起点（中心底 or 上框底）
    groups.forEach(g=>{
      const isCC=(g.k==='cc');
      const items=g.shown;
      const leafSub=it=>{
        if(!isCC||!g.labels)return '';
        const m=g.labels[it];
        return m?m.label:'';
      };
      const leafW=it=>egoTextW(T(byId[it].name),13.5)+44+(leafSub(it)?egoTextW(leafSub(it),11)+16:0);
      const cols=[];
      const NC=Math.min(COLS,Math.max(1,items.length));
      for(let c=0;c<NC;c++)cols.push(items.filter((_,i)=>i%NC===c));
      const colW=cols.map(col=>col.length?Math.max.apply(null,col.map(leafW)):0);
      const innerW=colW.reduce((a,b)=>a+b,0)+Math.max(0,cols.filter(c=>c.length).length-1)*24;
      const maxRows=Math.max.apply(null,cols.map(c=>c.length));
      const more=g.items.length>g.shown.length?1:0;
      const fh=HEADH+maxRows*VSTEP+10+more*18+PAD;
      const fw=Math.max(160,innerW+PAD*2);
      const title=g.name+' · '+g.items.length+(isCC?' 组':' 项');
      const sub=(g.items.length>g.shown.length)?('列前 '+g.shown.length):'';
      const frame=egoGroupFrame(0,boxTop,fw,fh,g.color,title,sub);
      G.push(frame.svg); track(0,boxTop,fw,fh);
      // 箭头：从 anchorY 竖直指向本框顶（终点停在框顶外 6px，不扎进文字）；关系胶囊压在箭头上
      const rel=egoRelLabel(g.k,n.type);
      const capY=(anchorY+boxTop-8)/2;
      G.push(egoEdgeV(anchorY,boxTop-8,0,0,'B'));
      const cap=egoRelCap(0,capY,rel,g.color);
      G.push(cap.svg);
      // 框内叶子：按列竖排，全部在框内
      let lx=-innerW/2;
      cols.forEach((col,c)=>{
        if(!col.length){lx+=colW[c]+24;return;}
        col.forEach((it,k)=>{
          const y=boxTop+HEADH+16+k*VSTEP;
          const lf=egoLeaf(lx+colW[c]/2,y,T(byId[it].name),g.color,it,{fs:13.5,sub:leafSub(it)});
          G.push(lf.svg); track(lf.x,y,lf.w,34);
        });
        lx+=colW[c]+24;
      });
      if(more){
        const y=boxTop+HEADH+16+maxRows*VSTEP+8;
        G.push('<text x="'+(0)+'" y="'+y+'" text-anchor="middle" style="font-size:10.5px;fill:'+egoShade(g.color,0.15)+'">+ '+(g.items.length-g.shown.length)+' 项同类 · 见下方翻页</text>');
        track(0,y,180,18);
      }
      anchorY=boxTop+fh;
      boxTop=anchorY+GAP;
    });
  }else{
    G.push('<text x="0" y="'+(CBOT+60)+'" text-anchor="middle" style="font-size:12px;fill:#9a9aa6">此节点暂未抽出下游关系</text>');
  }
  // 第68步：翻页导航胶囊化，居中三行布局（上一批 / 页码 / 下一批）
  // 第72步：导航画在 B.maxY 之后，必须计入包围盒，否则底部文字被 viewBox 裁掉
  let navY=B.maxY+30, navBottom=B.maxY;
  groups.forEach(g=>{
    if(g.maxPage<=1)return;
    const total=g.page*PER+g.shown.length;
    let nav='';
    if(g.page>0)nav+='<text x="-110" y="'+navY+'" style="font-size:11px;fill:#0f7b8a;cursor:pointer;font-weight:600;letter-spacing:.2px" onclick="egoTurn(\''+id+'\',\''+g.k+'\',-1,'+g.maxPage+')">‹ 上一批</text>';
    nav+='<text x="0" y="'+navY+'" text-anchor="middle" style="font-size:11px;fill:#9a9aa6;letter-spacing:.2px">'+(g.page+1)+' / '+g.maxPage+' 页 · '+esc(g.name)+'</text>';
    if(g.page<g.maxPage-1)nav+='<text x="110" y="'+navY+'" style="font-size:11px;fill:#0f7b8a;cursor:pointer;font-weight:600;letter-spacing:.2px" onclick="egoTurn(\''+id+'\',\''+g.k+'\',1,'+g.maxPage+')">下一批 '+(g.items.length-total)+' 个 ›</text>';
    G.push(nav);
    navBottom=navY+6;  // 文字基线下的字形下沿
    navY+=22;
  });
  // 渲染（第72步：bottom 取 max(内容底, 导航底)，保证翻页文字不被裁）
  const pad=26, bottom=Math.max(B.maxY,navBottom);
  const vw=(B.maxX-B.minX)+pad*2, vh=(bottom-B.minY)+pad*2;
  const vb=[(B.minX+B.maxX)/2-vw/2,(B.minY+bottom)/2-vh/2,vw,vh];
  $('stage').style.setProperty('--sc',cColor);
  let h='<div class="stage-hd"><div><div class="t">'+esc(T(n.name))+' · 周边关系</div>'+
    '<div class="d">书名在上方、左右是同书前后篇、下方是本篇关系分组。点任意节点，它变成新中心，连线整圈重画。</div></div>'+
    '<div style="display:flex;gap:6px;flex-wrap:wrap">'+
    (n.type==='entry'?'<button class="btn" onclick="goRead(\''+id+'\')">读原文</button>':'')+
    '<button class="btn primary" onclick="goPrevNode()">← 上一步</button>'+
    '<button class="btn" onclick="goOverview()">↺ 回到起点</button></div></div>';
  h+='<div class="ego-wrap"><svg class="eggraph" viewBox="'+vb.map(v=>v.toFixed(1)).join(' ')+'" preserveAspectRatio="xMidYMid meet" role="img">';
  h+='<title>'+esc(T(n.name))+'的周边关系图</title>';
  h+='<defs><marker id="egah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'+
     '<path d="M1.5 1.5L8 5L1.5 8.5" fill="none" stroke="#b9b5aa" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>';
  h+='<g id="viewport">'+G.join('')+'</g>';
  h+='</svg>';
  h+='<div class="zoomctl"><button title="放大" onclick="egoZoom.in()">＋</button><button title="缩小" onclick="egoZoom.out()">－</button>'+
     '<button class="zr" title="复位" onclick="egoZoom.reset()">复位</button></div>';
  h+='<div class="ego-legend">'+CG_ORDER.map(g=>'<span><i style="background:'+CG_COLOR[g]+'"></i>'+g+'</span>').join('')+
     '<span><i style="background:'+COLOR.entry+'"></i>条目</span><span><i style="background:'+COLOR.concept+'"></i>概念</span>'+
     '<span style="margin-left:auto">滚轮缩放 · 拖拽移动 · 点节点下钻</span></div>';
  h+='</div>';
  $('stage').className='stage ego-stage';
  $('stage').innerHTML=h;
  setupEgoZoom($('stage').querySelector('svg.eggraph'));
}
// 关系图专用缩放：初始按内容铺满，可缩放可拖拽
function setupEgoZoom(svg){
  if(!svg)return;
  const g=svg.querySelector('#viewport');if(!g)return;
  const vb=svg.viewBox.baseVal;
  let v={k:1,tx:0,ty:0},home={k:1,tx:0,ty:0};
  function apply(){g.setAttribute('transform','translate('+v.tx.toFixed(2)+','+v.ty.toFixed(2)+') scale('+v.k.toFixed(4)+')')}
  function toSvg(e){const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;return p.matrixTransform(svg.getScreenCTM().inverse())}
  function zoomAt(px,py,f){const nk=Math.max(.45,Math.min(6,v.k*f));v.tx=px-(px-v.tx)*(nk/v.k);v.ty=py-(py-v.ty)*(nk/v.k);v.k=nk;apply();}
  egoZoom={in(){zoomAt(vb.width/2,vb.height/2,1.25)},out(){zoomAt(vb.width/2,vb.height/2,.8)},reset(){v=Object.assign({},home);apply()}};
  apply();
  svg.addEventListener('wheel',e=>{e.preventDefault();const p=toSvg(e);zoomAt(p.x,p.y,e.deltaY<0?1.16:1/1.16)},{passive:false});
  let drag=null;
  svg.addEventListener('mousedown',e=>{if(e.target.closest('.n'))return;drag={x:e.clientX,y:e.clientY,tx:v.tx,ty:v.ty};svg.classList.add('dragging');});
  window.addEventListener('mousemove',e=>{if(!drag)return;const ctm=svg.getScreenCTM();if(!ctm)return;v.tx=drag.tx+(e.clientX-drag.x)/ctm.a;v.ty=drag.ty+(e.clientY-drag.y)/ctm.d;apply();});
  window.addEventListener('mouseup',()=>{if(drag){drag=null;svg.classList.remove('dragging');}});
  // 第77步：移动端触控——单指拖动 + 双指捏合缩放（Pointer Events 统一）
  let pts=new Map(), pinch=null;
  svg.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pts.size===1&&!e.target.closest('.n'))drag={x:e.clientX,y:e.clientY,tx:v.tx,ty:v.ty};
    if(pts.size===2){drag=null;const a=[...pts.values()];pinch={d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y),k:v.k};}});
  svg.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'||!pts.has(e.pointerId))return;
    pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pts.size===2&&pinch){const a=[...pts.values()];const d=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);
      const nk=Math.max(.45,Math.min(6,pinch.k*(d/pinch.d)));v.k=nk;apply();}
    else if(pts.size===1&&drag){const ctm=svg.getScreenCTM();if(!ctm)return;v.tx=drag.tx+(e.clientX-drag.x)/ctm.a;v.ty=drag.ty+(e.clientY-drag.y)/ctm.d;apply();}},{passive:true});
  const endPtr=e=>{pts.delete(e.pointerId);if(pts.size<2)pinch=null;if(pts.size===0)drag=null;};
  svg.addEventListener('pointerup',endPtr);svg.addEventListener('pointercancel',endPtr);
}
function renderEgo(id){
  const n=byId[id];if(!n){goOverview();return}
  if(n.type==='entry'||n.type==='concept'){renderEgoGraph(n);return} // 第66步：可下钻关系图
  const peers=visiblePeers(id);  // 第8步：药材主图只看经典方，不跳粥酒
  const W=1100,H=720,cx=W/2,cy=H/2;
  const rings={};
  peers.forEach(p=>{const k=p.edge.type;(rings[k]||(rings[k]=[])).push(p)});
  const keys=Object.keys(rings);
  // 大关系拆成多个同心环，每环最多 PER 个，避免标签糊成一团
  const PER=14;
  let ringCount=0;
  keys.forEach(k=>{ringCount+=Math.max(1,Math.ceil(rings[k].length/PER))});
  const R0=88,RMAX=290;
  const rgap=ringCount>1?Math.min(62,(RMAX-R0)/(ringCount-1)):0;
  let pts=[], ringLbl='', ringIdx=0;
  keys.forEach(k=>{
    const arr=rings[k];
    for(let off=0;off<arr.length;off+=PER){
      const chunk=arr.slice(off,off+PER), R=R0+ringIdx*rgap, step=2*Math.PI/chunk.length, base=ringIdx*0.34;
      chunk.forEach((p,i)=>pts.push({peer:p.peer,edge:p.edge,a:base+i*step,R:R,k:k}));
      if(off===0){
        const a=base+0.10-Math.PI/2;
        ringLbl+='<text x="'+(cx+(R+30)*Math.cos(a))+'" y="'+(cy+(R+30)*Math.sin(a))+'" class="ringlbl" style="fill:'+(EC[k]||'#7a7686')+'">'+esc(ET[k]||k)+' '+arr.length+'</text>';
      }
      ringIdx++;
    }
  });
  pts.forEach(p=>{p.x=cx+p.R*Math.cos(p.a-Math.PI/2);p.y=cy+p.R*Math.sin(p.a-Math.PI/2)});
  let eg='';
  pts.forEach(p=>{
    eg+='<line class="edge '+(p.edge.confidence==='weak'?'weak ':'')+'hot" x1="'+cx+'" y1="'+cy+'" x2="'+p.x+'" y2="'+p.y+'" stroke="'+(EC[p.k]||'#b9b6c0')+'" stroke-opacity=".6"><title>'+esc(ET[p.k]||p.k)+'</title></line>';
  });
  let ns='<g class="node"><circle cx="'+cx+'" cy="'+cy+'" r="22" fill="'+COLOR[n.type]+'" stroke="#fff" stroke-width="3"><title>'+esc(T(n.name))+'</title></circle>'+
    '<text x="'+cx+'" y="'+(cy+38)+'" text-anchor="middle" style="font-size:14px;font-weight:700;fill:#22222e;paint-order:stroke;stroke:#fff;stroke-width:4px">'+esc(T(short(n.name,14)))+'</text></g>';
  const sm=pts.length>34;
  pts.forEach(p=>{
    const q=byId[p.peer],r=8;
    ns+='<g class="node" onclick="goNode(\''+p.peer+'\')">'+
      '<circle cx="'+p.x+'" cy="'+p.y+'" r="'+r+'" fill="'+COLOR[q.type]+'" fill-opacity=".9" stroke="#fff" stroke-width="1.4"><title>'+esc(T(q.name))+' · '+esc(ET[p.k]||p.k)+'</title></circle>'+
      radialLabel(p.x,p.y,r,p.a,q.name,sm)+'</g>';
  });
  const nav=stageNav(n.type);
  // 第45步：单节点关系图沿用该节点所属分类色
  $('stage').style.setProperty('--sc', COLOR[n.type]||'');
  $('stage').innerHTML='<div class="stage-hd"><div><div class="t">'+esc(T(n.name))+' · 周边关系</div>'+
    '<div class="d">'+peers.length+' 条关系 · 按类型分环（环上标关系名与数量）· 放大后看名称</div></div>'+
    '<div style="display:flex;gap:6px"><button class="btn" onclick="goPrevNode()">← 上一节点</button>'+
    '<button class="btn" onclick="goType(\''+n.type+'\')">返回'+TC[n.type]+'体系</button></div></div>'+
    nav+
    '<div class="svgwrap"><svg class="net" viewBox="0 0 '+W+' '+H+'"><g id="viewport">'+eg+ringLbl+ns+'</g></svg>'+zoomControls()+'</div>'+
    '<div class="legend">'+keys.map(k=>'<span><i style="background:'+(EC[k]||'#b9b6c0')+'"></i>'+esc(ET[k]||k)+' '+rings[k].length+'</span>').join('')+'</div>';
  setupZoom($('stage').querySelector('svg.net'), R0+(ringCount-1)*rgap+48);
}

function relList(id){
  const peers=visiblePeers(id).slice().sort((a,b)=>a.edge.type.localeCompare(b.edge.type));  // 第8步：与环形图同口径
  if(!peers.length)return '<div class="p-empty" style="padding:10px 0">暂无关系</div>';
  // 第72步：同一对概念间多条 concept_concept（文中固定搭配：气通于/开窍于…）合并成一条，避免同名条目刷屏
  const seen={}, uniq=[];
  peers.forEach(p=>{
    const isCC=p.edge.type==='concept_concept';
    const key=(isCC?'cc:':'')+p.peer+':'+p.dir+':'+(isCC?'':p.edge.type);
    if(seen[key]!==undefined){
      if(isCC){const ex=uniq[seen[key]];const lb=p.edge.label;if(lb&&ex.labels.indexOf(lb)<0)ex.labels.push(lb);}
      return;
    }
    seen[key]=uniq.length;
    uniq.push({p:p,labels:isCC&&p.edge.label?[p.edge.label]:[]});
  });
  return uniq.map(o=>{
    const p=o.p,q=byId[p.peer];
    const lb=o.labels.length?('（'+o.labels.slice(0,3).join('、')+(o.labels.length>3?'等':'')+'）'):'';
    return '<div class="rel" onclick="goNode(\''+p.peer+'\')">'+
      '<span class="rt">'+(p.dir==='in'?'←':'→')+' '+esc(ET[p.edge.type]||p.edge.type)+'</span>'+
      '<span class="rn">'+esc(T(q.name))+lb+'</span>'+
      (p.edge.confidence==='weak'?'<span class="weak-tag">弱</span>':'')+
      '<span class="ar">›</span></div>';
  }).join('');
}
// ========== 阅读视图：正文解析 ==========
// 解析 entry 的 portrait 原文，生成结构化 HTML（标题层级 + 分段 + 目录）
// ===== 第46步·古籍阅读版式 =====
// 三个工序，对应参考图的三条排版规则：
//   ① 逐字注音：每字一格，拼音在上、汉字在下（不用 <ruby>，长行里 ruby 会被行高裁掉）
//   ② 语义断行：先按句末标点切句，长句在逗号处按视觉宽度均分，短句独占一行
//   ③ 孤字修正：尾行只剩两三个字时并回上一行（合得上才并，合不上保持）
const HAN_RE=/[\u3400-\u9fff]/;
function vwidth(s){
  let w=0;for(const ch of s)w+='，。；：、？！（）《》「」'.includes(ch)?0.55:1;
  return w;
}
function splitClauses(para){
  const out=[];let buf='';
  for(const ch of para){buf+=ch;if('，；：、。？！'.includes(ch)){out.push(buf);buf='';}}
  if(buf)out.push(buf);
  return out;
}
function packClauses(clauses,cap){
  if(!clauses.length)return [];
  let total=0;clauses.forEach(c=>total+=vwidth(c));
  const nrows=Math.max(1,Math.floor(total/cap)+(total%cap?1:0));
  const target=total/nrows;
  const rows=[];let cur=[],curw=0;
  clauses.forEach(c=>{
    const cw=vwidth(c);
    if(cur.length&&curw+cw>cap){rows.push(cur.join(''));cur=[c];curw=cw;return;}
    if(cur.length&&curw>=target*0.95&&curw+cw>target*1.35){rows.push(cur.join(''));cur=[c];curw=cw;return;}
    cur.push(c);curw+=cw;
  });
  if(cur.length)rows.push(cur.join(''));
  // 第46步硬约束：整行只有一个标点（如换行后剩下一个「；」）时，
  // 把上一行最后一个短语带下来，别让标点孤零零占一行。
  for(let i=1;i<rows.length;i++){
    if(vwidth(rows[i])<1.6){
      const prev=rows[i-1];
      const cut=Math.max(prev.lastIndexOf('，'),prev.lastIndexOf('；'));
      if(cut>0){rows[i-1]=prev.slice(0,cut+1);rows[i]=prev.slice(cut+1)+rows[i];}
    }
  }
  return rows.filter(r=>r.trim());
}
function balanceOrphan(rows,cap){
  if(rows.length<2)return rows;
  cap=cap||19;
  // 第46步：碎片行阈值。判定标准不是"绝对短"，而是"比本行平均短一半以上"——
  // 宽栏每行 19 字、窄栏每行 14 字，用固定阈值两边都不对。
  const orphanW=Math.max(4,cap*0.55);
  const out=[rows[0]];
  for(let i=1;i<rows.length;i++){
    const r=rows[i];
    if(vwidth(r)<orphanW&&vwidth(out[out.length-1]+r)<=cap*1.18)out[out.length-1]+=r;
    else out.push(r);
  }
  return out.filter(x=>x.trim());
}
function groupLines(para,cap){
  cap=cap||19;
  const sents=para.match(/[^。？！]*[。？！]|[^。？！]+$/g)||[para];
  const rows=[];
  sents.filter(s=>s.trim()).forEach(s=>{
    if(vwidth(s)<=cap*1.12)rows.push(s);
    else packClauses(splitClauses(s),cap).forEach(r=>rows.push(r));
  });
  return balanceOrphan(rows,cap);
}
// 第46步：断行宽度要跟着容器走。阅读面板默认 380px 左右，
// 20px 字 + 拼音的情况下大约放得下 14 个汉字，硬按 19 断会满屏碎片。
function readCap(){
  const rd=$('pRead');
  const w=rd?rd.clientWidth:0;
  const fs=20;
  // 扣掉内边距 60px，每字约 fs*1.02 宽（含字间距）
  const fit=Math.floor(Math.max(0,w-70)/(fs*1.02));
  return Math.min(19,Math.max(9,fit));
}
// 第47步：实体词高亮。药名/方剂/证候/治法/经络/脏腑/医家七类，
// 在逐字注音之前先把词标出来——按长度降序扫，长词优先，避免「桂枝」吃掉「桂枝汤」。
const HL_CLASS={herb:'mk-herb',formula:'mk-formula',syndrome:'mk-syndrome',
  therapy:'mk-therapy',meridian:'mk-meridian',organ:'mk-organ',person:'mk-person'};
const HL_NAME={herb:'药',formula:'方',syndrome:'证',therapy:'法',
  meridian:'经',organ:'脏',person:'家'};
let HLMARKS=null;
// 用户勾选的词类（.hlk），没勾的类不参与高亮
function hlKindsOn(){
  const s=new Set();
  document.querySelectorAll('.hlk').forEach(el=>{if(el.checked)s.add(el.dataset.kind)});
  return s;
}
function buildHlMarks(){
  // 勾选变了要重建，所以不能用永久缓存；按勾选集合做 key
  const kinds=hlKindsOn();
  const key=Array.from(kinds).sort().join(',');
  if(HLMARKS&&HLMARKS.key===key)return HLMARKS.list;
  const H=DISPLAY.hl||{};
  const list=[];
  // 第47步：高亮密度控制。方书正文里药名占比极高（一篇能标出 800 多处），
  // 全标就成了"满篇色块"，比不标更累。策略：多字词必标，药名单字/双字
  // 靠排序让长词先占位——「桂枝汤」占了位，「桂枝」就不会再叠上去。
  Object.keys(HL_CLASS).forEach(k=>{
    if(!kinds.has(k))return;
    (H[k]||[]).forEach(w=>{
      if(w&&String(w).length>=2)list.push({w:String(w),cls:HL_CLASS[k],kind:k});
    });
  });
  list.sort((a,b)=>b.w.length-a.w.length);
  HLMARKS={key,list};
  return list;
}
// 把一行切成 [{text, kind}] 片段；kind 为 null 表示普通字
function segmentLine(row){
  if(!on('d-hl'))return [{text:row,kind:null}];
  const marks=buildHlMarks();
  const used=new Array(row.length).fill(false);
  const hits=[];
  marks.forEach(m=>{
    let from=0,pos;
    while((pos=row.indexOf(m.w,from))>=0){
      let free=true;
      for(let i=pos;i<pos+m.w.length;i++){if(used[i]){free=false;break}}
      if(free){
        for(let i=pos;i<pos+m.w.length;i++)used[i]=true;
        hits.push({p:pos,len:m.w.length,cls:m.cls,kind:m.kind,w:m.w});
      }
      from=pos+m.w.length;
    }
  });
  if(!hits.length)return [{text:row,kind:null}];
  hits.sort((a,b)=>a.p-b.p);
  const segs=[];let at=0;
  hits.forEach(h=>{
    if(h.p>at)segs.push({text:row.slice(at,h.p),kind:null});
    segs.push({text:h.w,kind:h.kind,cls:h.cls});
    at=h.p+h.len;
  });
  if(at<row.length)segs.push({text:row.slice(at),kind:null});
  return segs;
}

// 逐字注音：优先查 CHPY（第46步外置的单字注音表，5399 字），
// 查不到再退回 DISPLAY.pinyin 的整词映射，都没有就留空不硬造。
// 第47步：繁体（d-fan）在注音这一层做——先转字再注音，拼音取简体本字的读音。
let CHPY=null;
async function ensureCharPinyin(){
  if(CHPY)return CHPY;
  try{
    const r=await fetch('data/char_pinyin.js');
    CHPY=await r.text().then(t=>{eval(t);return window.__CHPY__||{}});
  }catch(e){CHPY={};}
  return CHPY;
}
function annotateLine(row){
  const segs=segmentLine(row);
  const fanOn=on('d-fan');
  // 第47步：拼音开关（d-py）也管阅读面板的逐字注音。
  // 关掉时字号不变、行距收紧，回到普通横排阅读。
  const pyOn=on('d-py');
  const fc=DISPLAY.fan_char||{};
  let html='';
  segs.forEach(seg=>{
    const isMark=!!seg.kind;
    if(isMark)html+='<span class="'+seg.cls+'">';
    for(const origCh of seg.text){
      // 第49步：繁体只换显示字，拼音仍按简体本字查，避免读音错乱。
      // 同时逐字判断「这个字有没有变繁体」，变了才挂 .fz 加粗——
      // 没变的字保持原细宋体，这样加粗本身就成了一种「这里是繁体」的标记。
      const ch=fanOn?(fc[origCh]||origCh):origCh;
      const fz=(fanOn&&ch!==origCh)?' fz':'';
      if(HAN_RE.test(origCh)){
        const p=pyOn?((CHPY&&CHPY[origCh])||(DISPLAY.pinyin&&DISPLAY.pinyin[origCh])):'';
        html+='<span class="zi'+fz+'"><i class="py">'+(p?esc(p):'')+'</i>'+esc(ch)+'</span>';
      }else{
        html+='<span class="zi pn"><i class="py"></i>'+esc(ch)+'</span>';
      }
    }
    if(isMark)html+='</span>';
  });
  return html;
}
function renderPara(para){
  // 第46步：古籍原文里冒号逗号常是半角，统一成全角，句读才不显得碎
  const norm=para.replace(/,/g,'，').replace(/;/g,'；').replace(/:/g,'：')
                  .replace(/\?/g,'？').replace(/!/g,'！');
  // 断行宽度跟着面板宽度走：窄面板用窄 cap，避免满屏碎片
  const rows=groupLines(norm,readCap());
  return '<p class="rv-par">'+rows.map(r=>'<span class="rv-ln">'+annotateLine(r)+'</span>').join('')+'</p>';
}

// 返回 {html: 正文HTML, toc: [{title,level,id}], title: 第一标题}
function parsePortrait(raw, node){
  if(!raw||typeof raw!=='string')return {html:'',toc:[],title:''};
  // 规范化换行
  let text=raw.replace(/\r\n/g,'\n').replace(/\r/g,'\n').trim();
  if(!text)return {html:'',toc:[],title:''};

  // 第46步：剥掉篇名残尾。IMA 抽取时常把「上古天真论篇第一」切成
  // 第一行「论篇第一」（前半截被当成 <篇名> 标签吃掉），
  // 节点名里已是完整篇名，这行纯属重复，直接丢掉。
  // 第48步修正：必须排除两种情况，否则会误删整篇——
  //   ① 首行含标签（<目录>/<篇名>）的不是残尾，是结构化标记；
  //   ② 首行与节点名完全相同（如「卷三妇人方中」）也不是残尾，那正是篇首。
  const nodeName=node&&node.name?String(node.name).replace(/\s+/g,'') : '';
  const rawFirst=(text.split('\n')[0]||'');
  const firstLine=rawFirst.replace(/\s+/g,'');
  const hasTag=/^<[^>]+>/.test(rawFirst.trim());
  if(!hasTag&&nodeName&&firstLine&&nodeName!==firstLine
     && nodeName.length>firstLine.length
     && nodeName.endsWith(firstLine)){
    text=text.slice(text.indexOf('\n')+1).trim();
    if(!text)return {html:'',toc:[],title:''};
  }

  // 第50步：清理抽取残留的方剂标记「\x ... \x」。
  // 中医书库文本里方剂段落开头被这对标记包住，三种形态：
  //   ① \x五苓茵陈汤\x              → 短方名，转成真正的二级标题
  //   ② \x治肝气虚寒…宜服补肝柏子仁\x\x散方。\x  → 长句，标记本身去掉，文字保留
  //   ③ 落单的 \x                    → 段落分隔，当空行处理
  // 不清理的话，正文里就到处是「\ x 五苓茵陈汤 \ x」这种噪声（全库 59682 处）。
  function cleanFxMarkers(s){
    if(s.indexOf('\\x')<0)return s;
    // ① 成对且内部是短方名（<=10 字、无句读）→ 包成方名标签，走已有标题识别
    s=s.replace(/\\x\s*([^\\\n]{1,10}?)\s*\\x/g,(m,inner)=>{
      const t=inner.trim();
      if(!t)return '\n';
      if(/[。，；：、？！]/.test(t))return t;      // 有句读的不是方名，原样留字
      if(!/[\u4e00-\u9fa5]/.test(t))return t;
      return '\n<方名>'+t+'</方名>\n';
    });
    // ② 剩下的成对（长句，多为「治…宜服…方。」）→ 只去标记留文字
    s=s.replace(/\\x\s*/g,'');
    return s;
  }
  text=cleanFxMarkers(text);

  const lines=text.split('\n');
  const out=[];
  const toc=[];
  let firstTitle='';
  let inPara=false;
  let paraBuf='';

  function flushPara(){
    if(!paraBuf)return;
    const t=paraBuf.trim();
    if(t)out.push(renderPara(t));
    paraBuf='';
  }

  // 标题检测正则（按优先级从高到低）
  const titlePatterns=[
    // <篇名>xxx</篇名> 或 <篇名>xxx
    {re:/^<篇名>(.+?)<\/篇名>\s*$/, level:1, extract:m=>m[1]},
    {re:/^<篇名>(.+?)\s*$/, level:1, extract:m=>m[1]},
    // <方名>xxx</方名>：第50步从 \x方名\x 转来的方剂标题，作二级标题
    {re:/^<方名>(.+?)<\/方名>\s*$/, level:2, extract:m=>m[1]},
    // <目录>xxx
    {re:/^<目录>(.+?)\s*$/, level:1, extract:m=>m[1]},
    // 卷X / 卷第X （行首，前后可带全角空格）
    {re:/^[　\s]*卷第?[一二三四五六七八九十百千0-9]+[　\s·\.]*(.*)$/, level:1,
      extract:m=>'卷'+(m[1]?m[1].trim():'')},
    // 「XX论」「XX篇」「XX说」「XX叙」型标题（行首独立成句，长度3-15字）
    {re:/^[　\s]*([\u4e00-\u9fa5]{2,12}[论篇说记叙辨录解歌方汤散丹膏饮])[　\s（(]*[一二三四五六七八九十百千0-9]*[）)]*[　\s]*$/,
      level:2, extract:m=>m[1]},
  ];

  // 清理书库广告行的检测
  const adPatterns=[
    /^更多免费txt电子书/,
    /^仅供读者预览/,
    /^您下载的该电子书来自/,
    /^欢迎访问.*txtsk\.com/,
    /^声明：/,
    /www\.txtsk\.com/,
    /^TXT书库/,
  ];

  let idCounter=0;

  for(let i=0;i<lines.length;i++){
    let line=lines[i];
    const trimmed=line.trim();
    if(!trimmed){flushPara();out.push('');continue;}

    // 跳过广告
    if(adPatterns.some(p=>p.test(trimmed)))continue;

    // 检查是否标题行
    let isTitle=false,titleText='',titleLevel=2;
    for(const pat of titlePatterns){
      const m=trimmed.match(pat.re);
      if(m){
        isTitle=true;
        titleText=pat.extract(m).trim();
        titleLevel=pat.level;
        break;
      }
    }

    // 额外规则：如果短行（<18字）+ 下一行是正文或空行 + 不含句号逗号，可能是二级标题
    // （放宽篇名识别，用于没有<篇名>标签的源）
    if(!isTitle && trimmed.length>=2 && trimmed.length<=18
       && !/[。，；：、]/.test(trimmed)
       && /[\u4e00-\u9fa5]/.test(trimmed)){
      // 前一行是空行且后一行有内容 → 可能是标题
      const prev=i>0?lines[i-1].trim():'';
      const next=i<lines.length-1?lines[i+1].trim():'';
      if((!prev||i===0)&&next){
        // 也别太激进：只有明显的"XX汤""XX散""XX方""XX论""XX说""XX篇""XX叙"才认
        if(/[\u4e00-\u9fa5]{2,}(汤|散|丹|膏|饮|丸|酒|方|论|篇|说|叙|记|辨|录|解|歌)$/.test(trimmed)){
          isTitle=true;
          titleText=trimmed;
          titleLevel=2;
        }
      }
    }

    if(isTitle){
      flushPara();
      idCounter++;
      const tid='rv-'+idCounter;
      const tag=titleLevel===1?'h2':'h3';
      const cls=titleLevel===1?'rv-title':'rv-sub';
      if(!firstTitle)firstTitle=titleText;
      // 清理title里的括号内容（仅用于toc显示）
      const cleanTitle=titleText.replace(/[（(].*?[）)]/g,'').trim();
      toc.push({title:cleanTitle||titleText, level:titleLevel, id:tid});
      out.push('<'+tag+' class="'+cls+'" id="'+tid+'">'+esc(titleText)+'</'+tag+'>');
      inPara=false;
      continue;
    }

    // 正文行：累积到段落
    paraBuf += trimmed;
    // 以句号、问号、叹号结尾可能是一段结束，但古籍排版不规范
    // 保险起见：空行分段（上面已处理），非空行则累积
    inPara=true;
  }
  flushPara();

  return {html:out.join('\n'), toc, title:firstTitle};
}

// 当前tab状态
let curPTab='rel';
// 第46步：renderReadView 改成 async（要等注音表），switchPTab 必须一起 await，
// 否则切过去时正文还没渲染完，取到的是上一态。
async function switchPTab(tab){
  curPTab=tab;
  document.querySelectorAll('#pTabbar .p-tab').forEach(el=>{
    el.classList.toggle('on', el.dataset.tab===tab);
  });
  $('pRel').style.display = tab==='rel'?'':'none';
  $('pRead').style.display = tab==='read'?'':'none';
  $('pNote').style.display = tab==='note'?'':'none';
  if(tab==='read'&&curNode)await renderReadView(curNode);
  if(tab==='note')renderNotes();
}

// ===== 第77步：收藏/笔记/导出（localStorage，纯本机，不上传）=====
const NK_FAV='tcmkb_fav', NK_NOTE='tcmkb_note';
function getFav(){try{return JSON.parse(localStorage.getItem(NK_FAV)||'[]')}catch(e){return[]}}
function toggleFav(id){
  let f=getFav(), i=f.indexOf(id);
  if(i>=0)f.splice(i,1);else f.push(id);
  localStorage.setItem(NK_FAV,JSON.stringify(f));
  const b=$('favBtn');if(b){b.textContent=f.indexOf(id)>=0?'★ 已收藏':'☆ 收藏';b.classList.toggle('on',f.indexOf(id)>=0)}
  if(curPTab==='note')renderNotes();
}
function saveNote(){localStorage.setItem(NK_NOTE,$('npText').value||'')}
function renderNotes(){
  const f=getFav(), list=$('npList'), cnt=$('npCount');
  if(cnt)cnt.textContent=f.length?f.length+' 项':'';
  if(list){
    list.innerHTML=f.length?f.map(id=>{
      const n=byId[id];if(!n)return '';
      return '<div class="np-item"><span class="np-dot" style="background:'+(COLOR[n.type]||'#888')+'"></span>'+
        '<span class="np-name" onclick="goNode(\''+id+'\')">'+esc(T(n.name))+'</span>'+
        '<span class="np-del" onclick="toggleFav(\''+id+'\')" title="取消收藏">×</span></div>';
    }).join(''):'<div class="np-empty">还没有收藏。点开任一节点，在标题栏点「☆ 收藏」。</div>';
  }
  const t=$('npText');if(t)t.value=localStorage.getItem(NK_NOTE)||'';
}
function exportNotes(){
  const f=getFav();
  let md='# 中医开放知识库 · 我的收藏与笔记\n\n导出时间：'+new Date().toLocaleString('zh-CN')+'\n\n## 收藏节点\n\n';
  md+=f.length?f.map(id=>{const n=byId[id];return n?'- '+n.name+'（'+(TC[n.type]||n.type)+'）':'- '+id}).join('\n'):'（空）';
  md+='\n\n## 我的笔记\n\n'+(localStorage.getItem(NK_NOTE)||'（空）')+'\n';
  const blob=new Blob([md],{type:'text/markdown;charset=utf-8'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);
  a.download='中医知识库笔记-'+new Date().toISOString().slice(0,10)+'.md';
  document.body.appendChild(a);a.click();document.body.removeChild(a);
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function clearNotes(){
  if(!confirm('确定清空本机收藏和笔记？此操作不可撤销。'))return;
  localStorage.removeItem(NK_FAV);localStorage.removeItem(NK_NOTE);
  renderNotes();
}

function togglePSetting(){
  $('pSettingPanel').classList.toggle('open');
}
// 第46步：专注阅读——面板太窄时正文一行放不下几个字，断行碎成一片。
// 点一下就切到「宽栏」：右栏占约 58%，关系图缩到左侧，读完再点回来。
let wideMode=false;
function toggleWide(){
  wideMode=!wideMode;
  const panel=$('panel'),stage=$('stage'),lay=document.querySelector('.layout');
  if(!panel||!lay)return;
  panel.classList.toggle('wide',wideMode);
  lay.classList.toggle('read-wide',wideMode);
  const b=$('pWideBtn');
  if(b){b.style.color=wideMode?'#9b2c22':'';b.title=wideMode?'收起阅读栏':'专注阅读：把右栏放宽';}
  // 宽度变了，重排当前正文（断行宽度依赖容器）
  if(curPTab==='read'&&curNode){renderReadView(curNode);}
}
// 点击外部关闭设置面板
document.addEventListener('click',e=>{
  const btn=$('pSettingBtn'),panel=$('pSettingPanel');
  if(!panel||!panel.classList.contains('open'))return;
  if(!panel.contains(e.target)&&!btn.contains(e.target))panel.classList.remove('open');
});

// 渲染阅读面板（第46步：注音表按需加载后再渲染，保证逐字注音不缺）
// 第48步：加渲染序号防竞态。renderReadView 是 async，大篇要等正文 fetch + 注音表，
// 期间若又来一次渲染请求（切 tab、切显示开关、切宽度），旧的那次醒来会把
// 新的结果覆盖成空白。用自增 seq 判断"我还是不是最新的那次"。
let rvSeq=0;
// ===== 第51步：阅读工具条（上一篇/下一篇/回目录/章节跳转/进度）=====
// 阅读面板以前只有「关系」里的面包屑返回，长文读到底想翻下一篇得绕回去点，很别扭。
// 这里补一组常驻工具条，钉在阅读区顶部（sticky），滚多远都能翻页、回目录。
function siblingEntries(id){
  // 同一本书下的条目，按 id 排序（EN-XXX001 递增即原书篇序）
  const n=byId[id];if(!n)return {list:[],idx:-1,book:''};
  const bkEdge=(adj[id]||[]).find(p=>p.edge.type==='entry_book');
  if(!bkEdge)return {list:[],idx:-1,book:''};
  const book=byId[bkEdge.peer];
  const list=(adj[bkEdge.peer]||[]).filter(p=>p.edge.type==='entry_book')
    .map(p=>byId[p.peer]).filter(Boolean).sort((a,b)=>(a.id>b.id?1:-1));
  const idx=list.findIndex(x=>x.id===id);
  return {list,idx,book:book?book.name:''};
}
function readToolbar(id){
  const {list,idx,book}=siblingEntries(id);
  const prev=idx>0?list[idx-1]:null;
  const next=(idx>=0&&idx<list.length-1)?list[idx+1]:null;
  const pos=idx>=0?(idx+1)+' / '+list.length:'';
  const btn=(label,onclick,disabled,title)=>
    '<button class="rv-btn'+(disabled?' disabled':'')+'"'+
    (disabled?'':' onclick="'+onclick+'"')+' title="'+esc(title||'')+'">'+label+'</button>';
  return '<div class="rv-tools">'+
    btn('← 上一篇', "goRead('"+(prev?prev.id:'')+"')", !prev, prev?T(prev.name):'已是第一篇')+
    btn('目录', "goReadIndex()", !list.length, '返回本书条目目录')+
    '<span class="rv-pos" title="本书第几篇 / 共几篇">'+pos+'</span>'+
    btn('下一篇 →', "goRead('"+(next?next.id:'')+"')", !next, next?T(next.name):'已是最后一篇')+
    '<span class="rv-sp"></span>'+
    btn('▲ 顶部', "readScrollTop()", false, '回到本篇开头')+
    '</div>';
}
function goRead(id){
  if(!id)return;
  showDetail(id);
  // 保持阅读页签，别弹回关系页
  if(curPTab!=='read')switchPTab('read');
}
function goReadIndex(){
  // 回本书目录：切到该书的阅读视图（book 类型的阅读视图就是条目列表）
  const cu=curNode;
  if(!cu)return;
  const bk=(adj[cu]||[]).find(p=>p.edge.type==='entry_book');
  if(!bk)return;
  showDetail(bk.peer);
  if(curPTab!=='read')switchPTab('read');
}
function readScrollTop(){
  const rd=$('pRead');if(rd)rd.scrollTo({top:0,behavior:'smooth'});
}

async function renderReadView(id){
  const mySeq=++rvSeq;
  const n=byId[id];if(!n)return;
  const rd=$('pRead');
  // 瘦版正文外置：先等正文到手，再继续（等待期间若被新渲染顶掉就退出）
  if(n.type==='entry' && typeof n.portrait!=='string'){
    rd.innerHTML='<div class="read-empty">正在加载正文…</div>';
    await ensurePortrait(id);
    if(mySeq!==rvSeq)return;
  }

  // 只有 entry 和 book 类型才有内容可阅读
  // entry: 直接读 portrait
  // book: 列出所有下属 entry，点击跳转
  if(n.type==='entry' && n.portrait){
    if(!CHPY){
      rd.innerHTML='<div class="read-empty">正在准备注音…</div>';
      await ensureCharPinyin();
      if(mySeq!==rvSeq)return;   // 等注音表期间又来了新渲染，这次作废
    }
    const parsed=parsePortrait(n.portrait, n);
    const bookName=(function(){
      const bkEdge=(adj[id]||[]).find(p=>p.edge.type==='entry_book');
      if(bkEdge && byId[bkEdge.peer])return byId[bkEdge.peer].name;
      return '';
    })();

    let tocHtml='';
    if(parsed.toc.length>=3){
      tocHtml='<div class="rv-toc open" id="rvToc"><div class="rv-toc-h" onclick="document.getElementById(\'rvToc\').classList.toggle(\'open\')">'+
        '<span>📑 章节目录（'+parsed.toc.length+' 节）</span><span>▾</span></div>'+
        '<div class="rv-toc-b">'+
        parsed.toc.map(t=>'<div class="rv-toc-item lvl-'+t.level+'" onclick="document.getElementById(\''+t.id+'\').scrollIntoView({behavior:\'smooth\',block:\'start\'})">'+
        esc(t.title)+'</div>').join('')+
        '</div></div>';
    }

    rd.innerHTML =
      readToolbar(id)+
      '<div class="read-view'+(on('d-fan')?' rv-fan':'')+(on('d-py')?'':' rv-nopy')+'">'+
        '<div class="rv-bookcrumb">出自 <b>'+esc(T(bookName||n.source||'未知著作'))+'</b></div>'+
        '<div class="rv-source">类型：'+esc(T(n.entry_type||''))+'　来源：'+esc(T(n.source||''))+'</div>'+
        tocHtml+
        parsed.html+
      '</div>';

  }else if(n.type==='book'){
    // 著作节点：列出所有下属条目
    const entries=(adj[id]||[]).filter(p=>p.edge.type==='entry_book')
      .map(p=>byId[p.peer]).filter(Boolean).sort((a,b)=>(a.id>b.id?1:-1));
    if(!entries.length){
      rd.innerHTML='<div class="read-empty">本书暂未收录正文条目。'+(n.content_pending?'<br><br>'+esc(T(n.content_pending_note||'')):'')+'</div>';
      return;
    }
    rd.innerHTML =
      '<div class="rv-tools">'+
        '<button class="rv-btn" onclick="goType(\'book\')">← 回著作体系</button>'+
        '<button class="rv-btn" onclick="goOverview()">总纲</button>'+
        '<button class="rv-btn" onclick="downloadBook(\''+id+'\')" title="下载本书全部逐字原文（JSON）">⤓ 下载本书 JSON</button>'+
        '<span class="rv-pos">共 '+entries.length+' 篇</span>'+
      '</div>'+
      '<div class="read-view'+(on('d-fan')?' rv-fan':'')+(on('d-py')?'':' rv-nopy')+'">'+
        '<div class="rv-bookcrumb"><b>'+esc(T(n.name))+'</b></div>'+
        '<div class="rv-source">'+esc(T(n.era||''))+'　作者：'+esc(T(n.author||''))+'　共 '+entries.length+' 条正文</div>'+
        '<div class="rv-toc open"><div class="rv-toc-h"><span>📑 条目列表（'+entries.length+' 条）</span></div>'+
        '<div class="rv-toc-b" style="max-height:500px">'+
        entries.map(e=>'<div class="rv-toc-item lvl-1" onclick="goRead(\''+e.id+'\')">'+
          esc(T(e.name))+'</div>').join('')+
        '</div></div>'+
        '<div class="read-empty" style="padding:20px 10px">点上方条目查看正文。'+
          '<br><br>条目内容较多时，建议在阅读模式下逐篇研读；'+
          '需查关联关系时切回「关系」标签。</div>'+
      '</div>';

  }else{
    rd.innerHTML='<div class="read-empty">此类型节点无正文阅读内容。<br><br>查看「关系」标签了解它的周边关联。</div>';
  }
}

function kv(k,v){return v?'<div class="k">'+k+'</div><div class="v">'+esc(v)+'</div>':''}

// ===== 详情页卡片辅助函数 =====
function dcCard(title, body, extraClass){
  return '<div class="dc-card'+(extraClass?' '+extraClass:'')+'">'+
    '<div class="dc-card-hd">'+title+'</div>'+
    '<div class="dc-card-bd">'+body+'</div>'+
    '</div>';
}
function dcWait(text){return '<div class="dc-wait">'+(text||'待补')+'</div>'}
// 解析方剂组成，高亮药名并加跳转链接
function parseComposition(text){
  if(!text)return dcWait('待补·原文待提取');
  // 从 composition 中提取可能的药名，匹配 byId 中的药材节点
  const herbs=(byType.herb||[]).map(h=>h.name).sort((a,b)=>b.length-a.length);
  let raw=T(text);
  let result='';
  let i=0;
  while(i<raw.length){
    let matched=false;
    for(const hn of herbs){
      if(raw.slice(i,i+hn.length)===hn){
        const h=byType.herb.find(x=>x.name===hn);
        if(h){
          result+='<span class="dc-herb-link" onclick="goNode(\''+h.id+'\')">'+esc(hn)+'</span>';
        }else{
          result+=esc(hn);
        }
        i+=hn.length;
        matched=true;
        break;
      }
    }
    if(!matched){result+=esc(raw[i]);i++}
  }
  return result;
}
// 获取 therapy_formula 关联的方剂
function getRelatedFormulas(id,limit){
  const peers=(adj[id]||[]).filter(p=>p.edge.type==='therapy_formula')
    .map(p=>byId[p.peer]).filter(Boolean);
  return peers.slice(0,limit||5);
}
// 生成证候线索 chips
function clueChips(clues){
  if(!clues||!clues.length)return dcWait('待补');
  return '<div class="dc-chips">'+
    clues.map(c=>'<span class="dc-chip s-syndrome">'+HL(c)+'</span>').join('')+
    '</div>';
}

async function showDetail(id){
  const n=byId[id];if(!n)return;
  // 第45步：详情面板跟随节点分类色（标题下划线/当前页签）——必须设在 .panel 上，
  // 因为 .p-tab.on 的 border-bottom-color 与 .dc-title::after 不在同一父级里
  const panel=document.querySelector('.panel');
  if(panel)panel.style.setProperty('--sc', COLOR[n.type]||'');
  let body='';
  // 顶部：面包屑 + 返回按钮
  body+=renderDetailCrumb(n);
  // 类型徽章 + 标题
  const faved=getFav().indexOf(id)>=0;
  body+='<span class="dc-badge" style="background:'+COLOR[n.type]+'">'+TC[n.type]+'</span>'+
    '<div class="dc-headrow"><div class="dc-title">'+esc(T(n.name))+'</div>'+
    '<button id="favBtn" class="fav-btn'+(faved?' on':'')+'" onclick="toggleFav(\''+id+'\')" title="收藏到本机笔记">'+(faved?'★ 已收藏':'☆ 收藏')+'</button></div>'+PY(n.name);

  if(n.type==='formula'){
    // ========== 方剂详情 ==========
    // 基本信息卡
    const meta=[];
    if(n.category)meta.push('类别：'+esc(T(n.category)));
    if(n.source)meta.push('来源：'+esc(T(n.source)));
    if(n.formula_type)meta.push('方型：'+esc(T(n.formula_type)));
    if(n.chapter)meta.push('出处：'+esc(T(n.chapter)));
    const subline=meta.length?'<div class="dc-subline">'+meta.map(m=>'<span>'+m+'</span>').join('')+'</div>':'';
    body+=dcCard('基本信息', subline||dcWait('待补'));
    // 组成卡
    body+=dcCard('组成（原文，非建议）', parseComposition(n.composition));
    // 功用主治卡
    const effTxt=n.effect?HL(n.effect):dcWait('待补·原文待提取');
    const indTxt=n.indication?HL(n.indication):dcWait('待补·原文待提取');
    body+=dcCard('功用 · 主治',
      '<div style="margin-bottom:6px"><b style="color:#4a4270">功用：</b></div>'+
      '<div style="margin-bottom:10px">'+effTxt+'</div>'+
      '<div style="margin-bottom:6px"><b style="color:#4a4270">主治：</b></div>'+
      '<div>'+indTxt+'</div>');
    // 用法卡
    body+=dcCard('用法', n.usage?HL(n.usage):dcWait('待补'));
    // 免责声明
    if(n.boundary)body+='<div class="dc-boundary">'+esc(T(n.boundary))+'</div>';
    body+=BAI(n)+ANNOT(n);

  }else if(n.type==='herb'){
    // ========== 药材详情 ==========
    const props=n.properties||{};
    const verified= n.properties_verified===true;
    // 基本信息卡
    const meta=[];
    if(n.kind)meta.push('分类：'+esc(T(n.kind)));
    meta.push('溯源：'+(verified?'已溯源（《神农本草经》）':'待考'));
    body+=dcCard('基本信息', '<div class="dc-subline">'+meta.map(m=>'<span>'+m+'</span>').join('')+'</div>');
    // 性味归经卡
    const xingwei=props['性味']||'待考';
    const guijing=props['归经']||'待考';
    body+=dcCard('性味 · 归经',
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">'+
        '<div><b style="color:#4a4270">性味：</b><br>'+esc(T(xingwei))+'</div>'+
        '<div><b style="color:#4a4270">归经：</b><br>'+esc(T(guijing))+'</div>'+
      '</div>');
    // 功效卡
    body+=dcCard('功效', props['功效']?HL(props['功效']):dcWait('待补'));
    // 剂量卡
    body+=dcCard('剂量', props['剂量']?esc(T(props['剂量'])):dcWait('待补'));
    // 溯源状态说明
    body+='<div class="dc-boundary">'+
      (verified?'本味已按《神农本草经》原文溯源（归经/剂量本经不载，仍待考）。':
      '本库无可溯源数据，故标待考。补录须附原文出处，经核对后才转为已溯源。')+'</div>';
    body+=ANNOT(n);

  }else if(n.type==='syndrome'){
    // ========== 证候详情 ==========
    // 基本信息卡
    body+=dcCard('基本信息',
      '<div class="dc-subline"><span>所属领域：'+esc(T(n.domain||'未分类'))+'</span></div>');
    // 证候线索卡
    body+=dcCard('证候线索（教材原文）', clueChips(n.clues));
    // 辨证提示卡
    if(!baiMode()){
      body+=dcCard('辨证提示', n.hint?HL(n.hint):dcWait('待补'));
    }
    // 病机分析卡（占位）
    body+=dcCard('病机分析', dcWait('待补'));
    // 代表方向
    const relFmls=getRelatedFormulas(id,5);
    if(relFmls.length){
      const fmlHtml='<div class="dc-formula-grid">'+
        relFmls.map(f=>'<div class="fg-item" onclick="goNode(\''+f.id+'\')">'+
          dot('formula')+'<span class="fgn">'+esc(T(f.name))+'</span><span class="ar">›</span></div>').join('')+
        '</div>';
      body+=dcCard('代表方（治法推断 · 弱关联）', fmlHtml);
    }else{
      body+=dcCard('代表方', dcWait('暂无关联方剂'));
    }
    // 边界
    if(n.boundary)body+='<div class="dc-boundary">'+esc(T(n.boundary))+'</div>';
    body+=BAI(n)+ANNOT(n);

  }else if(n.type==='therapy'){
    // ========== 治法详情 ==========
    const group=parseInt(n.id.slice(3))<=8?'治则八法':'辨证与其他';
    body+=dcCard('基本信息',
      '<div class="dc-subline"><span>所属大类：'+esc(T(group))+'</span></div>');
    // 治法释义卡
    body+=dcCard('治法释义', (n.note&&!baiMode())?HL(n.note):dcWait('待补'));
    // 代表方剂卡
    const relFmls=getRelatedFormulas(id,8);
    if(relFmls.length){
      const fmlHtml='<div class="dc-formula-grid">'+
        relFmls.map(f=>'<div class="fg-item" onclick="goNode(\''+f.id+'\')">'+
          dot('formula')+'<span class="fgn">'+esc(T(f.name))+'</span><span class="ar">›</span></div>').join('')+
        '</div>';
      body+=dcCard('关联方剂（推断 · 弱关联）', fmlHtml);
    }else{
      body+=dcCard('关联方剂', dcWait('暂无'));
    }
    // 关联证候
    const relSyns=(adj[id]||[]).filter(p=>p.edge.type==='syndrome_method')
      .map(p=>byId[p.peer]).filter(Boolean).slice(0,8);
    if(relSyns.length){
      const synHtml='<div class="dc-formula-grid">'+
        relSyns.map(s=>'<div class="fg-item" onclick="goNode(\''+s.id+'\')">'+
          dot('syndrome')+'<span class="fgn">'+esc(T(s.name))+'</span><span class="ar">›</span></div>').join('')+
        '</div>';
      body+=dcCard('关联证候', synHtml);
    }
    body+=BAI(n)+ANNOT(n);

  }else if(n.type==='book'){
    // ========== 著作详情 ==========
    const meta=[];
    if(n.era)meta.push('年代：'+esc(T(n.era)));
    if(n.year)meta.push('约年：'+(n.year<0?'公元前'+(-n.year):'约'+n.year));
    body+=dcCard('基本信息', '<div class="dc-subline">'+meta.map(m=>'<span>'+m+'</span>').join('')+'</div>');
    // 说明
    if(n.note&&!baiMode())body+=dcCard('说明', HL(n.note));
    // 内容待补提示
    if(n.content_pending){
      body+=dcCard('内容状态', '<div class="dc-wait"><b>内容待补</b>：'+esc(T(n.content_pending_note||'本库暂无可归属内容。'))+'</div>');
    }
    // 内容收录（book_content 边的方/药列表）
    const cs=(adj[id]||[]).filter(p=>p.edge.type==='book_content');
    if(cs.length){
      const fms=cs.filter(p=>byId[p.peer]&&byId[p.peer].type==='formula');
      const hbs=cs.filter(p=>byId[p.peer]&&byId[p.peer].type==='herb');
      let bc='';
      if(fms.length){
        bc+='<div style="margin-bottom:4px"><b style="color:#4a4270">方剂（'+fms.length+'）：</b></div>';
        bc+='<div style="margin-bottom:10px">'+fms.map(p=>'<span class="dc-herb-link" style="color:#2e7d8a;background:#e6f4f6" onclick="goNode(\''+p.peer+'\')">'+esc(T(byId[p.peer].name))+'</span>').join('、')+'</div>';
      }
      if(hbs.length){
        bc+='<div style="margin-bottom:4px"><b style="color:#4a4270">药材（'+hbs.length+'）：</b></div>';
        bc+='<div>'+hbs.map(p=>'<span class="dc-herb-link" onclick="goNode(\''+p.peer+'\')">'+esc(T(byId[p.peer].name))+'</span>').join('、')+'</div>';
      }
      if(cs[0].edge.evidence){
        bc+='<div class="dc-wait" style="margin-top:8px">归属依据：'+esc(cs[0].edge.evidence)+'（每条边带自身出处）</div>';
      }
      body+=dcCard('本书收录 · 方剂 '+fms.length+' / 药材 '+hbs.length, bc);
    }
    // 条目总览（entry_book 边的条目列表，按 entry_type 分组）
    const entries=(adj[id]||[]).filter(p=>p.edge.type==='entry_book')
      .map(p=>byId[p.peer]).filter(Boolean).sort((a,b)=>a.id.localeCompare(b.id));
    if(entries.length){
      const groups={};
      entries.forEach(e=>{const g=e.entry_type||'条目';(groups[g]||(groups[g]=[])).push(e)});
      let eh='';
      Object.keys(groups).forEach(g=>{
        const arr=groups[g];
        eh+='<div style="margin-bottom:8px"><b style="color:#4a4270">'+esc(T(g))+'（'+arr.length+'）</b></div>';
        eh+='<div class="dc-formula-grid" style="margin-bottom:10px">'+
          arr.map(e=>'<div class="fg-item" onclick="goNode(\''+e.id+'\');switchPTab(\'read\')">'+
            dot('entry')+'<span class="fgn">'+esc(T(e.name))+'</span><span class="ar">›</span></div>').join('')+
          '</div>';
      });
      body+=dcCard('条目总览 · '+entries.length+' 条', eh);
    }
    body+=BAI(n)+ANNOT(n);

  }else if(n.type==='entry'){
    // ========== 条目详情 ==========
    const meta=[];
    if(n.entry_type)meta.push('类型：'+esc(T(n.entry_type)));
    if(n.layer)meta.push('层级：'+esc(T(n.layer)));
    if(n.source)meta.push('来源：'+esc(T(n.source)));
    body+=dcCard('基本信息', '<div class="dc-subline">'+meta.map(m=>'<span>'+m+'</span>').join('')+'</div>');
    // 辨读画像（摘要，限 200 字）
    if(!baiMode()&&n.portrait){
      const txt=String(n.portrait).replace(/\s+/g,'');
      const isLong=txt.length>200;
      const preview=isLong?txt.slice(0,200)+'…':txt;
      body+=dcCard('辨读画像',
        '<div>'+HL(preview)+'</div>'+
        (isLong?'<span class="dc-view-all" onclick="switchPTab(\'read\')">查看全文 →</span>':''));
    }
    // 知识依据 evidence 列表
    if(n.evidence&&n.evidence.length){
      const evHtml='<div class="dc-entry-evidence">'+
        n.evidence.map(e=>'<div class="ev-item">'+
          '<b>'+esc(e.id)+'</b> · '+esc(T(e.source||''))+
          (e.chapter?' · 篇：'+esc(T(e.chapter)):'')+
          (e.author?' · '+esc(T(e.author)):'')+
          (e.version?' · 版本：'+esc(T(e.version)):'')+
          '</div>').join('')+
        '</div>';
      body+=dcCard('知识依据 · '+n.evidence.length+' 条', evHtml);
    }
    if(n.boundary)body+='<div class="dc-boundary">'+esc(T(n.boundary))+'</div>';
    body+=BAI(n)+ANNOT(n);

  }else if(n.type==='diet'){
    // ========== 食补详情 ==========
    const meta=[];
    if(n.category)meta.push('类别：'+esc(T(n.category)));
    if(n.source)meta.push('来源：'+esc(T(n.source)));
    body+=dcCard('基本信息',
      '<div class="dc-subline">'+meta.map(m=>'<span>'+m+'</span>').join('')+'</div>'+
      '<div class="dc-wait" style="margin-top:8px">食补经验方（非方剂·非诊疗），顺原料药可到经典方，反向不可。有病须就医。</div>');
    // 效用卡
    if(n.effect)body+=dcCard('食补效用（原文，非建议）', HL(n.effect));
    if(n.indication)body+=dcCard('适用（原文，非建议）', HL(n.indication));
    // 原料卡
    if(n.ingredients_raw)body+=dcCard('原料', HL(n.ingredients_raw));
    // 做法卡
    if(n.usage)body+=dcCard('做法（原文）', HL(n.usage));
    if(n.boundary)body+='<div class="dc-boundary">'+esc(T(n.boundary))+'</div>';
    body+=BAI(n)+ANNOT(n);
  }

  // 关联关系（保留在最底部）
  body+='<div class="p-sec" style="margin-top:14px"><div class="lb">关联关系 '+(visiblePeers(id).length)+' 条（点跳转）</div><div class="dc-rel-list">'+relList(id)+'</div></div>';
  // 最近浏览
  body+=renderHistoryBlock();

  $('pRel').innerHTML=body;

  // 同步渲染阅读视图
  // 第48步：这里必须 await。renderReadView 是 async（要等正文与注音表），
  // 不 await 就会和 switchPTab 里的那次渲染并发，后完成的把先完成的覆盖掉，
  // 表现就是「切进阅读是空白」——尤其大篇（2.5万字）时必现。
  await renderReadView(id);

  // 如果是 entry/book 类型且有内容，默认切到阅读tab（更好的第一体验）
  if((n.type==='entry'&&n.portrait)||(n.type==='book')){
    // 保留用户手动选择的tab？首次选entry自动跳阅读
    if(!curNode || curNode!==id){
      // 只在首次点击时自动切换；如果用户手动切过就尊重
    }
  }
  curNode=id;
}

function traceChain(){
  let best=null,bestN=0;
  (byType.syndrome||[]).forEach(s=>{
    const ths=(adj[s.id]||[]).filter(p=>p.edge.type==='syndrome_method').map(p=>p.peer);
    let fs=new Set();
    ths.forEach(t=>(adj[t]||[]).filter(p=>p.edge.type==='therapy_formula').forEach(p=>fs.add(p.peer)));
    let hs=new Set();
    fs.forEach(f=>(adj[f]||[]).filter(p=>p.edge.type==='formula_herb').forEach(p=>hs.add(p.peer)));
    if(hs.size>bestN){bestN=hs.size;best=s}
  });
  if(!best)return '<div class="p-empty">暂无可完整追踪的链条</div>';
  return chainOf(best.id);
}
function chainOf(sid){
  const out={syndrome:null,therapies:[],formulas:[],herbs:[]};
  out.syndrome=byId[sid];
  (adj[sid]||[]).filter(p=>p.edge.type==='syndrome_method').forEach(p=>out.therapies.push(byId[p.peer]));
  out.therapies.slice(0,8).forEach(t=>{
    (adj[t.id]||[]).filter(p=>p.edge.type==='therapy_formula').forEach(p=>{
      const f=byId[p.peer];if(!out.formulas.find(x=>x.id===f.id))out.formulas.push(f);
    });
  });
  out.formulas.slice(0,10).forEach(f=>{
    (adj[f.id]||[]).filter(p=>p.edge.type==='formula_herb').forEach(p=>{
      const h=byId[p.peer];if(!out.herbs.find(x=>x.id===h.id))out.herbs.push(h);
    });
  });
  function chips(arr,cls,fn){
    if(!arr.length)return '<span class="hint">无</span>';
    return '<div class="chips">'+arr.slice(0,14).map(x=>'<span class="chip '+cls+'" onclick="'+fn+'(\''+x.id+'\')">'+esc(T(x.name))+'</span>').join('')+'</div>';
  }
  const s=out.syndrome;
  return '<div class="stage-hd"><div><div class="t">证 - 法 - 方 - 药 链 · 主路径全程</div>'+
    '<div class="d">证候 '+esc(T(s.name))+' → 治法方向（推断）→ 关联方剂（推断）→ 方中原料（真实）→ 性味归经（待考）</div></div>'+
    '<button class="btn" onclick="goOverview()">返回总纲</button></div>'+
    '<div class="stagepath"><span class="now">第 1–5 站 · 全程</span><span class="fin">终点：原文依据 / 待考填空</span></div>'+
    '<div class="chain-wrap">'+
    '<div class="chain-step"><div class="cs-hd">'+dot('syndrome')+'第 1 站 · 证候（起点）</div><div class="cs-name">'+esc(T(s.name))+'</div>'+
      chips([s],'','goNode')+'</div><div class="arrow">↓ 证候推治法（据八纲病位推断 · 弱关联 · 虚线）</div>'+
    '<div class="chain-step"><div class="cs-hd">'+dot('therapy')+'第 2 站 · 治法 '+out.therapies.length+' 个</div>'+chips(out.therapies,'','goNode')+'</div>'+
    '<div class="arrow">↓ 治法配方剂（关键词推断 · 弱关联 · 虚线）</div>'+
    '<div class="chain-step"><div class="cs-hd">'+dot('formula')+'第 3 站 · 方剂 '+out.formulas.length+' 个</div>'+chips(out.formulas,'','goNode')+'</div>'+
    '<div class="arrow">↓ 方剂含原料（原文组成字段真实共现）</div>'+
    '<div class="chain-step"><div class="cs-hd">'+dot('herb')+'第 4 站 · 药材/原料 '+out.herbs.length+' 味</div>'+chips(out.herbs,'','goNode')+'</div>'+
    '<div class="arrow">↓ 性味归经</div>'+
    '<div class="chain-step"><div class="cs-hd">第 5 站 · 终点</div><div class="wait">'+
      (()=>{const v=out.herbs.filter(id=>byId[id]&&byId[id].properties_verified).length;
        return '本链 '+out.herbs.length+' 味药材：'+v+' 味已按《神农本草经》原文溯源（性味/功效可查，归经/剂量仍待考），'+
          (out.herbs.length-v)+' 味待考，不编造。填入须附出处——这就是共建的填空位。';})()+'</div></div>'+
    '<div class="note-box"><b>换证候追踪</b>：搜索框输入证候名（如 表寒证、风寒犯肺证），点结果即可从该证候出发重建此链。<b>查出处</b>：点左侧「证据层」的条目或著作。</div>'+
    '</div>';
}
function renderChain(){mode='chain';$('stage').innerHTML=traceChain();setBtns();renderTabs();renderSteps();renderCrumb()}

function renderGate(){
  mode='gate';
  $('stage').innerHTML='<div class="stage-hd"><div><div class="t">投稿闸门 · 合规自检</div>'+
    '<div class="d">讲"病"的知识是教育，回答"我的病"是诊疗。含个体指称＋求判断词的内容不予入库。</div></div>'+
    '<button class="btn" onclick="goOverview()">返回总纲</button></div>'+
    '<div class="gate" style="padding:18px">'+
    '<div style="font-size:13px;margin-bottom:8px">把准备投稿的文案贴进来，先过闸门：</div>'+
    '<textarea id="draft" placeholder="例：我这两天咳嗽，该吃什么药？"></textarea>'+
    '<div class="go"><button class="btn" onclick="checkGate()">检查</button><span class="hint">同时用于新条目入库前自检</span></div>'+
    '<div class="msg" id="gmsg"></div>'+
    '<div class="note-box"><b>红线</b>：不作个体诊疗判断；不推荐具体用药剂量；民间方标明经验层出处；教材证型标明非确诊依据；药材性味归经无出处标待考。</div>'+
    '</div>';
  setBtns();renderTabs();renderSteps();renderCrumb();
}
function checkGate(){
  const t=$('draft').value||'';
  const pron=['我','我的','本人','我家','孩子','我妈','我爸'];
  const verb=['这是','该吃','建议','吃什么','用什么','怎么治','能治','要不要吃','该用'];
  const hitP=pron.filter(p=>t.includes(p)),hitV=verb.filter(v=>t.includes(v));
  if(hitP.length&&hitV.length){
    $('gmsg').innerHTML='<span style="color:#9c3a2f">闸门拦截：含个体指称（'+hitP.join('、')+'）＋求判断词（'+hitV.join('、')+'）。请改成文献描述口径，或转执业医师。</span>';
  }else if(hitP.length||hitV.length){
    $('gmsg').innerHTML='<span style="color:#9c6b1f">提醒：仅单侧命中（'+hitP.concat(hitV).join('、')+'）。请确认不含个体诊疗判断。</span>';
  }else{
    $('gmsg').innerHTML='<span style="color:#3a7d5d">通过：未命中个体指称＋求判断词组合。仍须逐条核对来源与版权边界。</span>';
  }
}

function doSearch(){
  const rawQ=$('q').value.trim();if(!rawQ){$('qhint').textContent='';return}
  const q=rawQ.toLowerCase();

  // 搜索结果分三类：
  // 1. 名称命中（节点名包含搜索词）
  // 2. 别名/异名命中（alias、别名、简称、异名字段）
  // 3. 正文命中（entry 的 portrait 中包含搜索词，点了直接跳阅读tab定位）
  const nameHit=[];
  const aliasHit=[];
  const textHit=[];

  NODES.forEach(n=>{
    const nm=(n.name||'').toLowerCase();
    // 名称命中
    if(nm.includes(q)){nameHit.push(n);return}
    // 别名命中：查常见别名字段
    const aliasFields=['alias','别名','异名','简称','别称','又名'];
    for(const f of aliasFields){
      const v=String(n[f]||n.properties&&n.properties[f]||'');
      if(v&&v.toLowerCase().includes(q)){aliasHit.push({node:n,field:f,value:v});return}
    }
    // 正文命中：仅 entry 类型搜 portrait
    if(n.type==='entry'&&n.portrait){
      // 限制：只搜前 50 万字防卡（大书如景岳全书太慢）
      const p=n.portrait;
      if(p.length>500000)return; // 超大全文跳过，等真正全文索引再做
      const idx=p.toLowerCase().indexOf(q);
      if(idx>=0){
        // 取上下文片段
        const start=Math.max(0,idx-15);
        const end=Math.min(p.length,idx+q.length+30);
        const snippet=p.slice(start,end).replace(/[\r\n]+/g,' ');
        textHit.push({node:n, idx, snippet});
      }
    }
  });

  const total=nameHit.length+aliasHit.length+textHit.length;
  $('qhint').textContent=total+' 条命中';
  if(!total){
    mode='search';
    $('stage').innerHTML='<div class="p-empty" style="padding:40px">无命中。换个词试试，如：桂枝汤、察舌、淡豆豉、表寒证。<br><br>搜索范围：节点名称、别名异名、条目正文关键词。</div>';
    setBtns();renderSteps();renderCrumb();return;
  }
  mode='search';

  let html='<div class="stage-hd"><div><div class="t">搜索「'+esc(rawQ)+'」· '+total+' 条</div>'+
    '<div class="d">名称 '+nameHit.length+' · 别名 '+aliasHit.length+' · 正文 '+textHit.length+'</div></div>'+
    '<button class="btn" onclick="goOverview()">返回总纲</button></div>'+
    '<div style="padding:14px 18px 24px;max-height:620px;overflow:auto">';

  // 名称命中
  if(nameHit.length){
    html+='<div class="wall-group"><div class="wall-gh"><b>名称命中</b><span class="wall-gn">'+nameHit.length+' 条</span></div>'+
      nameHit.slice(0,30).map(n=>
        '<div class="rel" onclick="goNode(\''+n.id+'\')">'+dot(n.type)+
        '<span class="rt" style="width:48px">'+TC[n.type]+'</span><span class="rn">'+esc(T(n.name))+'</span><span class="ar">›</span></div>'
      ).join('')+
      (nameHit.length>30?'<div style="padding:6px 8px;color:var(--soft);font-size:11px">还有 '+(nameHit.length-30)+' 条，缩小搜索范围</div>':'')+
    '</div>';
  }

  // 别名命中
  if(aliasHit.length){
    html+='<div class="wall-group"><div class="wall-gh"><b>别名/异名命中</b><span class="wall-gn">'+aliasHit.length+' 条</span></div>'+
      aliasHit.slice(0,15).map(a=>
        '<div class="rel" onclick="goNode(\''+a.node.id+'\')">'+dot(a.node.type)+
        '<span class="rt" style="width:48px">'+TC[a.node.type]+'</span>'+
        '<span class="rn">'+esc(T(a.node.name))+' <span style="color:var(--soft);font-size:11px">（'+esc(a.field)+'：'+esc(a.value.slice(0,20))+'）</span></span>'+
        '<span class="ar">›</span></div>'
      ).join('')+
    '</div>';
  }

  // 正文命中
  if(textHit.length){
    html+='<div class="wall-group"><div class="wall-gh"><b>正文命中（条目）</b><span class="wall-gn">'+textHit.length+' 条</span></div>'+
      textHit.slice(0,20).map(t=>{
        const hl=t.snippet.replace(new RegExp('('+rawQ.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','gi'),'<b style="color:#c53030">$1</b>');
        return '<div class="rel" style="flex-direction:column;align-items:stretch;gap:3px" onclick="goNode(\''+t.node.id+'\');switchPTab(\'read\')">'+
          '<div style="display:flex;align-items:center;gap:6px">'+dot(t.node.type)+
          '<span class="rt" style="width:48px">'+TC[t.node.type]+'</span>'+
          '<span style="font-weight:600;font-size:12px">'+esc(T(t.node.name))+'</span></div>'+
          '<div style="font-size:11px;color:#555;line-height:1.6;padding-left:14px">…'+hl+'…</div>'+
          '</div>';
      }).join('')+
      (textHit.length>20?'<div style="padding:6px 8px;color:var(--soft);font-size:11px">还有 '+(textHit.length-20)+' 条，缩小搜索范围</div>':'')+
    '</div>';
  }

  html+='</div>';
  $('stage').innerHTML=html;
  setBtns();renderTabs();renderSteps();renderCrumb();
}

// 第75步：使用说明弹窗
function openHelp(){const m=$('hlpMask');if(m)m.classList.add('on')}
function closeHelp(){const m=$('hlpMask');if(m)m.classList.remove('on')}
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeHelp()});

// ===== 第78步：下载典籍区 =====
// 数据来源：NODES 中 type==='book' 的节点 + entry_book 边实时统计篇数。
// 字数不在 NODES/EDGES 里（正文外置到 corpus），所以这里只展示「篇数」，不编造字数。
// 下载 URL 与正文同源：data/corpus/<bookId>.json（build.py 生成、fetchCorpus 加载的就是它）。
function collectDownloadBooks(){
  const arr=[];
  NODES.forEach(n=>{
    if(n.type!=='book')return;
    // 与 renderType 卡片同口径：book 节点的入边里 entry_book 数即本篇数
    const parts=(adj[n.id]||[]).filter(p=>p.edge.type==='entry_book'&&p.dir==='in').length;
    if(!parts)return;          // 没有正文条目的著作不进下载区
    arr.push({id:n.id,name:n.name,era:n.era||'',year:n.year||0,parts:parts});
  });
  // 按年代排序（无年代的排最后），再按名称
  arr.sort((a,b)=>{
    const ya=a.year||0,yb=b.year||0;
    if(ya!==yb)return ya-yb;
    return String(a.name).localeCompare(String(b.name),'zh');
  });
  return arr;
}
function openBookDownload(){
  const m=$('dlMask');if(!m)return;
  const list=$('dlList');
  const books=collectDownloadBooks();
  const q=(($('dlQ')&&$('dlQ').value||'').trim().toLowerCase());
  const shown=books.filter(b=>{
    if(!q)return true;
    const hay=((b.name||'')+' '+(b.era||'')).toLowerCase();
    return hay.indexOf(q)>=0;
  });
  list.innerHTML=shown.map(b=>
    '<div class="dl-row">'+
      '<span class="dl-name" onclick="closeBookDownload();goNode(\''+b.id+'\')">'+esc(T(b.name))+'</span>'+
      '<span class="dl-era">'+esc(b.era||'')+(b.year?' · '+(b.year<0?'前'+(-b.year):b.year):'')+'</span>'+
      '<span class="dl-stat">'+b.parts+' 篇</span>'+
      '<button class="dl-dl" onclick="downloadBook(\''+b.id+'\')">下载 JSON</button>'+
    '</div>').join('')||'<div class="read-empty" style="padding:24px 10px">没有匹配的典籍。</div>';
  const c=$('dlCount');if(c)c.textContent='共 '+shown.length+' 部';
  m.classList.add('on');
  const qi=$('dlQ');if(qi){qi.focus();qi.oninput=()=>openBookDownload();}
}
function closeBookDownload(){const m=$('dlMask');if(m)m.classList.remove('on')}
function downloadBook(bookId){
  // 第79步：下载前打一次统计（fire-and-forget，失败不影响下载）
  fireStat('download',bookId);
  // 走与正文同源的路径，离线版同样能下（file:// 下用 a[download] 触发）
  const a=document.createElement('a');
  a.href='data/corpus/'+bookId+'.json';
  a.download=(bookId+'.json');
  document.body.appendChild(a);
  a.click();
  setTimeout(()=>a.remove(),500);
}
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeBookDownload()});

// ===== 第79步：轻量统计上报（下载计数 + 页面 PV）=====
// 设计：前端 fire-and-forget 打信标，不存用户身份、不引第三方脚本。
// 线上事件入口 = Cloudflare Worker（STATS_ENDPOINT，见 source/stats-endpoint/），
//   它把事件 append 进仓库 data/stats/pending/<day>.json；GitHub Actions 每 30 分钟
//   把 pending/ 汇总成 data/stats/agg/（tools/aggregate_stats.py），Pages 静态公开 agg/，
//   顶栏「统计」面板直接读 agg/。
// 隐私：事件只有 {type, ts, day, bookId}，无 IP / cookie / 用户身份。
// 离线版（file://）与未配置 STATS_ENDPOINT 时静默跳过，绝不影响下载与阅读，也不留 console 报错。
(function(){
  if(!window.location||/^(file:)?$/.test(location.protocol))return;  // 仅 http(s)
  function UTCdayLocal(){
    const d=new Date();
    return d.getUTCFullYear()+'-'+String(d.getUTCMonth()+1).padStart(2,'0')+'-'+String(d.getUTCDate()).padStart(2,'0');
  }
  function send(type,payload){
    // 只有配了真实入口（.stats_endpoint → build 注入）才打；否则静默不发，
    // 这样未部署 serverless 时本地/线上都不会有 POST 报错。
    if(typeof STATS_ENDPOINT!=='string'||!STATS_ENDPOINT)return;
    try{
      // 兼容两种调用：fireStat('download',bookId) 传字符串，或 fireStat('download',{bookId}) 传对象。
      // Worker 从顶层 body.bookId 读取，所以这里把 bookId 同时提升到顶层。
      const p=(payload&&typeof payload==='object')?payload:{};
      const bid=(typeof payload==='string')?payload:(p.bookId||'');
      const body={type:type||'pv',ts:new Date().toISOString(),day:UTCdayLocal(),payload:p,bookId:bid};
      fetch(STATS_ENDPOINT,{method:'POST',body:JSON.stringify(body),headers:{'Content-Type':'application/json'},mode:'cors',keepalive:true}).catch(function(){});
    }catch(e){ /* 静默 */ }
  }
  window.fireStat=function(type,payload){ send(type,payload); };
  // 页面 PV：每次进页面报一次（未配入口时 send 是 no-op）
  send('pv',{});
})();
// 统计面板：顶栏「统计」按钮打开，读 data/stats/agg/*.json 汇总
async function openStatsPanel(){
  const m=$('stMask');if(!m)return;
  const body=$('stBody');if(body)body.textContent='正在拉取统计数据…';
  m.classList.add('on');
  // 取最近 14 天的 agg 文件 + 全量下载计数文件
  const dl=await fetchAgg('downloads');
  const days=[];
  for(let i=13;i>=0;i--){
    const d=new Date(Date.now()-i*864e5);
    const y=d.getUTCFullYear(),mo=String(d.getUTCMonth()+1).padStart(2,'0'),dd=String(d.getUTCDate()).padStart(2,'0');
    days.push(y+'-'+mo+'-'+dd);
  }
  let pv=0,dlCnt=0;
  const pvByDay={};
  await Promise.all(days.map(async(day)=>{
    const a=await fetchAgg(day);
    if(!a)return;
    pv+=(a.pv||0);
    pvByDay[day]=a.pv||0;
    dlCnt+=Object.keys(a.downloads||{}).reduce((s,k)=>s+(a.downloads[k]||0),0);
  }));
  const dlByName=dl&&dl.downloads?dl.downloads:{};
  if(body){
    let html='<h3>近 14 天</h3>';
    html+='<div class="st-row"><span>页面 PV</span><b>'+pv+'</b></div>';
    html+='<div class="st-row"><span>典籍下载（累计）</span><b>'+dlCnt+'</b></div>';
    const top=Object.entries(dlByName).sort((a,b)=>b[1]-a[1]).slice(0,10);
    if(top.length){
      html+='<h4>下载量 Top '+top.length+'</h4><table class="st-table"><thead><tr><th>典籍</th><th>次数</th></tr></thead><tbody>';
      top.forEach(([k,v])=>{html+='<tr><td>'+esc(k)+'</td><td>'+v+'</td></tr>'});
      html+='</tbody></table>';
    }else{
      html+='<p class="st-empty">暂无下载数据（统计由 GitHub Actions 每 30 分钟汇总一次，刚上线需稍候）。</p>';
    }
    html+='<p class="st-note">统计只记录次数，不含任何用户身份；数据存于本仓库 stats/agg/，可点开 JSON 自查。</p>';
    body.innerHTML=html;
  }
}
function closeStatsPanel(){const m=$('stMask');if(m)m.classList.remove('on')}
async function fetchAgg(name){
  try{
    const resp=await fetch('data/stats/agg/'+name+'.json');
    if(!resp.ok)return null;   // 404=该天/该文件还没生成，属正常，不当错误
    return await resp.json();
  }catch(e){return null}
}


$('q').addEventListener('input',doSearch);
$('q').addEventListener('keydown',e=>{if(e.key==='Enter')doSearch()});
$('b-ov').onclick=goOverview;
$('b-chain').onclick=renderChain;
$('b-gate').onclick=renderGate;
// 第7步：显示开关切换后重绘当前视图与详情面板
['d-py','d-fan','d-hl','d-bai','d-annot'].forEach(id=>{
  const el=$(id);if(!el)return;
  el.addEventListener('change',async ()=>{
    // 第48步：切到繁体时先把整句表拉进来，否则详情页文字只能用单字表兜底
    if(id==='d-fan'&&el.checked)await ensureFanSent();
    render();
    if(curNode)await showDetail(curNode);
    // 第48步：繁简/拼音会影响阅读面板的字体类与注音，必须重排
    if(curPTab==='read'&&curNode)renderReadView(curNode);
  });
});
// 第47步：高亮词类勾选变化 → 重排阅读面板
document.querySelectorAll('.hlk').forEach(el=>{
  el.addEventListener('change',()=>{
    HLMARKS=null;
    if(curPTab==='read'&&curNode)renderReadView(curNode);
  });
});

renderStats();renderTypeCaps();render();

// 右栏宽度拖拽
(function(){
  const res=$('resizer');const panel=$('panel');
  if(!res||!panel)return;
  let dragging=false, startX=0, startW=0;
  res.addEventListener('mousedown',e=>{
    dragging=true;startX=e.clientX;startW=panel.offsetWidth;
    document.body.style.cursor='col-resize';
    document.body.style.userSelect='none';
    e.preventDefault();
  });
  window.addEventListener('mousemove',e=>{
    if(!dragging)return;
    const dx=startX-e.clientX;
    const w=Math.max(280,Math.min(720,startW+dx));
    panel.style.width=w+'px';
  });
  window.addEventListener('mouseup',()=>{
    if(!dragging)return;
    dragging=false;
    document.body.style.cursor='';
    document.body.style.userSelect='';
  });
})();
</script>
</body></html>'''

html = HTML.replace('__DATA__', json.dumps(payload, ensure_ascii=False))
html = html.replace('__DISPLAY__', json.dumps(display, ensure_ascii=False, separators=(',', ':')))
open(OUT, 'w', encoding='utf-8').write(html)
print('已生成:', OUT)
print('字节:', os.path.getsize(OUT))
