# -*- coding: utf-8 -*-
"""產生 因子評分.html：模塊一 推薦大全、模塊二 種馬算分、模塊三 培育四選一。"""

import json
import os

from umalib import ui as _ui

BASE = os.path.dirname(os.path.abspath(__file__))
CSS_PATH = os.path.join(BASE, "_factor_page.css")
JS_PATH = os.path.join(BASE, "_factor_page.js")

CSS = r"""
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font-size:13.5px}
.wrap{max-width:1500px;margin:0 auto;padding:18px 20px 120px}
.ph{display:flex;flex-wrap:wrap;align-items:flex-end;gap:14px;border-bottom:1px solid var(--line);padding-bottom:12px}
.ph h1{margin:0;font-size:22px;letter-spacing:1px}
.ph h1 span{color:var(--gold)}
.ph .sub{color:var(--dim);font-size:12px;line-height:1.6}
.tabs{display:flex;gap:8px;margin-left:auto;flex-wrap:wrap}
.tabs button{height:32px;padding:0 15px;border-radius:9px;border:1px solid var(--line);background:var(--panel);
  color:var(--dim);font-size:13px;cursor:pointer;font-family:inherit}
.tabs button:hover{color:var(--txt);border-color:#3d4858}
.tabs button.on{background:rgba(232,195,119,.14);border-color:var(--gold);color:var(--gold)}
.pane{display:none;margin-top:16px}
.pane.on{display:block}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:var(--panel);border:1px solid var(--line);
  border-radius:12px;padding:10px 12px}
.bar label{display:flex;align-items:center;gap:6px;color:var(--dim);font-size:12px}
.bar input[type=text]{height:30px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:#0d1117;
  color:var(--txt);font-family:inherit;font-size:13px;width:150px;outline:none}
.bar input[type=text]:focus{border-color:var(--gold)}
.bar select{height:30px;border-radius:8px;border:1px solid var(--line);background:#0d1117;color:var(--txt);
  font-family:inherit;font-size:12.5px;padding:0 6px;max-width:230px}
.seg{display:flex;gap:4px;background:#0d1117;border:1px solid var(--line);border-radius:9px;padding:2px}
.seg button{height:26px;padding:0 10px;border:0;border-radius:7px;background:transparent;color:var(--dim);
  font-size:12.5px;cursor:pointer;font-family:inherit}
.seg button.on{background:rgba(232,195,119,.16);color:var(--gold)}
.seg button.on.s0{background:rgba(120,200,150,.16);color:#9fe0b4}
.ghost{height:28px;padding:0 11px;border-radius:8px;border:1px solid var(--line);background:transparent;
  color:var(--dim);font-size:12px;cursor:pointer;font-family:inherit}
.ghost:hover{color:var(--gold);border-color:var(--gold)}
.aptline{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}
.apt{display:inline-flex;align-items:center;gap:5px;padding:2px 8px;border-radius:999px;border:1px solid var(--line);
  font-size:11.5px;color:var(--dim);background:rgba(255,255,255,.02);cursor:pointer;transition:border-color .12s,color .12s}
.apt:hover{border-color:#4a5568;color:#e6ecf4}
.apt b{font-weight:600}
.apt.g5 b{color:#f0c46a}.apt.g4 b{color:#7fc98a}.apt.g3 b{color:#8fb8e8}.apt.g2 b{color:#b6a0d8}
.apt.g1 b{color:#8b96a5}.apt.g0 b{color:#6f5a5a}
.apt.hit{border-color:var(--gold);background:rgba(232,195,119,.10)}
.cols{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:14px}
@media(max-width:1200px){.cols{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:720px){.cols{grid-template-columns:1fr}}
.col{background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
.col>.ch{display:flex;align-items:center;gap:8px;padding:9px 12px;background:var(--panel2);border-bottom:1px solid var(--line)}
.col>.ch .dot{width:8px;height:8px;border-radius:50%}
.col>.ch h3{margin:0;font-size:13.5px}
.col>.ch em{font-style:normal;margin-left:auto;font-size:11px;color:var(--dim)}
.col.c-blue .dot{background:#5b8cc9}.col.c-red .dot{background:#c2543f}
.col.c-white .dot{background:#8b96a5}.col.c-green .dot{background:#4f9d6a}
.cl{padding:6px 8px 12px;overflow:auto;max-height:none}
.tier{margin:6px 0 4px;font-size:11px;color:var(--dim);letter-spacing:.5px;display:flex;align-items:center;gap:6px}
.tier b{display:inline-flex;align-items:center;justify-content:center;width:17px;height:17px;border-radius:5px;font-size:11px}
.tier.S b{background:rgba(232,195,119,.18);color:#f0c46a;border:1px solid rgba(232,195,119,.4)}
.tier.A b{background:rgba(79,157,106,.16);color:#8fd6a4;border:1px solid rgba(79,157,106,.36)}
.tier.B b{background:rgba(74,85,99,.2);color:var(--dim);border:1px solid rgba(74,85,99,.5)}
.it{display:flex;align-items:baseline;gap:7px;padding:4px 6px;border-radius:7px;font-size:12.5px}
.it:hover{background:rgba(255,255,255,.03)}
.it .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.it .own{font-size:10px;color:#8fd6a4;border:1px solid rgba(79,157,106,.4);border-radius:4px;padding:0 3px;line-height:14px}
/* 自有馬娘庫已有這匹：金框＋金底，讓「我有沒有這隻」一眼看出 */
.it.ownh{background:linear-gradient(90deg,rgba(201,162,39,.14),rgba(201,162,39,.03) 72%,transparent);
  box-shadow:inset 0 0 0 1px rgba(201,162,39,.48)}
.it.ownh .nm{color:#f2d9a0}
.it .owh{font-size:10px;color:#f0c46a;border:1px solid rgba(201,162,39,.45);border-radius:4px;
  padding:0 3px;line-height:14px;background:rgba(201,162,39,.10)}
.missbtn{background:none;border:1px solid #3a4656;color:var(--dim);font-size:10.5px;line-height:14px;
  border-radius:20px;padding:1px 7px;cursor:pointer;white-space:nowrap}
.missbtn:hover{border-color:#5b6b7e;color:#d5dee9}
.missbtn.on{border-color:rgba(201,162,39,.65);color:#f0c46a;background:rgba(201,162,39,.14)}
.it .st{color:#e8c377;font-size:10.5px;letter-spacing:-1px}
.it .sc{margin-left:auto;color:var(--dim);font-size:11px;font-variant-numeric:tabular-nums}
.it.b .nm{color:var(--dim)}
.it .why{display:none}
.it.open{background:rgba(255,255,255,.04)}
.it.open .why{display:block;flex-basis:100%;color:var(--dim);font-size:11px;padding-top:2px}
.empty{padding:22px 10px;text-align:center;color:var(--dim);font-size:12px}
/* 種馬 */
.std{display:grid;grid-template-columns:280px 1fr;gap:14px;margin-top:12px}
@media(max-width:1000px){.std{grid-template-columns:1fr}}
.plist{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:8px;max-height:calc(100vh - 210px);overflow:auto}
.pcard{padding:9px 10px;border-radius:9px;border:1px solid transparent;cursor:pointer;margin-bottom:6px}
.pcard:hover{background:rgba(255,255,255,.03)}
.pcard.on{background:rgba(232,195,119,.10);border-color:var(--gold)}
.pcard .pn{display:flex;align-items:baseline;gap:7px}
.pcard .pn b{font-size:13px}
.pcard .pn .sc{margin-left:auto;color:var(--gold);font-weight:600;font-variant-numeric:tabular-nums}
.pcard .pm{color:var(--dim);font-size:11px;margin-top:2px}
.pcard .papt{color:#6f7b89;font-size:10.5px;line-height:1.55;margin-top:3px;font-variant-numeric:tabular-nums}
.pcard .papt em{font-style:normal;color:#4e5866;margin:0 2px}
.pcard .papt .grp{white-space:nowrap}
.pcard .papt i{font-style:normal;color:#59636f}
.dapt{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0 2px}
.dapt span{font-size:10.5px;color:#8b96a5;border:1px solid #2b3440;border-radius:6px;padding:1px 6px;background:#141a22;font-variant-numeric:tabular-nums}
.dapt span b{color:#c8cfdd;margin-left:2px;font-weight:600}
.dapt span{cursor:pointer;transition:border-color .12s,color .12s}
.dapt span:hover{border-color:#4a5568;color:#e6ecf4}
.dapt span.hit:hover{border-color:#e8c377;color:#f3d79a}
.dapt span.hit{border-color:rgba(232,195,119,.55);color:#e8c377;background:rgba(232,195,119,.09)}
.dapt span.hit b{color:#e8c377}
.dapt .lb{color:#4e5866;border:none;background:none;padding:0 1px;cursor:default}
.pcard.todo{opacity:.65}
.detail{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;min-height:300px}
.dhead{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:10px}
.dhead h2{margin:0;font-size:16px}
.dhead .tag{font-size:11px;color:var(--dim);border:1px solid var(--line);border-radius:999px;padding:1px 8px}
.scores{display:flex;flex-wrap:wrap;gap:18px;margin:14px 0 6px}
.big{display:flex;flex-direction:column;gap:2px}
.big span{color:var(--dim);font-size:11.5px}
.big b{font-size:26px;font-variant-numeric:tabular-nums;line-height:1.1}
.big b i{font-style:normal;font-size:12px;color:var(--dim);margin-left:2px}
.bars{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0}
@media(max-width:760px){.bars{grid-template-columns:repeat(2,1fr)}}
.br{background:var(--panel2);border:1px solid var(--line);border-radius:9px;padding:8px 10px}
.br .tl{display:flex;justify-content:space-between;font-size:11.5px;color:var(--dim)}
.br .tl b{color:var(--txt);font-size:12.5px}
.br .rail{height:5px;border-radius:3px;background:#0d1117;margin-top:6px;overflow:hidden}
.br .rail i{display:block;height:100%;border-radius:3px}
.br.b1 .rail i{background:#5b8cc9}.br.b2 .rail i{background:#c2543f}
.br.b3 .rail i{background:#8b96a5}.br.b4 .rail i{background:#4f9d6a}
.gen{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 10px}
.gen .g{font-size:11.5px;color:var(--dim);background:var(--panel2);border:1px solid var(--line);
  border-radius:999px;padding:2px 9px}
.gen .g b{color:var(--txt);font-weight:600}
.issues{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0}
@media(max-width:1100px){.issues{grid-template-columns:repeat(2,1fr)}}
@media(max-width:640px){.issues{grid-template-columns:1fr}}
.iss{border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:var(--panel2)}
.iss h4{margin:0 0 4px;font-size:12px;display:flex;gap:6px;align-items:center}
.iss h4 i{font-style:normal;font-size:10.5px;color:var(--dim);font-weight:400;margin-left:auto}
.iss ul{margin:0;padding-left:14px;color:var(--dim);font-size:11.5px;line-height:1.7}
.iss.k1 h4{color:#e8c377}.iss.k2 h4{color:#f0a08a}.iss.k3 h4{color:#9dc0ec}.iss.k4 h4{color:#b6a0d8}
.ftab{width:100%;border-collapse:collapse;margin-top:8px;font-size:12.5px}
.ftab th{text-align:left;color:var(--dim);font-weight:600;font-size:11px;padding:5px 8px;border-bottom:1px solid var(--line)}
.ftab td{padding:4px 8px;border-bottom:1px solid rgba(38,45,56,.6)}
.ftab tr:hover td{background:rgba(255,255,255,.02)}
.ftab .src{color:var(--dim);font-size:11.5px}
.ftab .st{color:#e8c377;letter-spacing:-1px}
.ftab .v{text-align:right;font-variant-numeric:tabular-nums}
.ftab .bad{color:#f0a08a}
.ftab .ok{color:#8fd6a4}
/* 四選一 */
.pick{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:12px}
@media(max-width:900px){.pick{grid-template-columns:1fr}}
.box{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 12px;position:relative}
.box.act{border-color:var(--gold);box-shadow:0 0 0 1px rgba(232,195,119,.25) inset}
.box .bh{display:flex;align-items:center;gap:8px;margin-bottom:6px}
.box .bh b{font-size:13px}
.box .bh em{font-style:normal;font-size:11px;color:var(--dim)}
.box .bh .clr{margin-left:auto}
.drop{border:1px dashed #33404f;border-radius:9px;padding:10px;text-align:center;color:var(--dim);font-size:11.5px;
  cursor:pointer;transition:.15s;min-height:52px;display:flex;align-items:center;justify-content:center;gap:6px;flex-wrap:wrap}
.drop:hover,.box.act .drop{border-color:var(--gold);color:var(--gold)}
.drop.armed{border-color:var(--gold);background:rgba(232,195,119,.06)}
.stagepics{display:flex;flex-wrap:wrap;gap:6px;margin-top:7px}
.stagepics .th{position:relative;width:52px;height:70px;border-radius:6px;overflow:hidden;border:1px solid var(--line)}
.stagepics .th img{width:100%;height:100%;object-fit:cover;display:block}
.stagepics .th i{position:absolute;top:0;right:0;width:15px;height:15px;line-height:14px;text-align:center;
  background:rgba(0,0,0,.65);color:#ddd;font-style:normal;font-size:11px;cursor:pointer}
.madd{display:flex;gap:5px;margin-top:7px;align-items:center}
.madd select,.madd input{height:24px;border-radius:6px;border:1px solid var(--line);background:#0d1117;
  color:var(--txt);font-size:11.5px;font-family:inherit;padding:0 5px;min-width:0}
.madd input{flex:1;min-width:70px}
.res{margin-top:8px;display:flex;flex-direction:column;gap:3px}
.res .ri{display:flex;align-items:center;gap:6px;font-size:12px}
.res .ri .k{width:16px;height:16px;border-radius:4px;font-size:10px;display:flex;align-items:center;justify-content:center;color:#0d1117;font-weight:700}
.res .ri .k.蓝{background:#8fb8e8}.res .ri .k.红{background:#e08a76}
.res .ri .k.白{background:#c3ccd8}.res .ri .k.绿{background:#8fd6a4}
.res .ri select{height:22px;border-radius:5px;border:1px solid var(--line);background:#0d1117;color:var(--txt);font-size:11px}
.res .ri .del{margin-left:auto;color:var(--dim);cursor:pointer;font-size:12px}
.res .ri .del:hover{color:#f0a08a}
.res .ri .dup{font-size:10.5px;color:#c79a4b}
.res .none{color:var(--dim);font-size:11.5px}
.actbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:14px;background:var(--panel);
  border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.btn{height:32px;padding:0 16px;border-radius:9px;border:1px solid var(--gold);background:rgba(232,195,119,.16);
  color:var(--gold);font-size:13px;cursor:pointer;font-family:inherit}
.btn:hover{background:rgba(232,195,119,.26)}
.btn[disabled]{opacity:.45;cursor:default}
.verdict{margin-top:12px;border-radius:12px;padding:12px 14px;border:1px solid rgba(232,195,119,.4);
  background:linear-gradient(180deg,rgba(232,195,119,.12),rgba(24,29,37,.9));display:none}
.verdict.on{display:block}
.verdict h3{margin:0 0 4px;font-size:14px;color:var(--gold)}
.verdict .vb{color:var(--txt);font-size:13px}
.verdict .vd{margin-top:6px;color:var(--dim);font-size:12px;line-height:1.8}
.ranked{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:10px}
@media(max-width:900px){.ranked{grid-template-columns:repeat(2,1fr)}}
.rk{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:9px 10px}
.rk.first{border-color:var(--gold);background:rgba(232,195,119,.10)}
.rk .rh{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--dim)}
.rk .rh b{color:var(--txt);font-size:12.5px}
.rk .rh .no{margin-left:auto;font-size:11px;color:var(--dim)}
.rk .rv{font-size:21px;font-weight:600;font-variant-numeric:tabular-nums;margin:2px 0}
.rk.first .rv{color:var(--gold)}
.rk .rd{color:var(--dim);font-size:11.5px;line-height:1.7}
.note{margin-top:14px;color:var(--dim);font-size:11.5px;line-height:1.9;border-top:1px solid var(--line);padding-top:10px}
.note b{color:var(--txt)}
details.rules{margin-top:12px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:0 12px}
details.rules summary{cursor:pointer;padding:9px 0;color:var(--dim);font-size:12px}
details.rules summary:hover{color:var(--gold)}
details.rules .rb{color:var(--dim);font-size:12px;line-height:1.9;padding-bottom:10px}
details.rules .rb code{background:#0d1117;border:1px solid #232c38;border-radius:4px;padding:0 4px;color:#c8d4e4}

/* ---------- Q17 馬娘選取器（下拉＋頭像浮層） ---------- */
.pk{position:relative}
.pkb{display:flex;align-items:center;gap:8px;height:34px;padding:0 10px 0 4px;border-radius:10px;
  border:1px solid var(--line);background:#0d1117;color:var(--txt);cursor:pointer;font-family:inherit}
.pkb:hover{border-color:var(--gold)}
.pkb img{width:26px;height:26px;border-radius:7px;object-fit:cover;background:#161c24}
.pkb b{font-size:12.5px;font-weight:600}
.pkb em{font-style:normal;color:var(--dim);font-size:11px}
.pkb i{margin-left:auto;padding-left:8px;color:var(--dim);font-style:normal;font-size:10px}
.pkw{position:absolute;z-index:60;top:39px;left:0;width:min(700px,90vw);background:#11161d;
  border:1px solid #2b3644;border-radius:12px;box-shadow:0 18px 44px rgba(0,0,0,.6);display:none;padding:10px}
.pkw.on{display:block}
.pks{display:flex;gap:8px;align-items:center;margin-bottom:8px;flex-wrap:wrap}
.pks input.pkq{flex:1;min-width:180px;height:30px;border-radius:8px;border:1px solid var(--line);
  background:#0d1117;color:var(--txt);padding:0 10px;font-family:inherit;font-size:12.5px}
.pks input.pkq:focus{border-color:var(--gold);outline:none}
.pkg{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:5px;max-height:330px;overflow:auto}
.pki{display:flex;gap:7px;align-items:center;padding:4px;border-radius:8px;cursor:pointer;border:1px solid transparent}
.pki:hover{background:rgba(255,255,255,.05)}
.pki.on{border-color:var(--gold);background:rgba(232,195,119,.10)}
.pki img{width:34px;height:34px;border-radius:8px;object-fit:cover;background:#161c24;flex:0 0 auto}
.pki .t{min-width:0;display:flex;flex-direction:column;line-height:1.35}
.pki .t b{font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pki .t em{font-style:normal;font-size:10.5px;color:var(--dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pkg .none{grid-column:1/-1;padding:18px;text-align:center;color:var(--dim);font-size:12px}

/* ---------- Q21 推薦列：類別入列、四色欄頭、S/A/B 篩選 ---------- */
.it .kd{font-size:10px;color:#7f8b9a;border:1px solid var(--line);border-radius:4px;padding:0 3px;line-height:14px;flex:0 0 auto}
.it .ow{font-size:10.5px;color:#8fd6a4;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:110px}
.col.c-blue>.ch{background:linear-gradient(90deg,rgba(91,140,201,.24),var(--panel2))}
.col.c-red>.ch{background:linear-gradient(90deg,rgba(194,84,63,.24),var(--panel2))}
.col.c-white>.ch{background:linear-gradient(90deg,rgba(139,150,165,.22),var(--panel2))}
.col.c-green>.ch{background:linear-gradient(90deg,rgba(79,157,106,.24),var(--panel2))}
.col>.ch h3.cb{color:#a8c8ee}.col.c-red>.ch h3{color:#eaa595}
.col.c-white>.ch h3{color:#c3ccd8}.col.c-green>.ch h3{color:#9fd8b2}
.fbar{display:flex;gap:3px;margin-left:8px}
.fbar button{height:20px;padding:0 7px;border-radius:6px;border:1px solid var(--line);background:transparent;
  color:var(--dim);font-size:10.5px;cursor:pointer;font-family:inherit}
.fbar button.on{background:rgba(232,195,119,.16);border-color:rgba(232,195,119,.5);color:var(--gold)}
.hid{display:none!important}
.sep{margin:8px 2px 4px;border-top:1px dashed #2b3644;padding-top:6px;color:var(--dim);font-size:10.5px;letter-spacing:.5px}

/* ---------- Q19 因子說明浮層 ---------- */
.ftip{position:fixed;z-index:95;max-width:330px;background:#0b1016;border:1px solid #33404f;border-radius:9px;
  padding:7px 9px;font-size:11.5px;color:#c7d2df;line-height:1.65;display:none;box-shadow:0 12px 30px rgba(0,0,0,.55)}
.ftip.on{display:block}
.ftip b{color:#e8c377;font-weight:600}
.ftip .ft{color:#7f8b9a;font-size:10.5px;margin-top:2px}
.ftip .ftow{color:#8fd6a4;font-size:10.5px;margin-top:4px;border-top:1px solid #24303d;padding-top:4px}

/* ---------- Q22 種馬列表：頭像＋搜尋 ---------- */
.plist .qbox{position:sticky;top:0;z-index:2;background:var(--panel);padding:2px 2px 7px}
.plist .qbox input{width:100%;height:28px;border-radius:7px;border:1px solid var(--line);background:#0d1117;
  color:var(--txt);padding:0 9px;font-family:inherit;font-size:12px}
.plist .qbox input:focus{border-color:var(--gold);outline:none}
.pcard .pn img{width:30px;height:30px;border-radius:8px;object-fit:cover;background:#161c24;flex:0 0 auto}
.pcard .pn .txt{min-width:0;display:flex;flex-direction:column;line-height:1.35}
.pcard .pn .txt b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pcard .pn .txt em{font-style:normal;font-size:10.5px;color:var(--dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

/* ---------- Q23 四色並排因子欄 ---------- */
.fcols{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:12px 0 4px}
@media(max-width:900px){.fcols{grid-template-columns:repeat(2,minmax(0,1fr))}}
.fcol{border:1px solid var(--line);border-radius:10px;background:var(--panel2);overflow:hidden}
.fcol>.fh{display:flex;align-items:center;gap:6px;padding:6px 9px;font-size:11.5px;border-bottom:1px solid var(--line)}
.fcol>.fh b{font-size:12px}
.fcol>.fh em{font-style:normal;margin-left:auto;color:var(--dim);font-size:10.5px}
.fcol.k1>.fh{background:rgba(91,140,201,.16);color:#a8c8ee}
.fcol.k2>.fh{background:rgba(194,84,63,.16);color:#eaa595}
.fcol.k3>.fh{background:rgba(139,150,165,.14);color:#c3ccd8}
.fcol.k4>.fh{background:rgba(79,157,106,.16);color:#9fd8b2}
.fcol .fbody{max-height:290px;overflow:auto;padding:3px 0}
.fxr{display:flex;align-items:baseline;gap:5px;padding:2px 8px;font-size:11.5px;border-bottom:1px solid rgba(38,45,56,.45)}
.fxr:hover{background:rgba(255,255,255,.03)}
.fxr .nm{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fxr .st{color:#e8c377;font-size:9.5px;letter-spacing:-1px;flex:0 0 auto}
.fxr .v{margin-left:auto;color:var(--txt);font-variant-numeric:tabular-nums;flex:0 0 auto}
.fxr .src{flex:0 0 auto;color:#6d7b8a;font-size:10px}
.fxr.own{background:rgba(79,157,106,.07)}
.fxr.own .nm{color:#9fd8b2}
.fcol .fbody .none{padding:14px 8px;color:var(--dim);font-size:11px;text-align:center}

/* ---------- Q24 價值分析（四段環形） ---------- */
.valrow{display:flex;align-items:center;gap:14px;margin:12px 0;padding:10px 12px;border:1px solid var(--line);
  border-radius:11px;background:var(--panel2)}
.donut{width:78px;height:78px;border-radius:50%;position:relative;flex:0 0 auto;
  -webkit-mask:radial-gradient(circle,transparent 24px,#000 25px);mask:radial-gradient(circle,transparent 24px,#000 25px)}
.valrow .vtxt{min-width:0}
.valrow .vt{display:flex;flex-wrap:wrap;gap:10px;font-size:11.5px;color:var(--dim)}
.valrow .vt span{display:inline-flex;align-items:center;gap:4px}
.valrow .vt i{width:8px;height:8px;border-radius:2px;display:inline-block}
.valrow .vadv{margin-top:4px;font-size:12px;color:var(--txt);line-height:1.7}
.valrow .vadv b{color:var(--gold)}

/* ---------- Q25 五檔分級 ---------- */
.band{display:inline-flex;align-items:center;gap:4px;font-size:11px;border-radius:6px;padding:1px 7px;
  border:1px solid var(--line);vertical-align:middle;margin-left:6px}
.band.t5{background:linear-gradient(90deg,rgba(232,195,119,.30),rgba(143,214,164,.28),rgba(143,184,232,.28),rgba(214,143,208,.26));
  border-color:rgba(232,195,119,.5);color:#fff}
.band.t4{background:rgba(232,195,119,.18);border-color:rgba(232,195,119,.45);color:#f0c46a}
.band.t3{background:rgba(143,184,232,.16);border-color:rgba(143,184,232,.4);color:#a8c8ee}
.band.t2{background:rgba(109,123,138,.18);border-color:#3a4552;color:#9aa8b8}
.band.t1{background:rgba(140,52,52,.25);border-color:rgba(180,70,70,.5);color:#e8a0a0}

/* ---------- Q26 四選一左色條 ---------- */
.res .ri{position:relative;padding-left:8px}
.res .ri::before{content:'';position:absolute;left:0;top:2px;bottom:2px;width:3px;border-radius:2px;background:#39424e}
.res .ri.kc1::before{background:#5b8cc9}.res .ri.kc2::before{background:#c2543f}
.res .ri.kc3::before{background:#9aa5b3}.res .ri.kc4::before{background:#4f9d6a}
.res .ri .k.青{background:#8fb8e8;color:#0d1117}.res .ri .k.赤{background:#e08a76;color:#0d1117}
.res .ri .k.白{background:#c3ccd8;color:#0d1117}.res .ri .k.綠{background:#8fd6a4;color:#0d1117}
"""

JS = r"""
(function(){
var D = window.__FD__;
var R = D.rules, W = R.四色權重, SC = R.星級曲線, UNIT = R.單位基礎分, TH = R.分檔門檻;
var K = R.對位係數;
var GRADE = {S:5,A:4,B:3,C:2,D:1,E:0.5,F:0.2,G:0.1};
var AG = {'-':0};
var APTS = ['草地','沙地','短距離','一哩','中距離','長距離','領頭','前列','居中','後追'];
var DISTS = ['短距離','一哩','中距離','長距離'];
var STYLES = ['領頭','前列','居中','後追'];
var GROUNDS = ['草地','沙地'];
var ATTRS = ['速度','持久力','力量','意志力','智力'];
var H = D.horses, WHITE = D.white, GREEN = D.green || {};
/* 自有馬娘庫（馬娘庫.json）已持有的角色：綠欄用金框標「已有」，方便挑目標去練 */
var OWN = {};
(D.owned || []).forEach(function (x) { OWN[String(x.id != null ? x.id : x)] = x; });
var AVA = function(cid){ return 'uma_assets/' + cid + '.png'; };
var COLORCLS = {'青':1,'赤':2,'白':3,'綠':4};
var HIDX = {};
H.forEach(function(h){ HIDX[h.card_id] = h; });

function $(id){ return document.getElementById(id); }
function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
function f1(n){ return (Math.round(n*10)/10).toFixed(1); }
function starCurve(s){ return SC[String(s||1)] || 0.4; }
function gr(g){ return GRADE[g] == null ? 0 : GRADE[g]; }
function stars(n){ var s=''; for(var i=0;i<(n||0);i++) s+='★'; return s; }
function tierOf(score, top){ if(score>=TH.S && score>=top*0.86) return 'S'; if(score>=TH.A) return 'A'; return 'B'; }
function aptTier(g){ return gr(g)>=4?'S':gr(g)>=3?'A':'B'; }

function matchK(tags, tgt){
  var k = 1, spec = 0;
  if(tags.距離 && tags.距離.length){ spec=1; if(tags.距離.indexOf(tgt.距離)<0) k *= K.距離不合; }
  if(tags.腳質 && tags.腳質.length){ spec=1; if(tags.腳質.indexOf(tgt.腳質)<0) k *= K.腳質不合; }
  if(tags.場地 && tags.場地.length){ spec=1; if(tags.場地.indexOf(tgt.場地)<0) k *= K.場地不合; }
  if(!spec) k *= K.通用;
  return k;
}

/* ---------- 單因子分數（0–100，不含四色權重） ---------- */
function whiteScore(name, tgt){
  var w = WHITE[name];
  if(!w) return {q:22, unknown:true, kind:'', why:'不在白因子池，按最低值計'};
  var k = tgt ? matchK(w.tags, tgt) : 1;
  var why = [];
  if(w.tags.距離.length) why.push('限定'+w.tags.距離.join('／'));
  if(w.tags.腳質.length) why.push('限定'+w.tags.腳質.join('／'));
  if(w.tags.場地.length) why.push('限定'+w.tags.場地.join('／'));
  why.push(kindLabel(w.kind));
  if(k<K.通用+0.001 && k<1) why.push('與當前目標不合，折價');
  return {q: w.base * k, kind: w.kind, k:k, why: why.join('・'), base:w.base};
}
function kindLabel(k){ return {'速度':'速度系','加速':'加速系','回復':'回復系','持久力':'持久力系','力量':'力量系',
  '意志力':'意志力系','智力':'智力系','走位':'走位系','視野':'視野系','干擾':'干擾系','速度上限':'速度上限'}[k] || '其他'; }

/* ---------- 綠（固有）因子：本身價值取自技能效果，粗篩按距離／腳質／場地 ---------- */
function greenScore(name, tgt){
  var g = GREEN[name];
  if(!g) return {q:55, k:1, why:'不在固有池，按中間值計', base:55, unknown:true};
  var k = tgt ? matchK(g.tags, tgt) : 1;
  var why = [];
  if(g.tags.距離.length) why.push('限'+g.tags.距離.join('/'));
  if(g.tags.腳質.length) why.push('限'+g.tags.腳質.join('/'));
  if(g.tags.場地.length) why.push('限'+g.tags.場地.join('/'));
  why.push(kindLabel(g.kind));
  if(tgt && k < K.通用 - 0.001) why.push('與目標不合，折價');
  return {q: g.base * k, k: k, why: why.join('・'), base: g.base, desc: g.desc || ''};
}
/* 粗篩口徑（Q20 選 A）：目標距離／腳質／場地，該馬任一項適性低於 B 就刷掉 */
function greenGate(h2, tgt){
  if(!tgt) return true;
  var apt = h2.aptitude || {};
  var keys = [tgt.距離, tgt.腳質, tgt.場地];
  for(var i=0;i<keys.length;i++){ if(gr(apt[keys[i]]) < 3) return false; }
  return true;
}

/* ---------- Q19 因子說明浮層（懸停即出，桌面用） ---------- */
var FTIP = null;
function tipEl(){
  if(!FTIP){ FTIP = document.createElement('div'); FTIP.className = 'ftip'; document.body.appendChild(FTIP); }
  return FTIP;
}
function showTip(el, x, y){
  var d = el.getAttribute('data-fd'); if(!d) return;
  var t = tipEl();
  var nm = el.getAttribute('data-fn') || '';
  var ow = el.getAttribute('data-ow') || '';
  t.innerHTML = (nm? '<b>'+esc(nm)+'</b><br>' : '') + esc(d)
              + (ow? '<div class="ftow">來源：'+esc(ow)+'</div>' : '');
  t.classList.add('on');
  var w = 330, h = t.offsetHeight || 60;
  var px = Math.min(Math.max(8, x + 14), window.innerWidth - w - 12);
  var py = (y + 18 + h > window.innerHeight) ? Math.max(8, y - h - 12) : y + 18;
  t.style.left = px + 'px'; t.style.top = py + 'px';
}
function hideTip(){ if(FTIP) FTIP.classList.remove('on'); }
document.addEventListener('mouseover', function(e){
  var el = e.target.closest ? e.target.closest('[data-fd]') : null;
  if(el) showTip(el, e.clientX, e.clientY); else hideTip();
});
document.addEventListener('mouseout', function(e){
  var el = e.target.closest ? e.target.closest('[data-fd]') : null;
  if(el) hideTip();
});
window.addEventListener('scroll', hideTip, true);

function blueScore(attr, tgt){
  if(!tgt) return {q: 80, why: '不計目標的平均權重'};
  var w = (D.blue[tgt.距離]||{})[tgt.腳質] || {};
  var x = w[attr] == null ? 0.3 : w[attr];
  return {q: 100*x, why: tgt.距離+'・'+tgt.腳質+' 需求權重 '+x.toFixed(2)};
}
function redScore(item, h, tgt){
  var g = (h.aptitude||{})[item] || '-';
  var inT = !!tgt && (item===tgt.距離 || item===tgt.腳質 || item===tgt.場地);
  var can3 = gr(g) >= 4;
  var q = inT ? (can3?100:74) : (gr(g)>=4?56:gr(g)>=3?30:8);
  var why = [];
  if(inT) why.push('當前目標需要的適性');
  else if(gr(g)>=4) why.push('適性 '+g+'，可當備用');
  else why.push('適性 '+g+'，凹了也難上 3★');
  if(!can3) why.push('適性未達 A，最高 2★');
  return {q:q, can3:can3, why: why.join('・')};
}

/* ---------- 推薦引擎 ---------- */
function recommend(h, tgt, opts){
  opts = opts || {};
  var lim = opts.all ? 60 : 7;
  var out = {blue:[], red:[], white:[], green:[], greenOwn:[]};

  var bl = ATTRS.map(function(a){ var s = blueScore(a, tgt); return {name:a, q:s.q, star:3, kind:'屬性', why:s.why, desc:'青因子：'+s.why}; });
  bl.sort(function(a,b){ return b.q-a.q; });
  bl.forEach(function(x, i){ x.tier = i<2 ? 'S' : (i<4 ? 'A' : 'B'); if(i>=4) x.star=2; });
  out.blue = bl;
  APTS.forEach(function(a){
    var s = redScore(a, h, tgt);
    out.red.push({name:a, q:s.q, star: s.can3?3:2, kind:'適性', why:s.why, desc:'赤因子：'+s.why, tier: tierOf(s.q, 100)});
  });
  out.red.forEach(function(x){ if(x.q>=74) x.tier='S'; else if(x.q>=50) x.tier='A'; else x.tier='B'; });

  var ownNames = [];
  (h.innate||[]).concat(h.awaken||[]).concat(h.event||[]).forEach(function(n){ if(WHITE[n] && ownNames.indexOf(n)<0) ownNames.push(n); });
  var cand = {};
  ownNames.forEach(function(n){
    var s = whiteScore(n, tgt);
    cand[n] = {name:n, q: Math.min(99.9, s.q*1.04+3), own:true, kind:'技能',
               why:'此馬自帶，育成時可直接凹・'+s.why, desc: (WHITE[n]||{}).desc || '', star:3};
  });
  Object.keys(WHITE).forEach(function(n){
    if(cand[n]) return;
    var w = WHITE[n], k = matchK(w.tags, tgt);
    if(k < 0.9) return;                       /* 對位不合的不進推薦池 */
    if(w.base < 45) return;                    /* 低價值白因子不進 S/A 池 */
    cand[n] = {name:n, q: w.base*k, own:false, kind: kindLabel(w.kind), why: kindLabel(w.kind)+'・'+w.base,
               desc: w.desc || '', star:3};
  });
  var ws = Object.keys(cand).map(function(k){ return cand[k]; });
  ws.sort(function(a,b){ return b.q - a.q; });
  var topW = ws.length ? ws[0].q : 100;
  ws.forEach(function(x){
    if(x.own){ x.tier = x.q>=TH.A ? 'S' : (x.q>=26 ? 'A' : 'B'); }
    else { x.tier = x.q>=TH.S ? (x.q>=topW*0.9?'S':'A') : (x.q>=TH.A?'A':'B'); }
  });
  out.white = ws;

  /* 綠：自馬固有單列、保留、不計分；其餘按距離／腳質／場地粗篩後比效果 */
  out.greenOwn = (h.unique||[]).map(function(n){
    var g = GREEN[n] || {};
    return {name:n, star:3, why:'自馬固有・保留不計分', desc: g.desc || '自馬固有技能，只能靠血統繼承'};
  });
  var seenG = {};
  H.forEach(function(h2){
    if(h2.card_id === h.card_id) return;
    if(!greenGate(h2, tgt)) return;
    (h2.unique||[]).forEach(function(n){
      var g = GREEN[n];
      if(!g) return;
      var s = greenScore(n, tgt);
      if(tgt && s.k < 0.85) return;
      var q = Math.min(99, s.q);
      if(seenG[n] && seenG[n].q >= q) return;
      var _own = OWN[String(h2.card_id)];
      seenG[n] = {name:n, q:q, star:3, own:false, kind:'固有', owner:h2,
                  ownerFull: h2.name + (h2.title? ' '+h2.title : ''),
                  ownHorse: !!_own, ownedStar: _own ? (_own.star_now || 0) : 0,
                  ownedFull: _own ? (_own.full || _own.name || '') : '',
                  why: s.why + '・' + h2.name + (h2.title? ' '+h2.title : '') + (_own ? '（自有・已有）' : ''),
                  desc:g.desc||'',
                  tier: q>=TH.S ? 'S' : (q>=TH.A ? 'A' : 'B')};
    });
  });
  out.green = Object.keys(seenG).map(function(k){ return seenG[k]; });

  ['blue','red','white','green'].forEach(function(c){
    out[c].sort(function(a,b){
      /* 綠欄同分時，自有的排前面（有馬就能直接開練） */
      if(c==='green' && !!b.ownHorse !== !!a.ownHorse) return (b.ownHorse?1:0)-(a.ownHorse?1:0);
      return (b.q - a.q);
    });
    var keep = [], cnt = {S:0,A:0,B:0};
    out[c].forEach(function(x){
      var cap = c==='red'||c==='blue' ? 60 : lim;
      if(cnt[x.tier] >= (x.tier==='B'? 6 : cap)) return;
      cnt[x.tier]++; keep.push(x);
    });
    out[c] = keep;
  });
  return out;
}

/* ---------- 渲染推薦 ---------- */
var recH = null, recTgt = null, recAll = false, recMiss = false, recTier = {S:1, A:1, B:1};
function recRow(x, t){
  return '<div class="it '+(t==='B'?'b':'')+(x.ownHorse?' ownh':'')+'" data-tier="'+t+'" data-why="'+esc(x.why||'')+'"'
       + ' data-fd="'+esc(x.desc||x.why||'')+'" data-fn="'+esc(x.name)+'"'
       + (x.ownerFull? ' data-ow="'+esc(x.ownerFull)+'"' : '')+'>'
       + '<span class="nm">'+esc(x.name)+'</span>'
       /* 綠欄整欄都是固有，逐列再標「固有」是多餘雜訊，直接不畫 */
       + (x.kind && x.kind!=='固有'? '<span class="kd">'+esc(x.kind)+'</span>' : '')
       + (x.own? '<span class="own">自帶</span>' : '')
       + (x.owner? '<span class="ow">'+esc(x.owner.name)+'</span>' : '')
       + (x.ownHorse? '<span class="owh" title="自有馬娘庫已有：'+esc(x.ownedFull||'')+(x.ownedStar?('（'+x.ownedStar+'★）'):'')+'，可直接開練">已有</span>' : '')
       + '<span class="st">'+stars(x.star)+'</span>'
       + '<span class="sc">'+f1(x.q)+'</span>'
       + '<div class="why"></div></div>';
}
function recTiered(list){
  var inner = '';
  ['S','A','B'].forEach(function(t){
    var arr = list.filter(function(x){ return x.tier===t; });
    if(!arr.length) return;
    inner += '<div class="tier '+t+'"><b>'+t+'</b>'+ (t==='S'?'主優先':t==='A'?'次優先':'不建議主動凹')
           + '<span style="margin-left:auto">'+arr.length+'</span></div>';
    arr.forEach(function(x){ inner += recRow(x, t); });
  });
  return inner || '<div class="empty">此色暫無建議</div>';
}
function renderRec(){
  if(!recH) return;
  var groups = recommend(recH, recTgt, {all:recAll});
  var map = {blue:['c-blue','青','屬性因子'], red:['c-red','赤','適性因子'],
             white:['c-white','白','技能因子'], green:['c-green','綠','固有因子']};
  var html = '';
  ['blue','red','white','green'].forEach(function(c){
    var m = map[c], list = groups[c], inner = '';
    if(c!=='green'){
      inner = recTiered(list);
    } else {
      inner = (groups.greenOwn.length
        ? '<div class="sep">自馬固有（保留・不計分）</div>'
          + groups.greenOwn.map(function(x){
              return '<div class="it" data-why="'+esc(x.why)+'" data-fd="'+esc(x.desc)+'" data-fn="'+esc(x.name)+'">'
                   + '<span class="nm">'+esc(x.name)+'</span><span class="kd">自馬</span>'
                   + '<span class="st">'+stars(3)+'</span><span class="sc">—</span><div class="why"></div></div>';
            }).join('')
        : '')
        + '<div class="sep" style="display:flex;align-items:baseline;gap:6px">'
        + '<span style="flex:1 1 auto;min-width:0">其他馬娘固有</span>'
        + '<span style="flex:0 0 auto;display:flex;align-items:baseline;gap:5px">'
        + '<span style="color:#c9a227;font-size:10.5px;white-space:nowrap" title="金框＋「已有」＝自有馬娘庫有這件衣裝；數字是已有／本批總數">已有 '
        + list.filter(function(x){ return x.ownHorse; }).length + '/' + list.length + '</span>'
        + '<button class="missbtn'+(recMiss?' on':'')+'" title="只列自有馬娘庫還沒有的（要另外取得才能凹）">只看缺 '
        + list.filter(function(x){ return !x.ownHorse; }).length + '</button></span></div>'
        + (function(){
            var show = recMiss ? list.filter(function(x){ return !x.ownHorse; }) : list;
            if(!show.length) return '<div class="empty">'+(recMiss && list.length? '這一批你全都有了，沒有缺的' : '粗篩後沒有合適的綠因子')+'</div>';
            return recTiered(show);
          })();
    }
    html += '<div class="col '+m[0]+'"><div class="ch"><span class="dot"></span><h3>'+m[1]+'</h3><em>'+m[2]+'</em></div>'
          + '<div class="cl">'+inner+'</div></div>';
  });
  $('recCols').innerHTML = html;
  [].forEach.call($('recCols').querySelectorAll('.it'), function(el){
    el.addEventListener('click', function(){
      var w = el.querySelector('.why');
      if(!w) return;
      if(!w.textContent) w.textContent = el.getAttribute('data-why') || '';
      el.classList.toggle('open');
    });
  });
  var mb = $('recCols').querySelector('.missbtn');
  if(mb) mb.addEventListener('click', function(){ recMiss = !recMiss; renderRec(); });
  applyTier();
  $('recHint').textContent = recH.name + ' ／ ' + recTgt.距離 + '・' + recTgt.腳質 + '・' + recTgt.場地;
}
function applyTier(){
  [].forEach.call($('recCols').querySelectorAll('.it[data-tier]'), function(el){
    el.classList.toggle('hid', !recTier[el.getAttribute('data-tier')]);
  });
}

/* 資質全貌：場地｜距離｜腳質，左側清單走純文字、詳情走晶片 */
var APT_G = [['草地','沙地'],['短距離','一哩','中距離','長距離'],['領頭','前列','居中','後追']];
function aptDim(a){
  if(a==='草地' || a==='沙地') return '場地';
  if(a==='領頭' || a==='前列' || a==='居中' || a==='後追') return '腳質';
  return '距離';
}
function aptText(apt){
  var SHORT = {'短距離':'短距','中距離':'中距','長距離':'長距'};
  return APT_G.map(function(g){
    return '<span class="grp">' + g.map(function(a){
      var v = (apt||{})[a] || '-';
      return '<i>'+(SHORT[a]||a)+'</i> '+v;
    }).join('・') + '</span>';
  }).join(' <em>｜</em> ');
}
function aptChipsHTML(apt, tgt){
  return APT_G.map(function(g){
    var dim = aptDim(g[0]);
    return g.map(function(a){
      var v = (apt||{})[a] || '-';
      var hit = tgt && (a===tgt.距離||a===tgt.腳質||a===tgt.場地);
      return '<span class="'+(hit?'hit':'')+'" data-apt="'+a+'" data-dim="'+dim+'" title="點擊把「'+dim+'」目標設為 '+a+'">'+a+'<b>'+v+'</b></span>';
    }).join('');
  }).join('<span class="lb">｜</span>');
}

function aptChips(h, tgt){
  var box = $('recApt'); box.innerHTML = '';
  APTS.forEach(function(a){
    var g = (h.aptitude||{})[a] || '-';
    var cls = 'g' + Math.round(gr(g)>1?gr(g):0);
    var hit = (a===tgt.距離||a===tgt.腳質||a===tgt.場地);
    box.insertAdjacentHTML('beforeend', '<span class="apt '+cls+(hit?' hit':'')+'" data-apt="'+a+'" data-dim="'+aptDim(a)+'" title="點擊把「'+aptDim(a)+'」目標設為 '+a+'">'+a+'<b>'+g+'</b></span>');
  });
}

function fillHorses(sel, withAll){
  var opts = '';
  if(withAll) opts += '<option value="">— 選馬娘 —</option>';
  H.forEach(function(h, i){ opts += '<option value="'+i+'">'+esc(h.name)+' '+esc(h.title)+'</option>'; });
  sel.innerHTML = opts;
}

/* ---------- Q17 馬娘選取器：下拉鈕＋頭像浮層（搜尋走 __HITS2） ---------- */
var PK = {};
function makePicker(mountId, idx, onPick){
  var mount = $(mountId);
  mount.className = 'pk';
  mount.innerHTML = '<button class="pkb" type="button"><img alt=""><b></b><em></em><i>▾</i></button>'
    + '<div class="pkw"><div class="pks"><input class="pkq" placeholder="搜尋：角色名／衣裝／固有技能"></div>'
    + '<div class="pkg"></div></div>';
  var btn = mount.querySelector('.pkb'), wrap = mount.querySelector('.pkw');
  var qin = mount.querySelector('.pkq'), grid = mount.querySelector('.pkg');
  var cur = idx;
  function paint(){
    var a = H[cur] || H[0];
    btn.querySelector('img').src = AVA(a.card_id);
    btn.querySelector('b').textContent = a.name;
    btn.querySelector('em').textContent = a.title ? '[' + a.title + ']' : '';
  }
  function list(qs){
    var out = '';
    H.forEach(function(x, i){
      var fields = [x.name, x.title || '', x.full_name || ''].concat((x.unique || []).slice(0, 3));
      if(!window.__HITS2(qs, fields)) return;
      out += '<div class="pki' + (i === cur ? ' on' : '') + '" data-i="' + i + '">'
           + '<img src="' + AVA(x.card_id) + '" loading="lazy" alt="">'
           + '<span class="t"><b>' + esc(x.name) + '</b><em>' + esc(x.title || '') + '</em></span></div>';
    });
    grid.innerHTML = out || '<div class="none">沒有符合的馬娘</div>';
  }
  function open(v){
    wrap.classList.toggle('on', v !== false);
    if(v !== false){ qin.value = ''; list(''); qin.focus(); }
  }
  btn.addEventListener('click', function(e){ e.stopPropagation(); open(!wrap.classList.contains('on')); });
  qin.addEventListener('input', function(){ list(this.value); });
  wrap.addEventListener('click', function(e){
    var it = e.target.closest('.pki');
    if(!it) return;
    cur = +it.getAttribute('data-i');
    paint(); open(false);
    if(onPick) onPick(cur);
  });
  document.addEventListener('click', function(e){ if(!mount.contains(e.target)) open(false); });
  paint();
  PK[mountId] = {
    set: function(i){ cur = i; paint(); },
    val: function(){ return cur; },
    open: open
  };
  return PK[mountId];
}
function autoTarget(h){
  var apt = h.aptitude || h['適性'] || {};
  var d = DISTS.slice().sort(function(a,b){ return gr(apt[b])-gr(apt[a]); })[0];
  var st = STYLES.slice().sort(function(a,b){ return gr(apt[b])-gr(apt[a]); })[0];
  /* 同分時以本馬赤因子（育てた時の脚質）為準，例如前列 A／居中 A 並列時取居中 */
  var own = (h.因子 && h.因子.赤 && h.因子.赤.項) || '';
  if(own && STYLES.indexOf(own) >= 0 && gr(apt[own]) === gr(apt[st])) st = own;
  var s = st;
  var g = gr(apt['沙地']) > gr(apt['草地']) ? '沙地' : '草地';
  return {距離:d, 腳質:s, 場地:g};
}
function segHTML(id, arr, cur){
  return '<div class="seg" id="'+id+'">' + arr.map(function(x){
    return '<button data-v="'+x+'" class="'+(x===cur?'on':'')+'">'+x+'</button>'; }).join('') + '</div>';
}
function bindSeg(id, arr, cb){
  var seg = $(id);
  if(!seg) return;
  [].forEach.call(seg.querySelectorAll('button'), function(b){
    b.addEventListener('click', function(){
      [].forEach.call(seg.querySelectorAll('button'), function(x){ x.classList.remove('on'); });
      b.classList.add('on');
      cb(b.getAttribute('data-v'));
    });
  });
}

/* ---------- 種馬算分 ---------- */
function syncStdSeg(){
  var box = $('stdSeg'); if(!box || !stdTgt) return;
  box.innerHTML = segHTML('segD2', DISTS, stdTgt.距離) + segHTML('segS2', STYLES, stdTgt.腳質) + segHTML('segG2', GROUNDS, stdTgt.場地);
  bindSeg('segD2', DISTS, function(v){ stdTgt.距離=v; renderStd(); });
  bindSeg('segS2', STYLES, function(v){ stdTgt.腳質=v; renderStd(); });
  bindSeg('segG2', GROUNDS, function(v){ stdTgt.場地=v; renderStd(); });
}
var stdSel = 0, stdTgt = null;

function collectFactors(rec){
  var F = rec.因子 || {}, A = (rec.血統||{}).A || {}, B = (rec.血統||{}).B || {};
  var list = [];
  function push(src, k, f, uni){
    if(!f) return;
    (f.青||[]).forEach(function(x){ list.push({src:src,k:k,color:'青',name:x.項,star:x['★']||1}); });
    if(f.赤 && f.赤.項) list.push({src:src,k:k,color:'赤',name:f.赤.項,star:f.赤['★']||1});
    (f.白||[]).forEach(function(x){ list.push({src:src,k:k,color:'白',name:x.名,star:x['★']||1}); });
    if(f.綠 && f.綠['★']) list.push({src:src,k:k,color:'綠',name:(uni||rec.固有||'固有'),star:f.綠['★']});
  }
  push('本馬',1.0,F,rec.固有||'');
  push('父母A',0.55,A.因子||{},A.固有||'');
  push('父母B',0.55,B.因子||{},B.固有||'');
  if(A.父) push('祖父母A父',0.30,(A.父.因子||A.父.父因子||{}));
  if(A.母) push('祖父母A母',0.30,(A.母.因子||A.母.母因子||{}));
  if(B.父) push('祖父母B父',0.30,(B.父.因子||{}));
  if(B.母) push('祖父母B母',0.30,(B.母.因子||{}));
  /* 自馬固有：保留、單列、不計分（Q20） */
  list.forEach(function(f){ if(f.color === '綠' && f.src === '本馬') f.ownGreen = true; });
  return list;
}

function scoreFactors(list, apt, tgt){
  var byColor = {青:[],赤:[],白:[],綠:[]};
  list.forEach(function(f){
    var q = 0, note = '';
    if(f.color==='青'){ var b = blueScore(f.name, tgt); q = b.q; note = b.why; }
    else if(f.color==='赤'){
      var g = (apt||{})[f.name] || '-';
      var inT = !!tgt && (f.name===tgt.距離||f.name===tgt.腳質||f.name===tgt.場地);
      var can3 = gr(g)>=4;
      q = inT ? (can3?100:70) : (gr(g)>=4?52:gr(g)>=3?26:6);
      note = '適性 '+g + (can3?'':'・未達 A，3★ 無效');
      f.warn = (!can3 && f.star>=2) ? '適性未達 A，高星赤因子等於錯誤因子' : '';
    }
    else if(f.color==='白'){ var w = whiteScore(f.name, tgt); q = w.q; note = w.why; if(w.unknown) f.unknown=true; }
    else if(f.ownGreen){ q = null; note = '自馬固有・保留不計分'; }
    else { var gg = greenScore(f.name, tgt); q = gg.q; note = gg.why; }
    f.q = (q == null ? 0 : q); f.note = note;
    f.val = f.ownGreen ? 0 : UNIT[f.color] * W[f.color] * starCurve(f.star) * (f.q/100) * f.k;
    byColor[f.color].push(f);
  });
  var sub = {};
  ['青','赤','白','綠'].forEach(function(c){
    var arr = byColor[c].slice().sort(function(a,b){ return b.val-a.val; });
    var top = arr.slice(0, c==='白'?7:3);
    var s = 0; top.forEach(function(x){ s += x.val; });
    var cap = (c==='白'? 7:3) * UNIT[c]*W[c]*1.0;
    sub[c] = cap>0 ? Math.min(100, 100*s/cap) : 0;
  });
  var tot = 0, ws = 0;
  ['青','赤','白','綠'].forEach(function(c){ var w = W[c]; tot += w*sub[c]; ws += w; });
  return {byColor:byColor, sub:sub, total: ws? tot/ws : 0};
}

function stdRecord(){
  var recs = D.parents || [];
  return recs[stdSel] || null;
}

var STDQ = '';
function renderStdList(){
  var recs = D.parents || [];
  var box = $('stdList');
  box.innerHTML = '<div class="qbox"><input id="stdQ" placeholder="搜尋：角色名／衣裝／培育類型" value="' + esc(STDQ) + '"></div><div id="stdCards"></div>';
  var cardsEl = $('stdCards');
  if(!recs.length){ cardsEl.innerHTML = '<div class="empty">父母庫還沒有培育紀錄</div>'; return; }
  var html = '';
  recs.forEach(function(r, i){
    var fields = [r.角色名, r.衣裝 || '', r.培育類型 || ''];
    if(!window.__HITS2(STDQ, fields)) return;
    var tgt = autoTarget(r);
    var s = scoreFactors(collectFactors(r), r.適性, tgt);
    html += '<div class="pcard '+(i===stdSel?'on':'')+'" data-i="'+i+'">'
          + '<div class="pn">' + (r.card_id ? '<img src="'+AVA(r.card_id)+'" loading="lazy" alt="">' : '')
          + '<span class="txt"><b>'+esc(r.角色名)+'</b><em>'+esc(r.衣裝||'')+'</em></span>'
          + '<span class="sc">'+f1(s.total)+'</span></div>'
          + '<div class="pm">'+esc(r.培育類型||'')+'</div>'
          + '<div class="papt">'+aptText(r.適性)+'</div></div>';
  });
  var todo = (D.ratingTodo||[]).length;
  if(todo) html += '<div class="pcard todo"><div class="pn"><b>種馬評級 '+todo+' 匹</b></div><div class="pm">只有推薦、沒有因子明細，待補錄後才能算分</div></div>';
  if(!html) html = '<div class="empty">沒有符合「'+esc(STDQ)+'」的紀錄</div>';
  cardsEl.innerHTML = html;
  [].forEach.call(cardsEl.querySelectorAll('.pcard[data-i]'), function(el){
    el.addEventListener('click', function(){ stdSel = parseInt(el.getAttribute('data-i'),10); renderStdList(); renderStd(); });
  });
  var qi = $('stdQ');
  qi.addEventListener('input', function(){
    STDQ = this.value;
    var pos = this.selectionStart;
    renderStdList();
    var nq = $('stdQ'); nq.focus(); try{ nq.setSelectionRange(pos, pos); }catch(e){}
  });
}

/* 五檔門檻：用 219 匹全量算一遍「本身價值」再切分位（Q25 選 A） */
var BAND = null;
function bandThresholds(){
  if(BAND) return BAND;
  var arr = H.map(function(h){
    var items = [];
    ATTRS.forEach(function(a){ items.push({src:'本馬', k:1, color:'青', name:a, star:3}); });
    APTS.forEach(function(a){ items.push({src:'本馬', k:1, color:'赤', name:a, star:3}); });
    var seen = {};
    (h.innate||[]).concat(h.awaken||[]).concat(h.event||[]).forEach(function(n){
      if(!WHITE[n] || seen[n]) return;
      seen[n] = 1; items.push({src:'本馬', k:1, color:'白', name:n, star:3});
    });
    (h.unique||[]).forEach(function(n){ items.push({src:'本馬', k:1, color:'綠', name:n, star:3}); });
    return scoreFactors(items, h.aptitude, null).total;
  }).sort(function(a,b){ return a-b; });
  function q(p){ return arr[Math.max(0, Math.min(arr.length-1, Math.floor(arr.length*p)))]; }
  BAND = {t5:q(0.90), t4:q(0.70), t3:q(0.40), t2:q(0.15), n:arr.length};
  return BAND;
}
function bandOf(v){
  var b = bandThresholds();
  if(v >= b.t5) return ['t5','完美'];
  if(v >= b.t4) return ['t4','優秀'];
  if(v >= b.t3) return ['t3','一般'];
  if(v >= b.t2) return ['t2','較差'];
  return ['t1','不忍直視'];
}

function renderStd(){
  var rec = stdRecord();
  var box = $('stdDetail');
  if(!rec){ box.innerHTML = '<div class="empty">先在種馬配型庫／父母庫補一筆培育紀錄，這裡就有東西可算</div>'; return; }
  var base = autoTarget(rec);
  if(!stdTgt) stdTgt = base;
  var list = collectFactors(rec);
  var abs = scoreFactors(list, rec.適性, null);
  var s = scoreFactors(list, rec.適性, stdTgt);

  var issues = {提升空間:[], 錯誤因子:[], 低價值:[], 無效因子:[]};
  list.forEach(function(f){
    if(f.warn) issues.錯誤因子.push(f.src+'・'+f.color+'「'+f.name+'」'+f.warn);
    var cap = (f.color==='白') ? 55 : 70;
    if(f.src==='本馬' && f.color!=='綠' && f.star < 3 && f.q >= cap)
      issues.提升空間.push('本馬・'+f.color+'「'+f.name+'」'+stars(f.star)+' → 可以再凹到 3★');
    if(f.val > 0 && f.val < 12) issues.低價值.push(f.src+'・'+f.color+'「'+f.name+'」'+stars(f.star)+'（分值 '+f1(f.val)+'）');
  });
  var seen = {};
  list.forEach(function(f){
    var k = f.color+'|'+f.name;
    if(f.color==='白' && seen[k]) issues.無效因子.push(f.src+'・白「'+f.name+'」與 '+seen[k]+' 重複，只算一次');
    seen[k] = f.src;
    if(f.unknown) issues.無效因子.push(f.src+'・白「'+f.name+'」不在白因子池，暫按最低值計（待補資料）');
    else if(f.color==='白' && WHITE[f.name] && f.q < 25 && stdTgt) issues.無效因子.push(f.src+'・白「'+f.name+'」與目前目標完全不合');
  });
  ['青','赤','白','綠'].forEach(function(c){
    if(s.sub[c] < 30) issues.提升空間.push(c+'色整組偏弱（'+f1(s.sub[c])+' 分），是主要提升空間');
  });

  var colorName = {青:'青 屬性', 赤:'赤 適性', 白:'白 技能', 綠:'綠 固有'};
  var bars = ['青','赤','白','綠'].map(function(c, i){
    return '<div class="br b'+(i+1)+'"><div class="tl"><span>'+colorName[c]+'</span><b>'+f1(s.sub[c])+'</b></div>'
         + '<div class="rail"><i style="width:'+Math.min(100,s.sub[c])+'%"></i></div></div>';
  }).join('');

  /* Q23：四色並排，來源放在每列最後 */
  var fcols = ['青','赤','白','綠'].map(function(c, i){
    var arr = s.byColor[c].slice().sort(function(a,b){
      if(a.ownGreen !== b.ownGreen) return a.ownGreen ? -1 : 1;   /* 自馬固有固定第一行 */
      return b.val - a.val;
    });
    var rows = arr.length ? arr.map(function(f){
      return '<div class="fxr'+(f.ownGreen?' own':'')+'" data-fd="'+esc(f.note||'')+'" data-fn="'+esc(f.color+'・'+f.name)+'">'
           + '<span class="nm">'+esc(f.name)+'</span><span class="st">'+stars(f.star)+'</span>'
           + '<span class="v">'+(f.ownGreen? '—' : f1(f.val))+'</span>'
           + '<span class="src">'+esc(f.ownGreen? '自馬保留' : f.src)+'</span></div>';
    }).join('') : '<div class="none">沒有'+c+'色因子</div>';
    return '<div class="fcol k'+(i+1)+'"><div class="fh"><b>'+c+'</b><em>'+arr.length+' 顆・'+f1(s.sub[c])+' 分</em></div>'
         + '<div class="fbody">'+rows+'</div></div>';
  }).join('');

  /* Q24：四張清單合成一行價值分析（四段環形＋一句建議） */
  var segs = [
    ['提升空間', issues.提升空間.length, '#e8c377'],
    ['錯誤因子', issues.錯誤因子.length, '#f0a08a'],
    ['低價值',   issues.低價值.length,   '#9dc0ec'],
    ['無效因子', issues.無效因子.length, '#b6a0d8']
  ];
  var totCnt = segs.reduce(function(a,b){ return a + b[1]; }, 0);
  var acc = 0, stops = segs.map(function(sg){
    var from = totCnt ? (acc/totCnt*100) : 0; acc += sg[1];
    var to = totCnt ? (acc/totCnt*100) : 0;
    return sg[2] + ' ' + from.toFixed(2) + '% ' + to.toFixed(2) + '%';
  }).join(',');
  var donut = segs.map(function(sg, i){
    return (i? '<span>':'<span>') + '<i style="background:'+sg[2]+'"></i>'+sg[0]+' '+sg[1]+'</span>';
  }).join('');
  var advice = '';
  if(issues.錯誤因子.length) advice = '先修 <b>'+issues.錯誤因子.length+'</b> 顆錯誤因子（適性沒到 A 的高星赤因子等於白凹）';
  else if(issues.提升空間.length) advice = '沒有硬錯誤，主要空間在 <b>'+issues.提升空間.length+'</b> 項可再凹的因子';
  else if(issues.低價值.length) advice = '結構沒問題，只是有 <b>'+issues.低價值.length+'</b> 顆單顆分值偏低，可換成同色高分因子';
  else advice = '沒抓到明顯問題，這匹可以直接拿去配';
  if(issues.無效因子.length) advice += '；另有 <b>'+issues.無效因子.length+'</b> 條重複或池外因子，只算一次或不計分';
  var valrow = '<div class="valrow">'
    + '<div class="donut" style="background:conic-gradient('+stops+')"></div>'
    + '<div class="vtxt"><div class="vt">'+donut+'</div><div class="vadv">'+advice+'</div></div></div>';

  var gen = '';
  ['本馬','父母A','父母B'].forEach(function(src){
    var arr = list.filter(function(f){ return f.src===src; });
    var v = arr.reduce(function(a,b){ return a+b.val; }, 0);
    gen += '<span class="g">'+src+' <b>'+arr.length+'</b> 顆・貢獻 '+f1(v)+'</span>';
  });
  var gp = list.filter(function(f){ return f.src.indexOf('祖父母')===0; });
  gen += '<span class="g">祖父母 <b>'+gp.length+'</b> 顆・貢獻 '+f1(gp.reduce(function(a,b){return a+b.val;},0))+'</span>';

  function blood(key){
    var t = (rec.血統||{})[key];
    if(!t) return '<span class="g">血統'+key+' 未填</span>';
    var f = collectFactors({因子:t.因子||{}, 固有:t.固有||''});
    var v = f.reduce(function(a,b){ return a + UNIT[b.color]*W[b.color]*starCurve(b.star)*0.55*(b.color==='綠'?0.85:1); }, 0);
    return '<span class="g">'+key+' '+esc(t.角色名||'')+' <b>'+f.length+'</b> 顆・折後 '+f1(v)+'</span>';
  }

  var bd = bandOf(abs.total);
  box.innerHTML =
      '<div class="dhead"><h2>'+esc(rec.角色名)+'</h2>'
    + (rec.card_id? '<img src="'+AVA(rec.card_id)+'" style="width:38px;height:38px;border-radius:9px;object-fit:cover" alt="">':'')
    + '<span class="tag">'+esc(rec.培育類型||'未分類')+'</span>'
    + '<span class="tag">'+esc(rec.衣裝||'')+'</span>'
    + '<span class="tag">紀錄 '+(D.parents.length)+' 筆中的第 '+(stdSel+1)+' 筆</span></div>'
    + '<div class="dapt">'+aptChipsHTML(rec.適性, stdTgt)+'</div>'
    + '<div class="scores">'
    +   '<div class="big"><span>本身價值 <span class="band '+bd[0]+'">'+bd[1]+'</span></span><b>'+f1(abs.total)+'<i>/100</i></b></div>'
    +   '<div class="big"><span>目標適配分（'+stdTgt.距離+'・'+stdTgt.腳質+'・'+stdTgt.場地+'）</span><b>'+f1(s.total)+'<i>/100</i></b></div>'
    +   '<div class="big"><span>資質最佳場景（不受目標影響）</span><b style="font-size:15px;line-height:1.9">'+base.距離+'・'+base.腳質+'・'+base.場地+'</b></div>'
    + '</div>'
    + '<div class="gen">'+gen+'</div>'
    + '<div class="bars">'+bars+'</div>'
    + valrow
    + '<div class="fcols">'+fcols+'</div>'
    + '<div class="note">代際折扣：本馬 1.0、父母 0.55、祖父母 0.30；父母與祖父母的因子只算「期望繼承值」，不代表這匹馬本身多強。'
    + '「本身價值」用這匹馬自己的最佳場景算，「目標適配分」用你上面選的距離／腳質／場地算。'
    + '自馬固有保留在綠欄、不計分。五檔門檻＝全 '+bandThresholds().n+' 匹模擬分佈的分位（前 10% 完美／70–90 優秀／40–70 一般／15–40 較差／後 15 不忍直視）。</div>'
    + '<div class="gen" style="margin-top:8px">'+blood('A')+blood('B')+'</div>';
}

/* ---------- 四選一 ---------- */
var BOXES = [{imgs:[],items:[],busy:false},{imgs:[],items:[],busy:false},{imgs:[],items:[],busy:false},{imgs:[],items:[],busy:false}];
var pickH = null, pickTgt = null, actBox = 0;

function renderPickBox(i){
  var b = BOXES[i], el = $('box'+i);
  el.classList.toggle('act', actBox===i);
  $('pics'+i).innerHTML = b.imgs.map(function(u, j){
    return '<div class="th"><img src="'+u+'"><i data-box="'+i+'" data-j="'+j+'">×</i></div>'; }).join('');
  [].forEach.call($('pics'+i).querySelectorAll('i'), function(x){
    x.addEventListener('click', function(e){
      e.stopPropagation();
      BOXES[+x.getAttribute('data-box')].imgs.splice(+x.getAttribute('data-j'),1);
      renderPickBox(i);
    });
  });
  var items = b.items;
  $('res'+i).innerHTML = items.length ? items.map(function(it, j){
    return '<div class="ri kc'+(COLORCLS[it.color]||0)+'"><span class="k '+(it.color)+'">'+it.color+'</span>'
      + '<span>'+esc(it.name)+'</span>'
      + '<select data-box="'+i+'" data-j="'+j+'">'
      + [1,2,3].map(function(s){ return '<option value="'+s+'"'+(it.star===s?' selected':'')+'>'+stars(s)+'</option>'; }).join('')
      + '</select>' + (it.dup? '<span class="dup">×'+it.dup+'</span>':'')
      + '<span class="del" data-box="'+i+'" data-j="'+j+'">✕</span></div>';
  }).join('') : '<div class="none">尚未識別</div>';
  [].forEach.call($('res'+i).querySelectorAll('select'), function(s){
    s.addEventListener('change', function(){
      BOXES[+s.getAttribute('data-box')].items[+s.getAttribute('data-j')].star = +s.value;
    });
  });
  [].forEach.call($('res'+i).querySelectorAll('.del'), function(s){
    s.addEventListener('click', function(){
      BOXES[+s.getAttribute('data-box')].items.splice(+s.getAttribute('data-j'),1);
      renderPickBox(+s.getAttribute('data-box'));
    });
  });
  $('cnt'+i).textContent = b.imgs.length + ' 張圖・' + b.items.length + ' 顆因子';
}

function addImgs(i, files){
  var arr = [].slice.call(files).filter(function(f){ return f && f.type && f.type.indexOf('image/')===0; });
  if(!arr.length) return;
  arr.forEach(function(f){
    var fr = new FileReader();
    fr.onload = function(){ BOXES[i].imgs.push(fr.result); renderPickBox(i); };
    fr.readAsDataURL(f);
  });
}

function ocrBox(i){
  var b = BOXES[i];
  if(b.busy) return;
  if(!b.imgs.length){ toast('先貼上或選圖片'); return; }
  b.busy = true;
  $('tip'+i).textContent = '識別中… 0/' + b.imgs.length;
  var left = b.imgs.length, got = [];
  b.imgs.forEach(function(u){
    var ctrl = window.AbortController ? new AbortController() : null;
    var tm = ctrl ? setTimeout(function(){ try{ ctrl.abort(); }catch(e){} }, 18000) : null;
    fetch('/api/ocr-factors', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({imgs:[u]}), signal: ctrl? ctrl.signal : undefined})
    .then(function(r){ return r.json(); })
    .then(function(j){
      if(j && j.ok) (j.items||[]).forEach(function(x){
        var color = ({'青':'青','赤':'赤','白':'白','綠':'綠'})[x.kind] || '';
        if(!color || !x.name) return;
        got.push({color:color, name:x.name, star:+x.star||1});
      });
    })
    .catch(function(){})
    .then(function(){
      if(tm) clearTimeout(tm);
      left--;
      $('tip'+i).textContent = left ? ('識別中… ' + (b.imgs.length-left) + '/' + b.imgs.length) : '識別完成';
      if(!left){
        var merged = {}, order = [];
        got.forEach(function(x){
          var k = x.color+'|'+x.name;
          if(!merged[k]){ merged[k] = {color:x.color, name:x.name, star:x.star, dup:1}; order.push(k); }
          else { merged[k].star = Math.max(merged[k].star, x.star); merged[k].dup++; }
        });
        BOXES[i].items = order.map(function(k){ return merged[k]; });
        b.busy = false;
        if(!BOXES[i].items.length) toast('這框沒識別到因子，可手動補或換圖');
        renderPickBox(i);
      }
    });
  });
}

function judgePicks(){
  if(!pickH){ toast('先選馬娘與適性'); return; }
  var res = [];
  BOXES.forEach(function(b, i){
    if(!b.items.length){ res.push({i:i, empty:true, score:0}); return; }
    var list = b.items.map(function(x){
      return {src:'結果'+(i+1), k:1.0, color:x.color, name:x.name, star:x.star};
    });
    var s = scoreFactors(list, pickH.aptitude, pickTgt);
    res.push({i:i, score:s.total, sub:s.sub, items:b.items, empty:false});
  });
  var valid = res.filter(function(r){ return !r.empty; });
  if(!valid.length){ toast('四框都還沒有因子，先上傳並識別'); return; }
  valid.sort(function(a,b){ return b.score-a.score; });
  var best = valid[0];
  var rank = {}; valid.forEach(function(r, idx){ rank[r.i] = idx+1; });

  var rk = res.map(function(r){
    if(r.empty) return '<div class="rk"><div class="rh"><b>結果 '+(r.i+1)+'</b><span class="no">空</span></div><div class="rv">—</div><div class="rd">沒有上傳</div></div>';
    var diffs = [];
    if(r.i !== best.i){
      var bn = {}, rn = {};
      best.items.forEach(function(x){ bn[x.name] = x; });
      r.items.forEach(function(x){ rn[x.name] = x; });
      Object.keys(bn).forEach(function(n){ if(!rn[n]) diffs.push('少「'+n+'」'); });
      Object.keys(rn).forEach(function(n){ if(!bn[n]) diffs.push('多「'+n+'」'); });
      Object.keys(bn).forEach(function(n){
        if(rn[n] && rn[n].star < bn[n].star) diffs.push('「'+n+'」星數較低');
      });
      if(!diffs.length) diffs.push('組成接近，分數差在對位');
    }
    return '<div class="rk'+(r.i===best.i?' first':'')+'"><div class="rh"><b>結果 '+(r.i+1)+'</b>'
      + '<span class="no">第 '+rank[r.i]+' 名</span></div>'
      + '<div class="rv">'+f1(r.score)+'</div>'
      + '<div class="rd">'+(r.i===best.i? '✅ 建議選這個' : diffs.slice(0,4).map(function(x){ return '・'+x; }).join('<br>'))+'</div></div>';
  }).join('');

  var bestNames = best.items.filter(function(x){ return x.color!=='白' || true; });
  var verdict = '<h3>結論：選結果 ' + (best.i+1) + '</h3>'
    + '<div class="vb">' + esc(pickH.name) + ' ／ ' + pickTgt.距離 + '・' + pickTgt.腳質 + '・' + pickTgt.場地
    + '　適配分 ' + f1(best.score) + '，比次佳高 ' + f1(best.score - (valid[1]?valid[1].score:best.score)) + '。</div>'
    + '<div class="vd">' + bestNames.map(function(x){ return x.color+'「'+x.name+'」'+stars(x.star); }).join('・')
    + '<br>四框都已按同一套評分庫算過，換馬娘或換適性會重算，不用重新識別。</div>';

  $('ranked').innerHTML = rk;
  $('verdict').innerHTML = verdict;
  $('verdict').classList.add('on');
}

/* ---------- 綁定 ---------- */
function toast(msg){
  var t = document.getElementById('toast');
  if(!t){ t = document.createElement('div'); t.id='toast'; document.body.appendChild(t); }
  t.textContent = msg; t.className='on';
  clearTimeout(toast._t); toast._t = setTimeout(function(){ t.className=''; }, 2000);
}

function init(){
  /* tabs */
  [].forEach.call(document.querySelectorAll('.tabs button'), function(b){
    b.addEventListener('click', function(){
      [].forEach.call(document.querySelectorAll('.tabs button'), function(x){ x.classList.remove('on'); });
      [].forEach.call(document.querySelectorAll('.pane'), function(x){ x.classList.remove('on'); });
      b.classList.add('on');
      $('pane-'+b.getAttribute('data-tab')).classList.add('on');
      if(history.replaceState) history.replaceState(null,'','#'+b.getAttribute('data-tab'));
    });
  });

  var h0 = (location.hash||'').replace('#','');
  if(h0==='std'||h0==='pick'){
    var tb = document.querySelector('.tabs button[data-tab="'+h0+'"]');
    if(tb) tb.click();
  }

  /* 推薦 */
  recH = H[0]; recTgt = autoTarget(recH);
  makePicker('recH', 0, function(i){
    recH = H[i] || H[0]; recTgt = autoTarget(recH); syncSeg(); renderRec(); aptChips(recH, recTgt);
  });
  $('recSeg').innerHTML = segHTML('segD', DISTS, recTgt.距離) + segHTML('segS', STYLES, recTgt.腳質) + segHTML('segG', GROUNDS, recTgt.場地);
  function syncSeg(){
    function set(id, arr, cur){
      var seg = $(id); if(!seg) return;
      [].forEach.call(seg.querySelectorAll('button'), function(b){
        b.classList.toggle('on', b.getAttribute('data-v')===cur);
      });
    }
    set('segD', DISTS, recTgt.距離); set('segS', STYLES, recTgt.腳質); set('segG', GROUNDS, recTgt.場地);
  }
  bindSeg('segD', DISTS, function(v){ recTgt.距離 = v; renderRec(); aptChips(recH, recTgt); });
  bindSeg('segS', STYLES, function(v){ recTgt.腳質 = v; renderRec(); aptChips(recH, recTgt); });
  bindSeg('segG', GROUNDS, function(v){ recTgt.場地 = v; renderRec(); aptChips(recH, recTgt); });
  $('recAuto').addEventListener('click', function(){ recTgt = autoTarget(recH); syncSeg(); renderRec(); aptChips(recH, recTgt); });
  $('recAll').addEventListener('click', function(){ recAll = !recAll; this.classList.toggle('on', recAll);
    this.textContent = recAll? '精簡顯示' : '顯示全部'; renderRec(); });
  [].forEach.call($('recF').querySelectorAll('button'), function(b){
    b.addEventListener('click', function(){
      var t = b.getAttribute('data-t');
      recTier[t] = recTier[t] ? 0 : 1;
      b.classList.toggle('on', !!recTier[t]);
      applyTier();
    });
  });
  aptChips(recH, recTgt); renderRec();
  /* 推薦大全的資質晶片同樣可點：點了就換目標重算 */
  $('recApt').addEventListener('click', function(e){
    var sp = e.target.closest ? e.target.closest('.apt[data-apt]') : null;
    if(!sp || !recTgt) return;
    recTgt[sp.getAttribute('data-dim')] = sp.getAttribute('data-apt');
    syncSeg(); aptChips(recH, recTgt); renderRec();
  });
  var rb = [];
  rb.push('四色權重：青 '+W.青+'／赤 '+W.赤+'／白 '+W.白+'／綠 '+W.綠+'。');
  rb.push('星級曲線：1★ '+SC['1']+'、2★ '+SC['2']+'、3★ '+SC['3']+'，不吃線性。');
  rb.push('紅（赤）因子：該項適性 A 以上才可能出 3★；適性 B 以下的高星赤因子算錯誤因子。');
  rb.push('青因子：對應屬性權重依距離與腳質決定（短距離吃速度、長距離吃持久力與意志力）。');
  rb.push('白因子：本身價值＝技能效果量換算（0–100），再乘對位係數；與當前距離／腳質／場地不合會折價。');
  rb.push('綠因子：固有技能只能靠血統繼承，3★ 為頂，無法用因子凹出來。');
  rb.push('種馬算分：父母 0.55、祖父母 0.30 折價，算的是「期望繼承值」，不等於這匹馬本身強度。');
  $('ruleText').innerHTML = rb.map(function(x){ return '・'+x; }).join('<br>');

  /* 種馬 */
  var _r0 = (D.parents||[])[0];
  stdTgt = _r0 ? autoTarget(_r0) : {距離:'長距離', 腳質:'前列', 場地:'草地'};
  syncStdSeg();
  renderStdList(); renderStd();
  /* 詳情頭部的資質晶片：點一下就把它對應的「目標」換掉 */
  $('stdDetail').addEventListener('click', function(e){
    var sp = e.target.closest ? e.target.closest('.dapt span[data-apt]') : null;
    if(!sp) return;
    stdTgt = stdTgt || {};
    stdTgt[sp.getAttribute('data-dim')] = sp.getAttribute('data-apt');
    syncStdSeg(); renderStd();
  });

  /* 四選一 */
  function renderPickApt(){
    var box = $('pickApt'); if(!box) return;
    box.className = 'dapt';
    box.style.border = '0'; box.style.padding = '0'; box.style.margin = '0 0 2px';
    box.innerHTML = pickH ? aptChipsHTML(pickH.aptitude, pickTgt) : '';
  }
  function rejudge(){ var v = $('verdict'); if(v && v.classList.contains('on')) judgePicks(); }
  function syncPickSeg(){
    $('pickSeg').innerHTML = segHTML('segD3', DISTS, pickTgt.距離) + segHTML('segS3', STYLES, pickTgt.腳質) + segHTML('segG3', GROUNDS, pickTgt.場地);
    bindSeg('segD3', DISTS, function(v){ pickTgt.距離=v; renderPickApt(); rejudge(); });
    bindSeg('segS3', STYLES, function(v){ pickTgt.腳質=v; renderPickApt(); rejudge(); });
    bindSeg('segG3', GROUNDS, function(v){ pickTgt.場地=v; renderPickApt(); rejudge(); });
  }
  pickH = H[0]; pickTgt = autoTarget(pickH);
  syncPickSeg(); renderPickApt();
  makePicker('pickH', 0, function(i){
    pickH = H[i] || H[0]; pickTgt = autoTarget(pickH);
    syncPickSeg(); renderPickApt(); rejudge();
  });
  /* 資質晶片可點：和種馬頁同一套互動 */
  $('pickApt').addEventListener('click', function(e){
    var sp = e.target.closest ? e.target.closest('span[data-apt]') : null;
    if(!sp || !pickTgt) return;
    pickTgt[sp.getAttribute('data-dim')] = sp.getAttribute('data-apt');
    syncPickSeg(); renderPickApt(); rejudge();
  });

  [0,1,2,3].forEach(function(i){
    renderPickBox(i);
    var el = $('box'+i);
    el.addEventListener('click', function(){ actBox = i; [0,1,2,3].forEach(renderPickBox); });
    $('drop'+i).addEventListener('click', function(e){ e.stopPropagation(); actBox=i; $('file'+i).click(); });
    $('file'+i).addEventListener('change', function(){ addImgs(i, this.files); this.value=''; });
    $('ocr'+i).addEventListener('click', function(e){ e.stopPropagation(); actBox=i; ocrBox(i); });
    $('clr'+i).addEventListener('click', function(e){
      e.stopPropagation(); BOXES[i] = {imgs:[],items:[],busy:false}; renderPickBox(i);
    });
    ['dragover','dragenter'].forEach(function(ev){
      $('drop'+i).addEventListener(ev, function(e){ e.preventDefault(); this.classList.add('armed'); });
    });
    ['dragleave','drop'].forEach(function(ev){
      $('drop'+i).addEventListener(ev, function(e){ e.preventDefault(); this.classList.remove('armed'); });
    });
    $('drop'+i).addEventListener('drop', function(e){
      if(e.dataTransfer && e.dataTransfer.files) addImgs(i, e.dataTransfer.files);
    });
  });
  document.addEventListener('paste', function(e){
    var t = e.target;
    if(t && (t.tagName==='INPUT'||t.tagName==='TEXTAREA') && t.type!=='file') return;
    var items = (e.clipboardData && e.clipboardData.items) || [];
    var files = [];
    for(var i=0;i<items.length;i++){ if(items[i].type.indexOf('image/')===0){ var f = items[i].getAsFile(); if(f) files.push(f); } }
    if(files.length){ addImgs(actBox, files); toast('已貼到結果 '+(actBox+1)); }
  });
  $('judgeBtn').addEventListener('click', judgePicks);

  /* 手動新增因子 */
  var names = Object.keys(WHITE).concat(ATTRS).concat(APTS).concat(['草地','沙地']);
  $('wnames').innerHTML = names.map(function(n){ return '<option value="'+esc(n)+'">'; }).join('');
  [0,1,2,3].forEach(function(i){
    $('mb'+i).addEventListener('click', function(e){
      e.stopPropagation();
      var nm = ($('mn'+i).value||'').trim();
      if(!nm){ toast('先填因子名'); return; }
      var color = $('mc'+i).value, star = +$('ms'+i).value;
      var hit = BOXES[i].items.filter(function(x){ return x.color===color && x.name===nm; })[0];
      if(hit){ hit.star = Math.max(hit.star, star); }
      else BOXES[i].items.push({color:color, name:nm, star:star});
      $('mn'+i).value='';
      renderPickBox(i);
    });
  });
  window.__FP = {
    box: function(i){ return BOXES[i]; },
    set: function(i, items){ BOXES[i].items = items; renderPickBox(i); },
    judge: judgePicks,
    recommend: function(idx, tgt){ return recommend(H[idx], tgt, {all:true}); }
  };
}

if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
"""


def _load_owned():
    """自有馬娘庫（馬娘庫.json）→ 綠欄「已有」標記用。回 [{id, star, name, title}]。"""
    p = os.path.join(BASE, "馬娘庫.json")
    try:
        with open(p, "r", encoding="utf-8") as f:
            lib = json.load(f)
    except Exception:
        return []
    out = []
    for h in (lib.get("horses") or []):
        cid = h.get("card_id")
        if cid is None:
            continue
        out.append({"id": cid, "star": h.get("star_now") or 0,
                    "name": h.get("name") or "", "title": h.get("title") or "",
                    "full": h.get("full_name") or ((h.get("name") or "") + " " + (h.get("title") or ""))})
    return out


def build(db, out_path):
    payload = {
        "rules": db["_規則"],
        "blue": db["青權重"],
        "white": db["白"],
        "green": db["綠"],
        "horses": db["馬娘"],
        "parents": db["培育紀錄"],
        "ratingTodo": [],
        "owned": _load_owned(),
    }
    # Q66：__FD__ 原文 ~420KB → gzip+base64 ~100KB，頁面內嵌 fflate 同步解壓
    _raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    _ffp = os.path.join(BASE, "_fflate_0.8.2.min.js")
    if os.path.isfile(_ffp):
        import gzip as _gz, base64 as _b64
        _ff = open(_ffp, encoding="utf-8").read().strip()
        _pack = _b64.b64encode(_gz.compress(_raw.encode("utf-8"), 9, mtime=0)).decode("ascii")
        data_js = ('window.__FD__=JSON.parse(new TextDecoder("utf-8").decode('
                   'window.fflate.gunzipSync(Uint8Array.from(atob("%s"),function(c){return c.charCodeAt(0);}))));'
                   % _pack)
        _fflate_inline = _ff + "\n"
    else:
        data_js = "window.__FD__=" + _raw + ";"
        _fflate_inline = ""

    body = r"""
<div class="wrap">
  <div class="ph">
    <div>
      <h1>因子評分<span>.</span></h1>
      <div class="sub">種馬算分、因子推薦、培育四選一 · 全部走同一套評分庫（青 屬性／赤 適性／白 技能／綠 固有）</div>
    </div>
    <div class="tabs">
      <button data-tab="rec" class="on">因子推薦大全</button>
      <button data-tab="std">種馬因子算分</button>
      <button data-tab="pick">培育四選一</button>
    </div>
  </div>

  <section class="pane on" id="pane-rec">
    <div class="bar">
      <label>馬娘</label><div id="recH"></div>
      <div id="recSeg" style="display:flex;gap:8px;flex-wrap:wrap"></div>
      <button class="ghost" id="recAuto">依適性自動</button>
      <button class="ghost" id="recAll">顯示全部</button>
      <span class="fbar" id="recF"><button data-t="S" class="on">S</button><button data-t="A" class="on">A</button><button data-t="B" class="on">B</button></span>
      <span style="margin-left:auto;color:var(--dim);font-size:12px" id="recHint"></span>
    </div>
    <div class="aptline" id="recApt"></div>
    <div class="cols" id="recCols"></div>
    <details class="rules"><summary>評分規則怎麼算的</summary><div class="rb" id="ruleText"></div></details>
  </section>

  <section class="pane" id="pane-std">
    <div class="bar">
      <label>目標距離／腳質／場地</label>
      <div id="stdSeg" style="display:flex;gap:8px;flex-wrap:wrap"></div>
      <span style="margin-left:auto;color:var(--dim);font-size:12px">選了目標才算「目標適配分」，不選就看本身價值</span>
    </div>
    <div class="std">
      <div class="plist" id="stdList"></div>
      <div class="detail" id="stdDetail"></div>
    </div>
  </section>

  <section class="pane" id="pane-pick">
    <div class="bar">
      <label>馬娘</label><div id="pickH"></div>
      <div id="pickSeg" style="display:flex;gap:8px;flex-wrap:wrap"></div>
      <span style="margin-left:auto;color:var(--dim);font-size:12px">一框＝一種結果，每框可多張圖；支援 Ctrl+V 貼上</span>
    </div>
    <div class="aptline" id="pickApt" style="color:var(--dim);font-size:12px;border:0;padding:0"></div>
    <div class="pick">
      __BOXES__
    </div>
    <div class="actbar">
      <button class="btn" id="judgeBtn">開始判斷</button>
      <span style="color:var(--dim);font-size:12px">四框都識別完再按；結果會排序並標出建議選哪個</span>
    </div>
    <div class="verdict" id="verdict"></div>
    <div class="ranked" id="ranked"></div>
  </section>

  <div class="note">
    <b>口徑</b>：四色＝青（屬性）／赤（適性）／白（技能）／綠（固有）。星級非線性（1★0.4／2★0.7／3★1.0）。
    種馬算分含血統 A／B 與祖父母，逐代折價（父母 0.55、祖父母 0.30）。
    白因子池只收台服已實裝馬娘與支援卡的技能（現 __WHITE_N__ 條），日服未實裝的不列入；固有技能不算白因子，走綠因子。
  </div>
</div>
"""

    box_tpl = '''
      <div class="box" id="box__I__">
        <div class="bh"><b>結果 __N__</b><em id="cnt__I__">0 張圖・0 顆因子</em>
          <span class="clr"><button class="ghost" id="clr__I__">清除</button></span></div>
        <div class="drop" id="drop__I__">貼上或拖入截圖，或點此選圖（可多張）</div>
        <input type="file" id="file__I__" accept="image/*" multiple hidden>
        <div class="stagepics" id="pics__I__"></div>
        <div style="margin-top:8px;display:flex;gap:8px;align-items:center">
          <button class="ghost" id="ocr__I__">開始識別</button>
          <span style="color:var(--dim);font-size:11.5px" id="tip__I__"></span>
        </div>
        <div class="madd">
          <select id="mc__I__"><option>青</option><option>赤</option><option>白</option><option>綠</option></select>
          <input id="mn__I__" list="wnames" placeholder="因子名（可手打）">
          <select id="ms__I__"><option value="1">★</option><option value="2">★★</option><option value="3">★★★</option></select>
          <button class="ghost" id="mb__I__">加入</button>
        </div>
        <div class="res" id="res__I__"><div class="none">尚未識別</div></div>
      </div>'''

    boxes = "".join(box_tpl.replace("__I__", str(i)).replace("__N__", str(i + 1)) for i in range(4))
    body = (body.replace("__BOXES__", boxes)
                .replace("__WHITE_N__", str(len(db["白"]))))

    from umalib import search as _search
    html = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>因子評分 · 賽馬娘資料庫</title>
<style>__CSS__</style>
</head>
<body>
__BODY__
<datalist id="wnames"></datalist>
<div id="toast"></div>
<script>__FFLATE____DATA__</script>
__SEARCHJS__
<script>__JS__</script>
</body>
</html>"""
    html = (html.replace("__CSS__", CSS)
                .replace("__BODY__", body)
                .replace("__FFLATE__", _fflate_inline)
                .replace("__DATA__", data_js)
                .replace("__SEARCHJS__", _search.js())
                .replace("__JS__", JS))
    html = _ui.apply(html)
    with open(out_path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(html)
    return len(html.encode("utf-8"))
