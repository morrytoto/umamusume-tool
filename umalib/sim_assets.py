# -*- coding: utf-8 -*-
"""配卡百科的模擬器材質：CSS / 彈窗骨架 / JS 引擎 / 資料載荷。"""
import json, re

CSS = r"""
/* ===== 配卡模擬器 ===== */
.sim{background:linear-gradient(180deg,#1b222c,#171c24);border:1px solid #35404f;border-radius:14px;
  padding:14px 16px 12px;margin:6px 0 20px;box-shadow:inset 0 0 0 1px rgba(110,168,254,.10)}
.simhd{display:flex;flex-wrap:wrap;align-items:center;column-gap:10px;row-gap:4px;padding-bottom:9px;margin-bottom:11px;
  border-bottom:1px dashed #3a4657}
.simhd b{font-size:17px;color:#d9e7ff;letter-spacing:1px}
.simtip{font-size:11.5px;color:#8b97a8;line-height:1.4;flex:1 1 180px;min-width:0;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.simseq{display:flex;align-items:center;gap:6px;font-size:12.5px;color:#9fb0c6}
.simseq select,.sscx select,.spfilters select{background:#12161c;border:1px solid #35404f;color:#dbe4f0;
  border-radius:6px;font-size:12.5px;padding:3px 6px;font-family:inherit;outline:none}
.simbtn{background:#233;border:1px solid #40506a;color:#b9c8dc;border-radius:7px;font-size:12.5px;
  padding:4px 10px;cursor:pointer;font-family:inherit}
.simbtn:hover{color:#e8f2ff;border-color:#5a748f}
.uma{content-visibility:auto;contain-intrinsic-size:auto 1800px}
.sim{contain:content}
.cov.sm{padding:3px;border-radius:9px}
.cover.sm{width:56px;height:72px;border-radius:6px}
.cov.r{background:linear-gradient(180deg,#cfd6e2,#8d95a6)}
.cov.noimg{background:#262e3a !important;position:relative}
.cov.noimg::after{content:"無圖";position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);
  text-align:center;font-size:9px;color:#93a3b8;letter-spacing:0}
.cov.noimg .cover{background:transparent}
.ssmain{display:flex;gap:7px;align-items:flex-start}
.ssinfo{min-width:0;flex:1}
.ssu{background:none;border:1px solid #3a4657;color:#9fb0c6;border-radius:5px;font-size:11px;
  line-height:1.4;padding:0 4px;cursor:pointer;margin-left:4px;font-family:inherit}
.ssu:hover{color:#ffe6b0;border-color:#7a6326}
.sskind{font-size:10.5px;color:#7b8798;margin-left:6px}
.sskind.b{color:#9fb0c6;font-weight:600;margin-left:6px}
.sskill .skl{cursor:help}
/* 借卡建議：短板卡 + 牌組摘要，不再有整卡色塊 */
.bshort{margin:2px 0 8px;font-size:12px;line-height:1.6;color:#c9d5e4;background:#20262f;
  border:1px solid #333d4a;border-left:3px solid #8b6ad6;border-radius:7px;padding:5px 10px}
.bshort b{color:#ffd9de;font-size:13px}
.bshort span{color:#9fb0c6;margin-left:6px}
.card .tag.borrow{background:#232b36;border:1px solid #2f3846;color:#a9b6c6;font-weight:700}
.card .tag.alt{background:#20293a;border:1px solid #2f3846;color:#9fb0c6;font-weight:700}
.card.bcard,.card.acard{background:none;border-left:0}
.card.bcard .pos,.card.acard .pos{background:#2a3240;color:#9fb0c6}
.card.bcard .cname,.card.acard .cname{color:#eef4ff}
.splist{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 10px}
.splist span{font-size:12px;color:#c9d5e4;background:#1e2530;border:1px solid #333d4a;
  border-radius:6px;padding:2px 8px}
.splist i{font-style:normal;color:#8ea0b6;margin-right:5px}
.sprev{margin-left:auto;background:#26303c;border:1px solid #3a4657;color:#cfdae8;border-radius:7px;
  font-size:12px;padding:3px 9px;cursor:pointer;font-family:inherit;max-width:46%;overflow:hidden;
  text-overflow:ellipsis;white-space:nowrap}
.sprev:hover{color:#ffe6b0;border-color:#7a6326}
.simctl{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:8px 0 10px;padding:7px 10px;
  background:#1a2130;border:1px solid #2b3543;border-radius:9px}
.simctl .ctlname{font-size:12.5px;font-weight:700;color:#d3ddeb;letter-spacing:.5px;
  padding-right:10px;border-right:1px solid #33404f}
.simctl label{font-size:12px;color:#9fb0c6;display:flex;align-items:center;gap:5px}
.simctl select{background:#12161c;border:1px solid #35404f;color:#dbe4f0;border-radius:6px;
  font-size:12.5px;padding:3px 6px;font-family:inherit;outline:none}
.simbtn.go{background:#1f4d38;border-color:#3f8a63;color:#c8f5dc}
.simbtn.go:hover{background:#26624a;border-color:#5fc38f;color:#ecfff5}
.simbtn.reset{background:#b3261e;border-color:#7a1a14;color:#ffe8e6}
.simbtn.reset:hover{background:#d13a2f;border-color:#e0574a;color:#fff}
/* 未經實戰校準的劇本：目標值以橙字標示 */
.ptab tr.plow.warn td{color:#ff9f43}
.ptab tr.plow.warn td.pdist{color:#ff9f43}
.ptab tr.plow.warn td{border-bottom-color:#5a3c1c}
.warnTag{font-style:normal;font-size:10.5px;font-weight:800;color:#12161c;background:#ffb43c;
  border-radius:4px;padding:1px 6px;margin-left:5px;letter-spacing:.3px;vertical-align:1px}
.scene{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px;align-items:center}
.scene .sclb{font-size:11.5px;color:#8ea0b6;font-weight:700;margin-right:2px}
.scene .sc{font-size:11.5px;color:#a9bdd4;background:#1d2733;border:1px solid #34414f;border-radius:6px;padding:2px 8px}
.scene .sc b{color:#e8f0fb}
.scene .sc.hot{background:#1e3527;border-color:#3f6b4d;color:#b6e8c6}
.scene .sc.hot b{color:#d9ffe6}
.scene .sc.warn{background:#2a2418;border-color:#6b552c;color:#f0dcb0}
.scene .sc.warn b{color:#ffe9bb}
.opt{margin-top:9px;display:flex;gap:8px;align-items:flex-start;flex-wrap:wrap}
.opt ul{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:4px;flex:1;min-width:260px}
.opt li{font-size:11.5px;line-height:1.5;padding:3px 9px 3px 10px;border-radius:6px;
  border-left:3px solid #3d4a5b;background:#1a2230;color:#a9b8c9}
.opt li.o-bad{border-left-color:#e0607a;background:#2a1c24;color:#f2c3cf}
.opt li.o-warn{border-left-color:#e0a83f;background:#2a2418;color:#f0dcb0}
.opt li.o-ok{border-left-color:#4fae76;background:#182a20;color:#b7e3c6}
.opt li.o-tip{border-left-color:#5b8bd6;background:#182335;color:#bcd3f0}
.simslots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;grid-auto-rows:1fr}@media(max-width:1000px){.simslots{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:700px){.simslots{grid-template-columns:1fr}}
.simslot{background:#1e242e;border:1px solid #2f3a48;border-radius:11px;padding:9px 10px;cursor:pointer;overflow:hidden;
  display:flex;flex-direction:column;gap:6px;min-height:118px;position:relative;transition:.14s}
.simslot:hover{border-color:#4e6a8c;background:#212935}
.simslot.has{border-left:3px solid #6ea8fe}
.sshd{display:flex;align-items:center;gap:6px}
.sshd b{font-size:12.5px;color:#9fb0c6;font-weight:700;letter-spacing:.5px}
.ssidx{margin-left:auto;font-size:10.5px;color:#5f6a79}
.ssempty{flex:1;display:flex;align-items:center;justify-content:center;color:#546070;font-size:12.5px;
  border:1px dashed #35404f;border-radius:8px}
.ssbody{display:flex;flex-direction:column;gap:4px;flex:1;min-width:0}
.ssname{font-size:15px;font-weight:700;line-height:1.25;color:#eef4ff;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;word-break:break-word}
.ssuma{font-size:12px;color:#b9c8dc;display:flex;align-items:center;gap:4px;margin-top:2px}
.ssuma em{font-style:normal;font-size:11px;color:#8b97a8;border:1px solid #3a4657;border-radius:4px;padding:0 4px}
.ssuniq{font-size:10.5px;color:#7f8c9e;line-height:1.5;margin-top:2px;word-break:break-word}
.ssmeta{display:flex;flex-wrap:wrap;gap:5px}
.ssmeta .tag{font-size:11px;line-height:1.6;padding:0 6px;border-radius:4px;border:1px solid #35404f;
  background:#232b36;color:#9fb0c6;white-space:nowrap}
.ssmeta .tag.full{background:#1d3326;border-color:#3f6b4d;color:#a8e0b8}
.ssmeta .tag.key{background:#1d3326;border-color:#5fbf85;color:#a8e0b8;font-weight:800}
.kcgrad{font-style:normal;font-weight:900;background:linear-gradient(90deg,#ff8ac4,#ffd166,#7ee2a8,#6ea8fe);
  -webkit-background-clip:text;background-clip:text;color:transparent}
.ssmeta .tag.dim{background:#20262f;border-color:#343d49;color:#77828f}
.kcxdim{color:#7b8794;border-color:#39424f !important;background:#20262f !important}
.kcstar{font-style:normal;background:linear-gradient(90deg,#ff8ac4,#ffd166,#7ee2a8,#6ea8fe);
  -webkit-background-clip:text;background-clip:text;color:transparent;font-weight:900}
.sshd b.tmpl{color:#6b7a8d;font-weight:600}
.tag.keycx{background:linear-gradient(90deg,#3b2a5c,#22405a);border-color:#9a7bff;color:#ffe9a8;font-weight:800}
.ssbonus{font-size:12px;color:#8f9db0;line-height:1.5}
.sskill{display:flex;flex-wrap:wrap;gap:4px}
.sskill .skl{font-size:11px;padding:0 6px}
.sskill .skl.ng{opacity:.42;text-decoration:line-through}
.ssfoot{display:flex;align-items:center;justify-content:space-between;font-size:11.5px;color:#9aa8ba;
  background:#1b2430;border:1px solid #2f3a48;border-radius:7px;padding:5px 9px;margin-top:auto}
.ssfoot.bw{background:#2c2417;border-color:#4a3c22;color:#c9b489}
.ssfoot.bw .sskind{color:#f2c66d}
.ssfoot.bw b{color:#ffd79a}
.ssfoot b{color:#ffe6b0;font-size:13px}
.ssx{background:none;border:none;color:#6d7a8b;font-size:13px;cursor:pointer;padding:0 2px}
.ssx:hover{color:#ff9d9d}
.sscx{font-size:11px;color:#8b97a8;display:flex;align-items:center;gap:5px}
.simsum{margin-top:11px}
/* ===== 動態借卡 ===== */
.simbb{margin-top:11px}
.dynb{background:#151b23;border:1px solid #2f3946;border-radius:11px;padding:9px 11px}
.dynbhd{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px;border-bottom:1px dashed #34404f;
  padding-bottom:6px;margin-bottom:7px}
.dynbhd b{font-size:13.5px;color:#ffe6b0;letter-spacing:1px}
.dynbhd span{font-size:11px;color:#7b8798}
.dynb .bshort{font-size:12px;color:#9fb0c6;margin:0 0 7px;background:none;border:0;
  border-left:2px solid #8b6ad6;border-radius:0;padding:1px 0 1px 9px;line-height:1.6}
.dynb .bshort b{color:#ffd479;margin:0 3px}
.dynb .bshort span{color:#78859a;margin-left:8px}
.dynlist{display:grid;grid-template-columns:1fr;gap:7px}
/* 借卡卡：標頭一行（位置／名次／評級／卡名／凸）+ 卡面與加成技能 */
.dbc{border:1px solid #2b3442;border-radius:9px;background:#1a212b;overflow:hidden}
.dbc.bclick{cursor:pointer;transition:border-color .15s,box-shadow .15s}
.dbc.bclick:hover{border-color:#7a6326;box-shadow:0 0 0 1px rgba(242,198,109,.25) inset}
.dbc.top{border-color:#5c4a2a;background:#221d14}
.dbch{display:flex;align-items:center;gap:7px;flex-wrap:wrap;padding:5px 9px;
  border-bottom:1px solid #262f3b;font-size:12px}
.dbpos{display:inline-flex;align-items:center;gap:4px;background:#232c38;border:1px solid #313c4b;
  color:#b6c4d6;border-radius:5px;padding:0 6px 0 3px;font-size:11px;line-height:1.7}
.dbpos .pico{width:14px;height:14px;flex:0 0 14px;background-size:contain;background-repeat:no-repeat;
  background-position:center}
.dbtg{font-size:11px;color:#8b97a8;letter-spacing:.3px}
.dbrk{font-size:11px;color:#8b97a8}
.dbc.top .dbrk{color:#f2c66d;font-weight:700}
.dbch .grade{font-size:10.5px}
.dbnm{font-size:12.5px;color:#eef4ff;font-weight:700}
.dbti{font-size:11px;color:#8b97a8}
.dblv{font-size:11px;color:#7b8798}
.dbsc{margin-left:auto;display:inline-flex;align-items:baseline;gap:6px}
.dbsc em{font-style:normal;font-size:11px;color:#8b97a8;margin-right:1px}
.dbsc b{font-size:13.5px;color:#ffe6b0}
.dbsc i{font-style:normal;font-size:11.5px;font-weight:700}
.dbsc .up{color:#ff6b5f}
.dbsc .down{color:#4ad07a}
.dbcb{display:flex;gap:9px;padding:7px 9px;align-items:flex-start}
.dbci{min-width:0;flex:1;display:flex;flex-direction:column;gap:4px}
.dbci p{margin:0}
.dbci .ag{font-size:11px;color:#9fb0c6;line-height:1.6}
.dbci .sk{display:flex;flex-wrap:wrap;gap:4px}
.dbci .fit{font-size:11px;color:#78859a}
/* ===== 技能優先學習排行（動態借卡下方） ===== */
.simskill{margin-top:11px}
.skrk{background:#151b23;border:1px solid #2f3946;border-radius:11px;padding:9px 11px}
.skrk .hd{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px;border-bottom:1px dashed #34404f;
  padding-bottom:6px;margin-bottom:8px}
.skrk .hd b{font-size:13.5px;color:#ffe6b0;letter-spacing:1px}
.skrk .hd span{font-size:11px;color:#7b8798}
.skrk .tdtag{font-size:11px;font-weight:800;border-radius:6px;padding:0 7px;line-height:1.9;font-style:normal}
.skrk .tdtag.tq{color:#2a1d05;background:linear-gradient(135deg,#ffe08a,#e8c377)}
.skrk .tdtag.th{color:#08192a;background:#6ea8fe}
.skrk .tdtag.tm{color:#04150e;background:#7ee2a8}
.skrk .tdtag.te{color:#cfd8e4;background:#3a4452}
.skrk .stt{font-size:11.5px;color:#9fb0c6;margin:0 0 7px;border-left:2px solid #8b6ad6;
  padding:1px 0 1px 9px;line-height:1.6}
.skrk .stt b{color:#ffd479;margin:0 2px}
.skrk .stt i{font-style:normal;color:#78859a;margin-left:6px}
.skgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(206px,1fr));gap:8px;align-items:start;
  grid-auto-flow:dense}
.skcol{background:#1a212b;border:1px solid #2b3442;border-radius:9px;padding:6px 8px 7px;max-height:430px;overflow:auto}
.skcol.all{grid-row:span 2;min-width:222px;border-color:#4a3f22;background:#211d15;max-height:660px}
.skcol.nr{background:#211a1c;border-color:#4a2b30}
.skcol h5{margin:0 0 5px;font-size:11.5px;color:#c9d4e3;font-weight:700;
  display:flex;justify-content:space-between;align-items:baseline;gap:6px}
.skcol.all h5{color:#ffe6b0}
.skcol.nr h5{color:#ffb3ae}
.skcol h5 em{font-style:normal;font-size:10.5px;color:#6d7a8b;font-weight:400}
.skrow2{display:flex;align-items:center;gap:5px;padding:2.5px 0;font-size:11.5px;border-top:1px solid #212934}
.skrow2:first-of-type{border-top:0}
.skrow2 .no{flex:0 0 15px;text-align:right;color:#5f6b7b;font-size:10.5px}
.skrow2 .nm{display:flex;align-items:center;gap:3px;min-width:0;overflow:hidden;flex:1 1 auto}
.skrow2 .skl{max-width:132px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:0 1 auto}
.skrow2 .k{font-size:9px;color:#7b8798;border:1px solid #333d4c;border-radius:4px;padding:0 2px;
  line-height:1.5;flex:0 0 auto}
.skrow2 .k.aw{color:#a9d3f8;border-color:#33506d}
.skrow2 .k.iu{color:#c9b8ff;border-color:#4b3f6b}
.skrow2 .k.ev{color:#ffd479;border-color:#6b5622}
.skrow2 .k.sc{color:#9fe7b6;border-color:#33543f}
.skrow2 .k.lk{color:#9fd0ff;border-color:#2f4a63}
.skgrant{font-size:10.5px;color:#8b98ab;margin:8px 0 0;display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.skgrant .skl{max-width:none}
.skrow2 .v{margin-left:auto;color:#ffd479;font-weight:700;font-size:11px;flex:0 0 auto}
.skrow2 .sp{color:#5f6b7b;font-size:9.5px;flex:0 0 auto}
.skrow2 .why{color:#e08f8f;font-size:10px;margin-left:auto;text-align:right;line-height:1.35}
.skwhy{font-size:10px;color:#e08f8f;line-height:1.4;padding:0 0 4px 20px}
.skrow2.bad{align-items:flex-start}
.skfoot{font-size:10.5px;color:#66707f;margin:8px 0 0;line-height:1.55}
.simnote{font-size:11px;color:#66707f;line-height:1.5;margin:4px 0 0}
.simsum .aggr>div{font-size:11.5px}
/* 指標格分檔框：破格彩框／強金框／及格銀框／不及格藍框（模擬器深色底） */
.sim .aggr>div{background:#1a212b;border:1px solid #2f3a48;color:#97a5b6;border-radius:8px}
.sim .aggr>div b{color:#e6eef8}
.sim .aggr>div.ag-ok{border-color:#5aa8ef;background:#18222e}
.sim .aggr>div.ag-ok b{color:#a9d3f8}
.sim .aggr>div.ag-lo{border-color:#c3ccd6;background:#1c222b}
.sim .aggr>div.ag-lo b{color:#eef3f8}
/* 預估達成度：紫色系，與六色的支援效果格區分 */
.sim .aggr>div.ag-ach{border-color:#8f7ae0;background:#1d1a2b}
.sim .aggr>div.ag-ach b{color:#c9b8ff}
.sim .aggr>div.ag-ach i{font-style:normal;font-size:10.5px;color:#8f86ab;margin-left:4px}
.sim .aggr>div.ag-gold{border-color:#e0b34a;background:#241f14}
.sim .aggr>div.ag-gold b{color:#ffd479}
.sim .aggr>div.ag-hi{border:2px solid transparent;padding:3px 8px;
  background:linear-gradient(#1d1a24,#1d1a24) padding-box,
             linear-gradient(90deg,#ff8ac4,#ffd166,#7ee2a8,#6ea8fe) border-box}
.sim .aggr>div.ag-hi b{background:linear-gradient(90deg,#ff8ac4,#ffd166,#7ee2a8,#6ea8fe);
  -webkit-background-clip:text;background-clip:text;color:transparent}
.simload{display:inline-block;margin-left:10px;font-size:11.5px;font-weight:600;color:#0d1b12;
  background:linear-gradient(180deg,#9fe8bd,#5ec98a);border-radius:6px;padding:2px 9px;cursor:pointer;
  vertical-align:2px;letter-spacing:.5px}
.simload:hover{filter:brightness(1.08)}
/* ===== 六卡綜合分（表格頂部）===== */
.simtop{margin:0 0 10px}
.simtop .agsum{margin:0;font-size:12.5px;color:#d8c592;background:#1a212b;border:1px solid #3a4657;
  border-radius:9px;padding:7px 11px;line-height:1.6}
.simtop .agsum b{color:#ffdf9a;font-size:15px}
.simtop .agsum .dl{display:inline-block;margin-left:7px;font-weight:800;font-size:12.5px;letter-spacing:.3px}
.simtop .agsum .dl.up{color:#ff6b5f}
.simtop .agsum .dl.down{color:#4ad07a}
.simscaleline{display:flex;flex-wrap:wrap;align-items:center;gap:5px 7px;margin:6px 0 0;padding:0 2px;
  font-size:11px;color:#6f7d90;line-height:1.5}
.simscaleline span{color:#8b97a8}
.simscaleline i{font-style:normal;padding:1px 7px;border-radius:7px;border:1px solid #2b3442;
  background:#161c25;color:#93a0b2;white-space:nowrap}
.simscaleline i.sc0{color:#6b7688}
.simscaleline i.sc1{color:#8fa4bd;border-color:#2f3b4a}
.simscaleline i.sc2{color:#8fb8e8;border-color:#2f4a68}
.simscaleline i.sc3{color:#f0cf8a;border-color:#5c4a2a;background:#221d14}
.simscaleline i.sc4{color:#ff9a7a;border-color:#6a3a2c;background:#26180f}
/* 綜合分固定在標題列右端（清空鈕左側）、大字去框，只留分數與檔位 */
.simhd .simtop{margin:0 0 0 auto;padding-left:10px;flex:0 0 auto;text-align:right;min-width:150px}
.simhd .simscaleline{flex:0 0 100%;width:100%;justify-content:flex-end;margin:-1px 0 0;padding:0;gap:5px 6px}
.simhd .simtop .agsum{margin:0;background:none;border:0;padding:0;line-height:1.15;text-align:right}
.simhd .simtop .agbig{display:grid;grid-template-columns:auto auto auto;column-gap:7px;align-items:center;justify-content:end}
.simhd .simtop .agbig b{justify-self:end}
.simhd .simtop .agbig .tier{justify-self:center}
.simhd .simtop .agbig .dl{justify-self:end;white-space:nowrap}
.simhd .simtop .agbig .aglbl{font-size:12px;font-weight:700;color:#9fb0c6;letter-spacing:.5px;white-space:nowrap}
/* 預估達成度：緊貼綜合分下方的小字行，紫色系與紫框「達成度」格同色 */
.simhd .simtop .agach{display:flex;align-items:baseline;justify-content:flex-end;gap:5px;
  margin-top:2px;font-size:11px;color:#8f86ab;white-space:nowrap}
.simhd .simtop .agach b{font-size:13.5px;color:#c9b8ff;font-variant-numeric:tabular-nums}
.simhd .simtop .agach i{font-style:normal;font-size:10.5px;color:#6f6885}
/* 達成度登頂／接近登頂：讓卡池齊的人一眼看到自己排在哪 */
.simhd .simtop .agach em{font-style:normal;font-size:9.5px;line-height:1;padding:2px 5px;
  border-radius:8px;letter-spacing:.3px;transform:translateY(-1px)}
.simhd .simtop .agach.top b{color:#ffd479;text-shadow:0 0 10px rgba(255,200,80,.45)}
.simhd .simtop .agach.top em{background:linear-gradient(135deg,#f9dc86,#c8962a);color:#2a2005;
  font-weight:700;box-shadow:0 0 10px rgba(255,206,90,.35)}
.simhd .simtop .agach.near b{color:#f0c27a}
.simhd .simtop .agach.near em{background:rgba(240,194,122,.14);color:#f0c27a;
  border:1px solid rgba(240,194,122,.34)}
.simhd .simtop .agbig b{font-size:26px;color:#ffdf9a;line-height:1;font-variant-numeric:tabular-nums;
  text-shadow:0 0 14px rgba(255,223,154,.25)}
/* 六卡綜合分分檔：S+ 金色流光（比照滿凸 SSR），往下依次降級 */
.simhd .simtop .agbig b.t1{color:#7c8899;text-shadow:none}
.simhd .simtop .agbig b.t2{color:#a6b6c9;text-shadow:0 0 10px rgba(166,182,201,.16)}
.simhd .simtop .agbig b.t3{color:#8fb8e8;text-shadow:0 0 12px rgba(143,184,232,.3)}
.simhd .simtop .agbig b.t4{color:#ff9a6a;text-shadow:0 0 14px rgba(255,154,106,.38)}
.simhd .simtop .agbig b.t5{background:linear-gradient(100deg,#ff6b6b 0%,#ffa63d 12%,#ffe45e 26%,#7ee787 40%,#4fd6ff 54%,#a78bfa 68%,#ff8fd0 82%,#ff6b6b 100%);
  background-size:320% 100%;-webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  filter:drop-shadow(0 0 6px rgba(255,255,255,.3)) drop-shadow(0 0 18px rgba(150,190,255,.25));
  animation:agRainbow 5s linear infinite}
@keyframes agRainbow{0%{background-position:0% 50%}100%{background-position:320% 50%}}
.simhd .simtop .agbig .tier{font-style:normal;font-size:11px;font-weight:800;letter-spacing:.6px;
  padding:1px 6px;border-radius:6px;line-height:1.55;align-self:center;border:1px solid;white-space:nowrap}
.simhd .simtop .agbig .tier.t1{color:#7c8899;border-color:#39424f;background:#161b22}
.simhd .simtop .agbig .tier.t2{color:#a6b6c9;border-color:#3c4a5c;background:#19212b}
.simhd .simtop .agbig .tier.t3{color:#8fb8e8;border-color:#39536e;background:#131d28}
.simhd .simtop .agbig .tier.t4{color:#ff9a6a;border-color:#6a3f2c;background:#221610}
.simhd .simtop .agbig .tier.t5{color:#12161c;border-color:rgba(255,255,255,.75);font-weight:900;
  background:linear-gradient(100deg,#ff6b6b,#ffa63d,#ffe45e,#7ee787,#4fd6ff,#a78bfa,#ff8fd0);
  box-shadow:0 0 12px rgba(170,205,255,.45)}
.simhd .simtop .agbig b.t0{color:#4b5565;text-shadow:none}
@keyframes agPulse{0%{transform:scale(1);filter:brightness(2.6)}55%{transform:scale(1.24)}100%{transform:scale(1);filter:none}}
.simhd .simtop .agbig .tier.pulse{display:inline-block;animation:agPulse .6s ease-out}
/* 靜態區（借卡建議「新六卡總評」）用的小檔位徽章 */
.btier{display:inline-block;font-style:normal;font-size:10px;font-weight:800;letter-spacing:.4px;
  padding:0 5px;border-radius:5px;line-height:1.6;margin-left:4px;vertical-align:1px;border:1px solid}
.btier.t1{color:#7c8899;border-color:#39424f;background:#161b22}
.btier.t2{color:#a6b6c9;border-color:#3c4a5c;background:#19212b}
.btier.t3{color:#8fb8e8;border-color:#39536e;background:#131d28}
.btier.t4{color:#ff9a6a;border-color:#6a3f2c;background:#221610}
.btier.t5{color:#12161c;border-color:rgba(255,255,255,.7);
  background:linear-gradient(100deg,#ff6b6b,#ffa63d,#ffe45e,#7ee787,#4fd6ff,#a78bfa,#ff8fd0)}
@media (max-width:1180px){
  .simctl{flex-wrap:wrap}
  .simhd .simtop{flex:0 0 100%;width:100%;margin:6px 0 0;padding-left:0}
}
/* ===== 鎖定借卡類型 ===== */
.borlock{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:-2px 0 8px;padding:6px 11px;
  background:#151b23;border:1px solid #2f3946;border-radius:9px}
.borlock .brl{font-size:12.5px;color:#9fb0c6;letter-spacing:.5px;margin-right:4px}
.borlock .brl b{color:#ffe6b0;font-size:13px}
.borlock button{background:#1b2330;border:1px solid #33404f;color:#a9b7c9;border-radius:7px;
  padding:3px 12px;font-size:12px;cursor:pointer;font-weight:600;line-height:1.7;font-family:inherit}
.borlock button:hover{border-color:#5a748f;color:#e8f2ff}
.borlock button.on{background:#3a2f12;border-color:#e0b34a;color:#ffd479;
  box-shadow:0 0 10px rgba(224,179,74,.18)}
.borlock .brsp{flex:1 1 auto}
.borlock button.brrk{background:#16202b;border-color:#3d5876;color:#9ec8f5}
.borlock button.brrk:hover{border-color:#63a8e8;color:#cfe8ff}
.borlock button.brrk.on{background:#12293d;border-color:#5fa8f0;color:#bfe3ff;
  box-shadow:0 0 10px rgba(95,168,240,.22)}
/* 類型色票：鎖定鈕與下方排名同一套顏色 */
.borlock button[data-tc="speed"]{color:#4fc3f7;border-color:rgba(79,195,247,.40);background:rgba(79,195,247,.10)}
.borlock button[data-tc="stam"]{color:#7cb8ff;border-color:rgba(124,184,255,.40);background:rgba(124,184,255,.10)}
.borlock button[data-tc="power"]{color:#ff9f5a;border-color:rgba(255,159,90,.40);background:rgba(255,159,90,.10)}
.borlock button[data-tc="guts"]{color:#ff7a9c;border-color:rgba(255,122,156,.40);background:rgba(255,122,156,.10)}
.borlock button[data-tc="wit"]{color:#5ad1a5;border-color:rgba(90,209,165,.40);background:rgba(90,209,165,.10)}
.borlock button[data-tc="friend"]{color:#c9a4ff;border-color:rgba(201,164,255,.40);background:rgba(201,164,255,.10)}
.borlock button[data-tc="six"]{color:#ffd479;border-color:rgba(255,212,121,.44);background:rgba(255,212,121,.10)}
.borlock button[data-tc="own"]{color:#e6eefb;border-color:rgba(230,238,251,.46);background:rgba(230,238,251,.10)}
.borlock button[data-tc="any"]{color:#f2f8ff;font-weight:800;border:1.5px solid transparent;
  background:linear-gradient(#151b23,#151b23) padding-box,
    linear-gradient(90deg,#ff6b6b,#ffa63d,#ffe45e,#7ee787,#4fd6ff,#a78bfa,#ff8fd0,#ff6b6b) border-box;
  background-size:100% 100%,300% 100%;animation:rbflow 3.4s linear infinite;
  text-shadow:0 0 7px rgba(150,210,255,.55)}
.borlock button[data-tc]:hover{filter:brightness(1.22)}
.borlock button[data-tc].on{box-shadow:0 0 0 1px currentColor,0 0 12px -2px currentColor;filter:brightness(1.16)}
@keyframes rbflow{to{background-position:0 0,300% 0}}
/* 借卡類型推薦優先級（總分排行鈕左側） */
.bordir{display:inline-flex;flex-wrap:wrap;align-items:center;gap:3px 4px;font-size:11.5px;color:#8b97a8;
  max-width:100%;flex:1 1 100%;order:9;margin-top:2px}
.bordir[hidden]{display:none}
.bordir em{font-style:normal;font-size:11px;color:#7f8c9e;letter-spacing:.4px;margin-right:4px}
.bordir .gt{color:#46536a;font-size:10px}
.bordir .sep{flex:0 0 9px;width:9px;text-align:center}
.bordir .note{margin-left:6px;white-space:nowrap}
.bordir button{display:inline-flex;align-items:center;gap:3px;width:86px;padding:1px 5px;border-radius:7px;
  border:1px solid transparent;background:rgba(255,255,255,.02);font-family:inherit;font-size:11.5px;
  font-weight:600;color:#a9b7c9;cursor:pointer;line-height:1.6;
  transition:color .12s,border-color .12s,box-shadow .12s,background .12s}
.bordir button .d{flex:0 0 5px;width:5px;height:5px;border-radius:50%;background:transparent}
.bordir button.cur .d{background:#7fb7e8;box-shadow:0 0 5px rgba(127,183,232,.85)}
.bordir button span{flex:1 1 auto;text-align:left;white-space:nowrap}
.bordir button b{margin-left:auto;font-weight:700;color:#c3d4e6;font-variant-numeric:tabular-nums;font-size:11px}
.bordir button:hover{color:#ffe6b0;border-color:rgba(255,230,176,.45)}
.bordir button.on{color:#ffd479;border-color:rgba(255,212,121,.6);background:rgba(255,212,121,.09);
  box-shadow:0 0 10px rgba(255,212,121,.35),inset 0 0 0 1px rgba(255,212,121,.16)}
.bordir button.on b{color:#ffdf9a}
/* 優先條同色票（與鎖定鈕、下方排名一致） */
.bordir button.tc-speed{color:#4fc3f7;border-color:rgba(79,195,247,.34)}
.bordir button.tc-speed .d{background:rgba(79,195,247,.85)}
.bordir button.tc-stam{color:#7cb8ff;border-color:rgba(124,184,255,.34)}
.bordir button.tc-stam .d{background:rgba(124,184,255,.85)}
.bordir button.tc-power{color:#ff9f5a;border-color:rgba(255,159,90,.34)}
.bordir button.tc-power .d{background:rgba(255,159,90,.85)}
.bordir button.tc-guts{color:#ff7a9c;border-color:rgba(255,122,156,.34)}
.bordir button.tc-guts .d{background:rgba(255,122,156,.85)}
.bordir button.tc-wit{color:#5ad1a5;border-color:rgba(90,209,165,.34)}
.bordir button.tc-wit .d{background:rgba(90,209,165,.85)}
.bordir button.tc-friend{color:#c9a4ff;border-color:rgba(201,164,255,.34)}
.bordir button.tc-friend .d{background:rgba(201,164,255,.85)}
.bordir button.tc-six{color:#ffd479;border-color:rgba(255,212,121,.38)}
.bordir button.tc-six .d{background:rgba(255,212,121,.85)}
.bordir button.tc-own{color:#e6eefb;border-color:rgba(230,238,251,.40)}
.bordir button.tc-own .d{background:rgba(230,238,251,.85)}
.bordir button.tc-any{color:#f2f8ff;border-color:transparent;background:
  linear-gradient(rgba(21,27,35,.92),rgba(21,27,35,.92)) padding-box,
  linear-gradient(90deg,#ff6b6b,#ffa63d,#ffe45e,#7ee787,#4fd6ff,#a78bfa,#ff8fd0,#ff6b6b) border-box;
  background-size:100% 100%,300% 100%;animation:rbflow 3.4s linear infinite;
  text-shadow:0 0 7px rgba(150,210,255,.5)}
.bordir button.tc-any .d{background:rgba(255,255,255,.9)}
.bordir button[class*="tc-"]:hover{filter:brightness(1.2)}
.brsep{font-size:10px;color:#4f5c6e;text-align:center;padding:1px 0;letter-spacing:1px}
/* ===== 總分排行：左右兩欄（左＝借卡優先＋我的方案，右＝卡的排行） ===== */
.brcols{display:grid;grid-template-columns:minmax(248px,.82fr) minmax(300px,1.18fr);gap:12px;align-items:start}
.brcol{min-width:0}
.brcol.c1{padding-right:12px;border-right:1px dashed #2c3a49}
.drhd{display:flex;align-items:baseline;gap:7px;margin:0 0 5px}
.drhd b{font-size:11.5px;color:#ffe6b0;letter-spacing:.5px}
.drhd span{font-size:10.5px;color:#6f7d90}
.drhd.sub{margin-top:9px;padding-top:7px;border-top:1px dashed #2f3d4d}
.drrow{display:flex;align-items:center;gap:7px;padding:3px 6px;border-radius:7px;cursor:pointer;
  font-size:11.5px;color:#c7d3e2;border:1px solid transparent}
.drrow:hover{background:#16202b;border-color:#2f4152}
.drrow.top .drn{color:#ffd479}
.drrow.on{background:#12293d;border-color:#5fa8f0}
.drrow.cur:hover{background:linear-gradient(90deg,rgba(255,212,121,.15),rgba(255,212,121,.05));border-color:#ffd479}
.drrow.cur{position:relative;background:linear-gradient(90deg,rgba(255,212,121,.13),rgba(255,212,121,.04));border-color:rgba(255,212,121,.7);box-shadow:0 0 12px -5px rgba(255,212,121,.65);cursor:default}
.drrow.cur::before{content:'★';position:absolute;top:-6px;left:-5px;width:15px;height:15px;border-radius:50%;background:#ffd479;color:#2b1f05;font-size:9px;line-height:15px;text-align:center;font-weight:800;box-shadow:0 1px 3px rgba(0,0,0,.45)}
.drrow.cur .drn{color:#ffe0a0;font-weight:800}
.drrow.cur .drbar i{background:linear-gradient(90deg,#b06a16,#ffb347,#ffe08a)!important}
.drrow.cur .drv{color:#ffe0a0;font-weight:700}
.drrow.cur .drtag{color:#2b1f05;border-color:#ffd479;background:#ffd479;font-weight:800}
.drrow .drn{min-width:52px;max-width:86px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;
  color:#cfdaea;font-weight:600}
.drrow .drbar{flex:1 1 auto;height:6px;background:#1b2530;border-radius:4px;overflow:hidden}
.drrow .drbar i{display:block;height:100%;background:linear-gradient(90deg,#3d7fb8,#6fd0f0);border-radius:4px}
.drrow.top .drbar i{background:linear-gradient(90deg,#b98a2e,#ffd479)}
.drrow.dk .drbar i{background:linear-gradient(90deg,#2f7a58,#7fd3a0)}
.uicf-in{width:100%;box-sizing:border-box;background:#0f1620;border:1px solid #33404f;color:#e6eefb;
  border-radius:8px;padding:7px 9px;font-size:13px;outline:none}
.uicf-in:focus{border-color:#5fa8f0;box-shadow:0 0 0 2px rgba(95,168,240,.15)}
.drrow .drtag{font-size:9.5px;color:#7fd3a0;border:1px solid rgba(127,211,160,.35);
  border-radius:5px;padding:0 4px;line-height:14px;flex:0 0 auto}

.drrow .drv{font-style:normal;color:#9fd8ff;font-variant-numeric:tabular-nums;min-width:42px;text-align:right}
.drrow em{font-style:normal;font-size:10.5px;color:#7f8c9e;min-width:44px;text-align:right}
/* ===== 我的方案（自訂卡組） ===== */
.mysav{display:flex;flex-wrap:wrap;align-items:center;gap:4px 6px;font-size:11.5px;color:#8b97a8;
  margin:-3px 0 10px;padding:6px 10px;background:#101922;border:1px dashed #2f4152;border-radius:9px}
.mysav[hidden]{display:none}
.mysav em{font-style:normal;font-size:11px;color:#7f8c9e;letter-spacing:.4px;margin-right:2px}
.mychip{display:inline-flex;align-items:center;gap:6px;padding:2px 8px;border:1px solid #3a4b60;
  border-radius:8px;background:#16202b;color:#cfe0f2;cursor:pointer;font-size:11.5px}
.mychip:hover{border-color:#6fa8dd;color:#eaf4ff}
.mychip b{font-weight:600;color:#ffe6b0}
.mychip i{font-style:normal;color:#7fd3a0;font-variant-numeric:tabular-nums}
.mychip.bad{border-style:dashed;opacity:.7}
.mydel{color:#6b7a8c;cursor:pointer;padding:0 3px;font-size:12px;line-height:1}
.mydel:hover{color:#ff8b8b}
.mysav .myempty{font-size:10.5px;color:#63708a}
.mysav .mybtns{display:inline-flex;gap:5px;margin-left:auto;flex:0 0 auto}
.myb{border:1px solid #3a4b60;background:#16202b;color:#cfe0f2;border-radius:7px;
  padding:2px 9px;font-size:11px;cursor:pointer;line-height:1.7;font-family:inherit}
.myb.sav{background:#1a2621;border-color:#3f6a54;color:#a8e6c0}
.myb.sav:hover{border-color:#66c79a;color:#d8fff0}
.myb.shr{background:#2a2410;border-color:#7a6428;color:#ffe0a3}
.myb.shr:hover{border-color:#d4b44e;color:#fff3d0}
.myb.imp{background:#141f2c;border-color:#3a628a;color:#a9d2f5}
.myb.imp:hover{border-color:#6aa9e0;color:#ddedff}
.mydlg{padding:0 16px 6px}
.myhint{font-size:11px;color:#8b97a8;line-height:1.7;margin:0 0 7px}
.myhint b{color:#ffe6b0;font-weight:600}
.mysel{max-height:210px;overflow:auto;margin:0 0 4px}
.mysel .op{display:flex;align-items:center;gap:7px;padding:5px 8px;border:1px solid #2c3a49;
  border-radius:7px;margin:0 0 5px;cursor:pointer;font-size:12px;color:#c7d3e2}
.mysel .op.on{border-color:#5fa8f0;background:#12293d}
.mysel .op input{margin:0;accent-color:#5fa8f0}
.mysel .op b{font-weight:600;color:#e6eefb}
.mysel .op i{font-style:normal;color:#7fd3a0;margin-left:auto;font-variant-numeric:tabular-nums}
.myshare-in,.myimp-in{width:100%;box-sizing:border-box;background:#0f1620;border:1px solid #33404f;
  color:#cfe0f2;border-radius:7px;padding:6px 8px;font-size:11px;
  font-family:ui-monospace,Consolas,monospace;resize:none;line-height:1.5}
.myshare-in{height:54px}
.myimp-in{height:72px}
.myshare-in:focus,.myimp-in:focus{outline:none;border-color:#5fa8f0}
.myerr{color:#ff9a9a;font-size:11px;margin:6px 0 0;line-height:1.6}
.myok{color:#7fd3a0;font-size:11px;margin:6px 0 0}
.myslots{display:flex;flex-wrap:wrap;gap:4px;margin:0 0 2px}
.myslots span{font-size:10.5px;color:#b9c8db;border:1px solid #2c3a49;border-radius:6px;
  padding:1px 6px;background:#131c26}
.myslots span.miss{border-color:#8a4a4a;color:#ffb3b3;background:#241417}
.myslots span.lend{border-style:dashed;color:#9fb4cc}
.borlock button.brmy{background:#1a2621;border-color:#3f6a54;color:#a8e6c0}
.borlock button.brmy:hover{border-color:#66c79a;color:#d8fff0}
.mygrp{margin-top:9px;padding-top:8px;border-top:1px dashed #2f3d4d}
.myghd{display:flex;align-items:baseline;gap:8px;margin-bottom:3px}
.myghd b{font-size:11.5px;color:#ffe6b0;letter-spacing:.5px}
.myghd span{font-size:10.5px;color:#6f7d90}
.myrow{display:flex;align-items:center;gap:8px;padding:3px 6px;border-radius:7px;cursor:pointer;
  font-size:11.5px;color:#c7d3e2}
.myrow:hover{background:#16202b}
.myrow b{min-width:56px;color:#ffe6b0;font-weight:600}
.myrow i{font-style:normal;color:#9fd8ff;font-variant-numeric:tabular-nums}
.myrow em{font-style:normal;margin-left:auto;font-size:10.5px;color:#7f8c9e}
/* ===== 鎖定總分排行（借卡候選條形榜）===== */
.borrank{margin:-3px 0 10px;padding:9px 12px 10px;background:#111820;border:1px solid #2b3644;border-radius:10px}
.borrank[hidden]{display:none}
.brhd{display:flex;align-items:center;gap:8px;margin-bottom:7px;flex-wrap:wrap}
.brhd b{font-size:12.5px;color:#ffe6b0;letter-spacing:.6px}
.brhd .brsub{font-size:11px;color:#7f8c9e}
.brhd .brx{margin-left:auto;background:none;border:1px solid #33404f;color:#9fb0c6;
  border-radius:6px;font-size:11px;padding:1px 8px;cursor:pointer;font-family:inherit}
.brhd .brx:hover{color:#ffe6b0;border-color:#7a6326}
.brlist{display:grid;gap:4px}
.brrow{display:grid;grid-template-columns:20px minmax(150px,2fr) minmax(70px,1fr) 58px 52px;
  gap:8px;align-items:center;padding:3px 6px;border-radius:6px;font-size:12px;color:#bcc8d6}
.brrow .brk{font-size:10.5px;color:#6f7d90;text-align:right;font-variant-numeric:tabular-nums}
.brrow .brnm{display:flex;flex-direction:column;gap:1px;min-width:0;overflow:hidden}
.brrow .brnm .bn{display:flex;align-items:baseline;gap:5px;min-width:0;line-height:1.3}
.brrow .brnm b{font-weight:600;color:#dbe7f4;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.brrow .brnm i{font-style:normal;font-size:10px;color:#75828f;line-height:1.3;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.brrow .brnm em{font-style:normal;font-size:10px;color:#7f8c9e;margin-left:0;flex:0 0 auto}
.brrow .brnm em.cur{color:#63b8ff;font-weight:700}
/* 類型標籤配色：與 UI標準 的六色一致，一眼分得出速／持／力／意／智／友人 */
.brrow .brnm em.tp{font-weight:700;padding:0 4px;border-radius:4px;border:1px solid transparent}
.brrow .brnm em.tp-speed{color:#4fc3f7;background:rgba(79,195,247,.12);border-color:rgba(79,195,247,.38)}
.brrow .brnm em.tp-stamina{color:#7cb8ff;background:rgba(124,184,255,.12);border-color:rgba(124,184,255,.38)}
.brrow .brnm em.tp-power{color:#ff9f5a;background:rgba(255,159,90,.12);border-color:rgba(255,159,90,.38)}
.brrow .brnm em.tp-guts{color:#ff7a9c;background:rgba(255,122,156,.12);border-color:rgba(255,122,156,.38)}
.brrow .brnm em.tp-wit{color:#5ad1a5;background:rgba(90,209,165,.12);border-color:rgba(90,209,165,.38)}
.brrow .brnm em.tp-friend{color:#c9a4ff;background:rgba(201,164,255,.12);border-color:rgba(201,164,255,.38)}
.brbase{display:flex;align-items:center;gap:7px;margin:2px 0 8px;padding:5px 9px;border-radius:8px;
  background:rgba(255,255,255,.03);border:1px dashed #2f3b4b;font-size:11.5px;color:#9fb0c6;flex-wrap:wrap}
.brbase .bsb{font-weight:700;padding:0 6px;border-radius:5px;border:1px solid transparent;line-height:1.75}
.brbase .b-own{color:#e6eefb;background:rgba(230,238,251,.10);border-color:rgba(230,238,251,.4)}
.brbase .b-six{color:#ffd479;background:rgba(255,212,121,.10);border-color:rgba(255,212,121,.42)}
.brbase .b-any{color:#0d1117;font-weight:800;border-color:transparent;
  background:linear-gradient(90deg,#ff6b6b,#ffa63d,#ffe45e,#7ee787,#4fd6ff,#a78bfa,#ff8fd0,#ff6b6b);
  background-size:300% 100%;animation:rbflow 3.4s linear infinite}
.brbase b{color:#cfe0f2;font-variant-numeric:tabular-nums;margin-right:6px}
.brbase em{font-style:normal;color:#7fb7e8}
.brrow .brnm em.tp-own{color:#e6eefb;background:rgba(230,238,251,.12);border-color:rgba(230,238,251,.4)}
.brrow .brnm em.tp-any{color:#0d1117;font-weight:800;border-color:transparent;
  background:linear-gradient(90deg,#ff6b6b,#ffa63d,#ffe45e,#7ee787,#4fd6ff,#a78bfa,#ff8fd0,#ff6b6b);
  background-size:300% 100%;animation:rbflow 3.4s linear infinite}
.brrow .brbar{height:8px;background:#1a222d;border-radius:5px;border:1px solid #253141;overflow:hidden}
.brrow .brbar i{display:block;height:100%;border-radius:4px;
  background:linear-gradient(90deg,#35608c,#5fa0d8)}
.brrow .brv{text-align:right;font-weight:700;color:#cfe0f2;font-variant-numeric:tabular-nums}
.brrow .brd{text-align:right;font-size:10.5px;color:#7a8798;font-variant-numeric:tabular-nums}
.brrow.top .brbar i{background:linear-gradient(90deg,#9a6a17,#ffcf6e)}
.brrow.top .brv{color:#ffdf9a}
.brrow.top .brd{color:#c8a24e}
/* 使用中那張：排第一仍是金色，掉到後面就轉綠（分數被降凸拉低） */
.brrow.cur:not(.top) .brbar i{background:linear-gradient(90deg,#2c7a4e,#4ad07a)}
.brrow.cur:not(.top) .brv{color:#7fe0a8}
.brrow.cur:not(.top) .brd{color:#5fae7d}
.brrow.cur{background:#16222f;box-shadow:inset 0 0 0 1px #3d6288}
.brrow.cur .brnm{color:#bfe3ff}
.brrow.cur .brnm em.cur{color:#63b8ff}
.brempty{font-size:11.5px;color:#7f8c9e;padding:2px 2px 1px}
/* ===== 卡型（張數即時調整）===== */
.simtype{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;margin:0 0 10px;padding:7px 11px;
  background:#151b23;border:1px solid #2f3946;border-radius:9px}
.simtype .cfgnm{font-size:12.5px;color:#9fb0c6;letter-spacing:.5px;margin-right:4px}
.simtype .cfgnm b{color:#ffe6b0;font-size:13.5px;margin:0 3px}
.simtype .cfgnm em{font-style:normal;color:#6d7a8b;font-size:11px;margin-left:5px}
.simtype .cfgclr{margin-left:auto;background:#16202b;border:1px solid #3d5876;color:#9ec8f5;border-radius:999px;padding:3px 10px;font-size:11px;cursor:pointer}
.simtype .cfgclr:hover{border-color:#63a8e8;color:#cfe8ff}
.cfgw{display:inline-flex;align-items:center;gap:5px;font-size:12px;color:#9fb0c6;
  border:1px solid #35404f;border-radius:8px;padding:3px 7px 3px 9px;background:#11161d}
.cfgw i{font-style:normal;color:#8b97a8}
.cfgw b{min-width:13px;text-align:center;color:#ffe6b0;font-size:13px}
.cfgm{width:20px;height:20px;border-radius:5px;border:1px solid #3a4657;background:#1b212a;color:#b9c8dc;
  font-size:13px;line-height:1;cursor:pointer;padding:0;font-family:inherit}
.cfgm:hover{border-color:#5a748f;color:#e8f2ff}
.cfgr{margin-left:auto;background:#1b212a;border:1px solid #3a4657;color:#9fb0c6;border-radius:6px;
  font-size:11.5px;padding:3px 9px;cursor:pointer;font-family:inherit}
.cfgr:hover{color:#ffe6b0;border-color:#7a6326}
/* ===== 選卡彈窗 ===== */
#simpick{position:fixed;inset:0;z-index:9000;display:none}
#simpick.on{display:block}
.spmask{position:absolute;inset:0;background:rgba(6,9,13,.72)}
.spbox{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:min(1080px,94vw);
  height:min(760px,88vh);background:#161b22;border:1px solid #3a4657;border-radius:14px;
  display:flex;flex-direction:column;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.6)}
.sphead{display:flex;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid #2a323e;
  background:#1b222c}
.sphead b{font-size:16px;color:#ffe6b0;letter-spacing:1px}
.spwho{font-size:12px;color:#8b97a8;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.spclose{margin-left:auto;background:none;border:none;color:#8b97a8;font-size:18px;cursor:pointer}
.spclose:hover{color:#ff9d9d}
.spfilters{padding:10px 16px 6px;border-bottom:1px solid #2a323e;background:#181e26}
.spfilters .frow{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:7px;align-items:center;width:100%}
.spfilters .flabel{font-size:13px;font-weight:700;color:#e8c377;letter-spacing:.06em;
  margin-right:4px;min-width:4.6em;white-space:nowrap}
.spfilters .fb{font-size:12.5px;padding:3px 9px;border-radius:6px;border:1px solid #2f3a48;background:#1b212a;
  color:#96a3b4;cursor:pointer;font-family:inherit}
.spfilters .fb.on{background:#3a2f14;border-color:#7a6326;color:#f0cf8c}
/* 類型（五維＋友人）按 UI標準 attr 上字色，未選中時也看得清 */
.spfilters .fb[data-k="type"][data-v="速度"]{color:#4fc3f7;border-color:rgba(79,195,247,.4)}
.spfilters .fb[data-k="type"][data-v="持久力"]{color:#7cb8ff;border-color:rgba(124,184,255,.4)}
.spfilters .fb[data-k="type"][data-v="力量"]{color:#ff9f5a;border-color:rgba(255,159,90,.4)}
.spfilters .fb[data-k="type"][data-v="意志力"]{color:#ff7a9c;border-color:rgba(255,122,156,.4)}
.spfilters .fb[data-k="type"][data-v="智力"]{color:#5ad1a5;border-color:rgba(90,209,165,.4)}
.spfilters .fb[data-k="type"][data-v="友人團體"]{color:#c9a4ff;border-color:rgba(201,164,255,.4)}
.spfilters .fb[data-k="type"].on{color:#f0cf8c;border-color:#7a6326;background:#3a2f14}
/* 自有卡庫／總庫全部：固定寬度，切換時不推動左右元素 */
.spfilters .fb.sown{flex:0 0 6.4em;text-align:center}
.spfilters .frow>.spcount{flex:0 0 12em;min-width:12em;text-align:right;white-space:nowrap;
  overflow:hidden;margin-top:0;font-size:11px}
.spq{flex:1;min-width:200px;background:#12161c;border:1px solid #35404f;border-radius:7px;color:#e8edf5;
  font-size:13px;padding:5px 9px;outline:none;font-family:inherit}
.srhit{font-size:11px;color:#c8b06a;margin-top:3px}
.srhit b{color:#ffd98a;font-weight:700}
.spcount{font-size:11.5px;color:#5f6a79;margin-top:2px}
.spresults{flex:1;overflow-y:auto;padding:10px 14px 16px}
.srow{display:flex;gap:14px;align-items:flex-start;padding:12px 14px;border-radius:10px;cursor:pointer;
  border:1px solid transparent;border-bottom:1px solid #232b36}
.srow:hover{background:#1e2530;border-color:#3a4657}
.srow .pico{margin-top:2px}
.srmain{flex:1;min-width:0}
.srmain .srn{font-size:16px;font-weight:700;color:#eef4ff}
.srmain .sru{font-size:12.5px;color:#9fb0c6;margin-left:7px}
.srtags{display:flex;flex-wrap:wrap;gap:5px;margin-top:5px}
.srtags span{font-size:11.5px;padding:1px 7px;border-radius:5px;background:#232b36;color:#93a0b2;
  border:1px solid #2f3846}
/* 屬性色（同 UI標準.json attr，與自有馬娘庫五維一致） */
.srtags .a-spd{background:rgba(79,195,247,.16);color:#4fc3f7;border-color:rgba(79,195,247,.48)}
.srtags .a-sta{background:rgba(124,184,255,.16);color:#7cb8ff;border-color:rgba(124,184,255,.48)}
.srtags .a-pow{background:rgba(255,159,90,.16);color:#ff9f5a;border-color:rgba(255,159,90,.48)}
.srtags .a-gut{background:rgba(255,122,156,.16);color:#ff7a9c;border-color:rgba(255,122,156,.48)}
.srtags .a-wit{background:rgba(90,209,165,.16);color:#5ad1a5;border-color:rgba(90,209,165,.48)}
.srtags .a-fr{background:rgba(201,164,255,.16);color:#c9a4ff;border-color:rgba(201,164,255,.48)}
/* 稀有度：SSR 彩虹（UI標準 rarity_frame.SSR）、SR 金 */
.srtags .r-ssr{background:linear-gradient(90deg,#ff6b9d 0 20%,#ffd75e 20% 40%,#5ee6a8 40% 60%,
  #5ed0ff 60% 80%,#c48cff 80% 100%);color:#3a1508;border-color:#ffd75e;font-weight:800}
.srtags .r-sr{background:linear-gradient(180deg,#ffe9b0,#dfae45 52%,#8f6a1d);color:#2a1c00;
  border-color:#b98a12;font-weight:800}
.srsk{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}
.srsk .skl{font-size:11.5px;padding:1px 6px}
.srnum{flex:0 0 132px;text-align:right;font-size:11.5px;color:#8b97a8;line-height:1.6;white-space:nowrap}
.srnum b{display:block;font-size:19px;color:#ffe6b0;font-weight:800}
.srnum i{font-style:normal;color:#7ee2a8}
.sspn{font-style:normal;color:#7b8798;font-size:11px;margin-left:4px}
.srmis{color:#e8998f;font-size:11px;border:1px solid #6a3a34;background:#2e1e1b;border-radius:4px;padding:0 5px}
.srok{color:#7ee2a8;font-size:11px;border:1px solid #3f6b4d;background:#1c2a22;border-radius:4px;padding:0 5px}
.dthd{color:#8b97a8;font-size:10px;display:block;margin-top:-2px}
.srnum b.dtp{color:#8ee6b0}
.srnum b.dtn{color:#e8998f}
.spchips{display:flex;flex-wrap:wrap;gap:4px}
.spchips .tag{font-size:11px;background:#26303c;border:1px solid #3a4657;color:#cfdae8;border-radius:5px;
  padding:0 6px;cursor:pointer}
.spchips .tag:hover{color:#ff9d9d}
.spqwrap{position:relative;flex:1;min-width:260px;display:flex}
.spqwrap .spq{flex:1;min-width:220px}
.spsuglist{position:absolute;left:0;top:100%;z-index:6;background:#11161d;border:1px solid #3a4657;
  border-radius:8px;min-width:260px;max-height:264px;overflow-y:auto;display:none;padding:3px 0;
  box-shadow:0 14px 34px rgba(0,0,0,.55)}
.spsuglist.on{display:block}
.spsuglist div{padding:4px 10px;font-size:12.5px;color:#c9d5e4;cursor:pointer;display:flex;
  align-items:center;gap:6px}
.spsuglist div:hover,.spsuglist div.hi{background:#22303f}
.spsuglist div em{font-style:normal;font-size:10.5px;color:#7b8798;margin-left:auto}
.spsuglist div .dot{width:7px;height:7px;border-radius:50%;flex:0 0 auto;background:#8b97a8}
.spsuglist .none{padding:6px 10px;font-size:12px;color:#6f7d8c;display:block;cursor:default;background:none}
.simtoast{position:fixed;left:50%;bottom:40px;transform:translateX(-50%);background:#241d10;
  border:1px solid #7a6326;color:#f0cf8c;font-size:13px;padding:8px 16px;border-radius:9px;z-index:9500;
  display:none}
"""

MODAL = r"""
<div id="simpick">
  <div class="spmask"></div>
  <div class="spbox">
    <div class="sphead"><b>選擇支援卡</b><span class="spwho"></span>
      <button class="sprev" style="display:none">↺ 上一張</button><button class="spclose">✕</button></div>
    <div class="spfilters">
      <div class="frow"><span class="spqwrap"><input class="spq" placeholder="搜尋 卡名／馬娘名／技能／加成欄位（空格分隔多詞，如：訓練 友情）"><span class="spsuglist"></span></span>
        <button class="fb sfb sown on" data-k="own" data-v="1">自有卡庫</button>
        <button class="fb sfb sown" data-k="own" data-v="">總庫全部</button>
        <span class="spcount"></span></div>
      <div class="frow"><span class="flabel">類型</span>
        <button class="fb sfb on" data-k="type" data-v="">全部</button>
        <button class="fb sfb" data-k="type" data-v="速度">速度</button>
        <button class="fb sfb" data-k="type" data-v="持久力">持久力</button>
        <button class="fb sfb" data-k="type" data-v="力量">力量</button>
        <button class="fb sfb" data-k="type" data-v="意志力">意志力</button>
        <button class="fb sfb" data-k="type" data-v="智力">智力</button>
        <button class="fb sfb" data-k="type" data-v="友人團體">友人團體</button>
      </div>
      <div class="frow"><span class="flabel">稀有</span>
        <button class="fb sfb on" data-k="rar" data-v="">全部</button>
        <button class="fb sfb" data-k="rar" data-v="SSR">SSR</button>
        <button class="fb sfb" data-k="rar" data-v="SR">SR</button>
        <button class="fb sfb" data-k="rar" data-v="R">R</button>
      </div>
      <div class="frow"><span class="flabel">距離</span>
        <button class="fb sfb" data-k="dist" data-v="短距離">短距離</button>
        <button class="fb sfb" data-k="dist" data-v="一哩">一哩</button>
        <button class="fb sfb" data-k="dist" data-v="中距離">中距離</button>
        <button class="fb sfb" data-k="dist" data-v="長距離">長距離</button>
        <button class="fb sfb" data-k="dist" data-v="通用">通用</button>
      </div>
      <div class="frow"><span class="flabel">腳質</span>
        <button class="fb sfb" data-k="style" data-v="領頭">領頭</button>
        <button class="fb sfb" data-k="style" data-v="前列">前列</button>
        <button class="fb sfb" data-k="style" data-v="居中">居中</button>
        <button class="fb sfb" data-k="style" data-v="後追">後追</button>
        <button class="fb sfb" data-k="style" data-v="通用">通用</button>
      </div>
      <div class="frow"><span class="flabel">凸數</span>
        <button class="fb sfb" data-k="cx" data-v="0">0</button>
        <button class="fb sfb" data-k="cx" data-v="1">1</button>
        <button class="fb sfb" data-k="cx" data-v="2">2</button>
        <button class="fb sfb" data-k="cx" data-v="3">3</button>
        <button class="fb sfb" data-k="cx" data-v="4">4（滿）</button>
      </div>
      <div class="frow"><span class="flabel">排序</span>
        <select class="spsort">
          <option value="score">總分增幅</option>
          <option value="tr">訓練效果</option>
          <option value="fr">友情</option>
          <option value="yk">幹勁</option>
          <option value="sp">擅長率</option>
          <option value="name">名稱</option>
        </select>
      </div>
      <div class="frow"><span class="flabel">技能類型</span>
        <button class="fb sfb" data-k="cat" data-v="0">速度</button>
        <button class="fb sfb" data-k="cat" data-v="1">回復</button>
        <button class="fb sfb" data-k="cat" data-v="3">加速</button>
        <button class="fb sfb" data-k="cat" data-v="2">妨害</button>
        <button class="fb sfb" data-k="cat" data-v="4">賽場條件</button>
        <button class="fb sfb" data-k="cat" data-v="5">視野</button>
      </div>
      <div class="frow"><span class="flabel">指定技能</span><span class="spchips"></span>
        <span style="font-size:11px;color:#6f7d8c">上方搜尋欄輸入技能名→點候選加入，可多選取交集</span>
      </div>
      <div class="spcount" style="margin-bottom:2px">點卡片即填入卡位；再點同張卡可換人。<b>凸數</b>篩選對自有卡用實際凸數，總庫卡按滿破計。</div>
    </div>
    <div class="spresults"></div>
  </div>
</div>
<div class="simtoast"></div>
"""

JS = r"""
(function(){
  var D=window.SIMDATA; if(!D) return;
  var DSH={1:'短距離',2:'一哩',3:'中距離',4:'長距離'};
  var DTG={1:'短距',2:'一哩',3:'中距',4:'長距'};
  var NEED={1:30,2:34,3:40,4:50};
  var CXC=[.6,.75,.9,1.05,1.2]; /* 僅用於排序提示，不用於計分 */
  var LV0={R:20,SR:25,SSR:30}, RAR_LV={R:40,SR:45,SSR:50};
  /* Q163：台服週年後不再看實際等級，自有卡等級一律由凸數換算；
     起點依稀有度（R 20／SR 25／SSR 30），每凸 +5，封頂依稀有度（R 40／SR 45／SSR 50）。 */
  function capLv(rar,cx,mx){
    var r=String(rar||'SSR').toUpperCase(), v=(LV0[r]||30)+5*Math.max(0,Math.min(4,(cx|0))), c=RAR_LV[r]||50;
    return Math.min(v,c,mx||999);
  }
  function effLv(c){
    if(!c)return 30;
    return capLv(c.r,c.cx,c.mx);
  }
  var AGPCT={'訓練效果':1,'友情':1,'幹勁':1,'競賽':1,'粉絲':1,'靈感':1};
  var AGLB=[['訓練效果','訓練效果'],['友情','友情加成'],['幹勁','幹勁效果'],['擅長率','擅長率'],
            ['靈感','靈感發生率'],['靈感Lv','靈感Lv'],['初期情誼','初期情誼'],['競賽','競賽加成'],
            ['粉絲','粉絲加成'],['技能Pt','技能Pt'],['初期技能Pt','初期技能Pt'],['初期屬性','初期屬性'],
            ['支援協力','支援協力'],['屬性加成','屬性加成']];
  var AGTH={'訓練效果':[50,58,65],'友情':[160,170,180],'幹勁':[80,95,110],'擅長率':[270,290,305],
            '靈感':[90,100,110],'靈感Lv':[5,6,7],'初期情誼':[130,150,165],'競賽':[30,35,45],
            '粉絲':[60,70,80],'技能Pt':[25,31,33],'初期屬性':[150,165,180],'屬性加成':[6,7,8]};
  var CATC={0:'c-spd',1:'c-rec',2:'c-deb',3:'c-acc',4:'c-con',5:'c-vw',6:'c-uni'};
  function icOf(n){try{return (window.SKIC||{})[n]||'';}catch(e){return '';}}
  function icAttr(n){var i=icOf(n);return i?' data-ic="'+i+'"':'';}
  var SID={'領頭':1,'前列':2,'居中':3,'後追':4};
  var GRD={1:'草地',2:'沙地'};
  var OWNK={}, SKD=null;
  var T2S=window.__T2S||{};
  /* 冷資料：全庫借卡池 all、加成矩陣 bx、技能說明 skd、技能名 skills 都放這裡，
     第一次真正用到才解析，避免首屏白白吃下 300 多 KB 的 JSON。 */
  function CLD(){
    if(window._SIMCOLD)return window._SIMCOLD;
    var el=document.getElementById('sim-cold'),o={},
        txt=((el&&el.textContent)||'{}').replace(/^\s+|\s+$/g,'');
    try{
      if(txt.charAt(0)==='{'||txt.charAt(0)==='['){o=JSON.parse(txt);}
      else{
        /* Q67：冷資料 gzip+base64，用內嵌 fflate 同步解壓；舊版純 JSON 仍相容 */
        var bs=atob(txt),n=bs.length,u=new Uint8Array(n),bi;
        for(bi=0;bi<n;bi++){u[bi]=bs.charCodeAt(bi);}
        var plain=(window.fflate&&window.fflate.gunzipSync)?window.fflate.gunzipSync(u):null;
        if(!plain)throw new Error('cold: no gunzip');
        o=JSON.parse(new TextDecoder('utf-8').decode(plain));
      }
    }catch(e){o={};}
    var bk=o.bk||D.bk||[],raw=o.bx||{},exp={},id,k,i,j,row,cx,lv,t,d,m;
    for(id in raw){
      var a=raw[id],cxo={};
      for(i=0;i<a.length;i++){
        row=a[i];cx=String(row[0]);lv=String(row[1]);
        t=cxo[cx]||(cxo[cx]={});d=t[lv]||(t[lv]={});
        for(j=2;j<row.length;j+=2){d[bk[row[j]]]=row[j+1];}
      }
      exp[id]=cxo;
    }
    o.bx=exp;window._SIMCOLD=o;return o;
  }
  function skd(){ if(!SKD){ SKD=CLD().skd||{}; } return SKD; }
  var CATN={0:'速度',1:'回復',2:'妨害',3:'加速',4:'條件',5:'視野',6:'獨特'};
  var CATCOL=['#eef2f8','#5aa8ef','#e35b5b','#f2b93c','#5ec46a','#b177e6','#9fe7b6'];
  D.own.forEach(function(c){ c.srcOwn=true; OWNK[c.n+'|'+c.t]=c; });
  /* 簡繁／跳字歸一：先把字串轉到簡體，再比對 */
  function nrm(s){var t=String(s==null?'':s).toLowerCase().replace(/[\s\u3000○◎×・·\-_（）()「」『』\[\]／\/,，、。！!？?]/g,'');
    var o='';for(var i=0;i<t.length;i++){var ch=t.charAt(i);o+=(T2S[ch]||ch);}return o;}
  function fz(hay,q){if(!q)return true;if(window.__HITS2)return window.__HITS2(q,[hay]);
    if(hay.indexOf(q)>=0)return true;
    var i=0;for(var j=0;j<hay.length&&i<q.length;j++){if(hay.charAt(j)===q.charAt(i))i++;}return i===q.length;}
  function hay(c){
    if(c._nh==null){var a=[c.n||'',c.t||''];(c.sk||[]).forEach(function(s){a.push(s[0]);});c._nh=nrm(a.join(' '));}
    return c._nh;
  }
  function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
  function tier(v,ts){var o=0,p=0;for(var i=0;i<ts.length;i++){var cap=ts[i][0],w=ts[i][1];if(v<=p)break;o+=(Math.min(v,cap)-p)*w;p=cap;}if(v>p)o+=(v-p)*ts[ts.length-1][1];return o;}
  function pscore(b){var s=0;for(var k in b){var x=b[k];if(!x)continue;
    if(k==='訓練效果')s+=tier(x,[[10,1.4],[15,1.2],[999,1.0]]);
    else if(k==='友情')s+=tier(x,[[25,0.35],[35,0.22],[999,0.15]]);
    else if(k==='幹勁')s+=tier(x,[[20,0.22],[30,0.14],[999,0.08]]);
    else if(k==='擅長率')s+=tier(x,[[40,0.08],[60,0.05],[999,0.03]]);
    else if(k==='靈感Lv')s+=x*0.6;
    else if(k==='靈感')s+=tier(x,[[30,0.10],[45,0.06],[999,0.04]]);
    else if(k==='初期情誼')s+=tier(x,[[20,0.10],[30,0.06],[999,0.04]]);
    else if(k==='競賽')s+=x*0.06;
    else if(k==='粉絲')s+=tier(x,[[10,0.05],[20,0.03],[999,0.015]]);
    else if(k==='技能Pt')s+=x*0.4;
    else if(k==='初期技能Pt')s+=x*0.06;
    else if(k==='初期屬性')s+=x*0.03;
    else if(k==='支援協力')s+=x*0.15;
    else if(k==='屬性加成')s+=x*0.4;
  }
  return s;}
  function bonusAt(sl){var c=sl.c;
    var bxt=c.bx||(CLD().bx||{})[c.id];
    if(bxt){
      var cx=c.srcOwn?(c.cx||0):(sl.cx||0);
      /* Q163：自有卡效果按稀有度＋凸數對應等級（R 20起、SR 25起、SSR 30起，每凸 +5） */
      var lv=c.srcOwn?capLv(c.r,cx,c.mx):capLv(c.r,4,c.mx);
      var tab=bxt[String(cx)]||{},best=null;
      for(var kb in tab){var nb=parseInt(kb,10);if(nb<=lv&&(best===null||nb>best))best=nb;}
      if(best!==null)return tab[best];
    }
    if(c.srcOwn)return c.b||{};
    var o={},i=sl.cx||0;for(var k in (c.bl||{})){var a=c.bl[k];if(a[i])o[k]=a[i];}
    return o;}
  /* 技能是否適用當前場景：腳質／距離／場地／名次區間任一條件不合就不算可觸發 */
  function skFit(s,sc){
    var st=s[3]||'',dt=s[4]||'',gd=s[5]||'';
    if(st&&st.split(',').indexOf(String(sc.sid))<0)return false;
    if(dt&&dt.split(',').indexOf(String(sc.did))<0)return false;
    if(gd&&sc.gid&&gd.split(',').indexOf(String(sc.gid))<0)return false;
    var bd=sc.band;
    if(bd){
      var lo=parseFloat(s[6]||0),hi=(s[7]==null?100:parseFloat(s[7]));
      if(lo>bd[1]||hi<bd[0])return false;
    }
    return true;
  }
  function cardSkills(c,sc,ownset){
    var res=[];
    /* 靈感技能按凸數解放：0凸只給第 1 條，每多一凸多 1 條；總庫／借卡恆為滿破 */
    var hs=(c.sk||[]);
    if(c.srcOwn)hs=hs.slice(0,1+Math.min(4,c.cx||0));
    hs.forEach(function(s){
      if(!skFit(s,sc))return;
      var v=s[2]?2.5:0.9,cat=s[1];
      if(cat===1)v+=(sc.did===4?2.5:1.0);
      else if(cat===2||cat===5)v*=0.5;
      else if(cat===4)v*=0.75;
      else if(cat===3)v+=0.3;
      if(ownset&&ownset[s[0]])v*=0.25;
      if(sc.sand&&(s[0].indexOf('沙地')>=0||s[0].indexOf('砂')>=0))v*=1.25;
      res.push([s[0],s[1],s[2],v,s[5]||'']);
    });
    res.sort(function(a,b){return b[3]-a[3];});
    for(var i=0;i<res.length;i++)res[i][3]*=Math.pow(0.95,i);
    return res;
  }
  /* ===== 技能優先學習排行（動態，跟模擬場景與馬娘傾向一起變） ===== */
  var STN={1:'領頭',2:'前列',3:'居中',4:'後追'};
  var DTN={1:'短距離',2:'一哩',3:'中距離',4:'長距離'};
  var SKCAT_ORDER=[0,3,1,4,2,5];       /* 速度→加速→回復→條件→妨害→視野 */
  function nmList(s,map){
    if(!s)return '';
    return s.split(',').map(function(x){return map[parseInt(x,10)]||x;}).join('／');
  }
  function bandTxt(lo,hi){
    if(hi<=40)return '前'+hi+'%內';
    if(lo>=50)return '後'+lo+'%外';
    return lo+'–'+hi+'%';
  }
  function sPow(nm,cat){
    var t=(CLD().skp||{})[nm];
    if(t)return t;
    return [({0:46,1:34,2:20,3:46,4:26,5:14,6:56})[cat]||30,0];
  }
  function catMod(cat,dm){
    if(cat===3)return ({1:1.18,2:1.15,3:1.00,4:0.88})[dm]||1;   /* 加速：短距最值錢 */
    if(cat===1)return ({1:0.92,2:0.96,3:1.05,4:1.20})[dm]||1;   /* 回復：長距最值錢 */
    if(cat===2)return 0.72;                                     /* 妨害：實戰價值打折 */
    if(cat===5)return 0.60;                                     /* 視野 */
    return 1;
  }
  var GRB={'S+':1.0,'S':0.6,'A':0.3,'B':0.1};
  /* 六卡綜合分：與下方六卡版塊同一套加權（面板×成長率＋評級加成，技能去重後按訓練門檻折算） */
  function evalDeck(slots,sc,ownset){
    var pnl=0,tr=0,sk=0,seen={},grow=sc.grow||{};
    slots.forEach(function(sl,i){
      if(!sl)return;
      var b=bonusAt(sl);
      var p=pscore(b)+(GRB[sl.c.gr]||0);
      /* 面板只按成長率加權；距離／跑法標籤只影響靈感技能，不對整張面板打折（技能已逐條篩適性） */
      var gv=parseFloat(grow[sl.c.g]||0)||0;
      p*=1+Math.max(-0.25,Math.min(0.25,(gv-10)/100*2));
      pnl+=p;
      tr+=b['訓練效果']||0;
      cardSkills(sl.c,sc,ownset).forEach(function(x){ if(x[3]>(seen[x[0]]||-1))seen[x[0]]=x[3]; });
    });
    for(var _k in seen)sk+=seen[_k];
    var need=NEED[sc.did]||40,k=Math.min(1,tr/need),f=0.5+0.5*k;
    /* 覺醒技／固有技皆為該馬娘的常量，不計入六卡分（空卡即 0 分） */
    var ownV=0;
    return {pnl:pnl,sk:sk*f,tr:tr,need:need,own:ownV,total:pnl+sk*f};
  }
  /* ===== 預估達成度（Q51 第二指標，與 _achieve.py 同一套公式）=====
     caps＝無人島軟上限；可練總量＝Σcaps×base，按距離權重 w 分到五維；
     卡組倍率 M_i＝1＋訓練效果/友情/幹勁（同型卡）＋友人卡通用加成＋成長率；
     預計_i＝初始五維＋總量×w_i×M_i（夾在 caps 內）；達成度＝Σmin(預計,caps)/Σcaps，
     再乘距離適性係數（G 級打 4 折：練得到也跑不動）。 */
  var ACH={caps:{'速度':1850,'持久力':1700,'力量':1700,'意志力':1600,'智力':1300},
    w:{'短距離':[1.0,0.5,0.9,0.4,0.5],'一哩':[1.0,0.6,0.8,0.4,0.5],
       '中距離':[0.9,0.8,0.7,0.4,0.5],'長距離':[0.9,1.0,0.6,0.4,0.5]},
    base:0.60,eff:0.010,fr:0.008,dr:0.005,fc:0.35,gr:0.006,
    apt:{'S':1.0,'A':1.0,'B':0.96,'C':0.90,'D':0.80,'E':0.70,'F':0.55,'G':0.40}};
  var ADIM=['速度','持久力','力量','意志力','智力'];
  var ADN={'短距':'短距離','一哩':'一哩','中距':'中距離','長距':'長距離'};
  function achieve(slots,sc){
    var dist=ADN[(sc||{}).dshort]||'中距離',W=ACH.w[dist]||ACH.w['中距離'];
    var sw=0,i;for(i=0;i<W.length;i++)sw+=W[i];
    var sumCap=0;ADIM.forEach(function(k){sumCap+=ACH.caps[k];});
    var total=sumCap*ACH.base,m={};ADIM.forEach(function(k){m[k]=1;});
    /* 加成鍵是短名（友情／幹勁／訓練效果），與卡片資料、pscore 同一套；
       原本這裡寫成「友情加成／幹勁效果」，兩個 key 永遠命中不了 0，等於所有卡組都少算這兩項 */
    (slots||[]).forEach(function(sl){ if(!sl)return; var t=sl.c.g,b=bonusAt(sl)||{};
      if(ADIM.indexOf(t)>=0){
        m[t]+=ACH.eff*(b['訓練效果']||0)+ACH.fr*(b['友情']||0)+ACH.dr*(b['幹勁']||0);
      }else{
        var tot=(b['友情']||0)+(b['幹勁']||0)+(b['訓練效果']||0); if(!tot)tot=20;
        ADIM.forEach(function(k){m[k]+=ACH.fc*tot/100;});
      }});
    var cur=(sc||{}).cur||{},grow=(sc||{}).grow||{},pred={},share={},num=0,den=0,gsum=0,gbsum=0;
    var bm=window.ACHBEST||null;
    ADIM.forEach(function(k,i0){
      var g=parseFloat(grow[k]||0)||0;
      var mv=Math.min(2.5,m[k]+ACH.gr*g);
      var x=(parseFloat(cur[k]||0)||0)+total*(W[i0]/sw)*mv;   /* 未夾上限的練出量 */
      pred[k]=Math.round(Math.min(ACH.caps[k],x));
      var tgt=Math.min(ACH.caps[k],sumCap*(W[i0]/sw))||1;
      share[k]=pred[k]/tgt;
      num+=x;
      /* 分母＝當前版本最優六卡；卡池更新後它自己長高，舊的 100% 就會掉 */
      var bv=bm?Math.min(2.5,(bm[k]||1)+ACH.gr*g):1;
      den+=(parseFloat(cur[k]||0)||0)+total*(W[i0]/sw)*bv;
      /* 卡組效率：比「相對增益」(倍率−1)，不含共同基線 1，
         否則 1.59 對 1.77 只顯示差 10%，卡組強弱差距會被壓平 */
      gsum+=(W[i0]/sw)*(mv-1);
      gbsum+=(W[i0]/sw)*(bv-1);
    });
    /* 達成度＝卡組效率達成 × 距離適性係數。最優六卡＝100%，短板弱的卡組直接掉到 70–85% */
    var eff=gbsum>0?gsum/gbsum:0;
    var apf=ACH.apt[((sc||{}).dapt||{})[dist]]||0.85;
    var raw=Math.min(1,Math.max(0,eff))*apf;
    var apt=((sc||{}).dapt||{})[dist]||'?';
    /* 短板只從「還沒頂到上限」的維裡挑；全頂了就是沒有短板，不能指著滿值的速度說它弱 */
    var weak=ADIM.filter(function(k){return pred[k]<ACH.caps[k]-0.5;})
                 .sort(function(a,b){return share[a]-share[b];});
    return {pct:Math.round(raw*1000)/10,raw:Math.round(raw*1000)/10,
            eff:Math.round(eff*1000)/10,
            apt:apt,dist:dist,pred:pred,weak:weak.slice(0,2),
            num:Math.round(num),den:Math.round(den)};
  }
  /* 單卡面板貢獻（與 evalDeck 內同一套加權，供借卡初篩） */
  function slotPanel(sl,sc){
    var b=bonusAt(sl);
    var p=pscore(b)+(GRB[sl.c.gr]||0);
    var gv=parseFloat((sc.grow||{})[sl.c.g]||0)||0;
    p*=1+Math.max(-0.25,Math.min(0.25,(gv-10)/100*2));
    return p;
  }
  function bonusText(b){
    var out=[];
    AGLB.forEach(function(p){var k=p[0],v=b[k]||0;if(!v)return;
      if(AGPCT[k])out.push(p[1]+' '+fmt(v)+'%');
      else if(k==='靈感Lv')out.push(p[1]+' Lv'+fmt(v));
      else out.push(p[1]+' '+fmt(v));});
    return out.join('　')||'—';
  }
  function fmt(v){return (Math.round(v*10)/10).toString();}
  /* 排行條形圖統一尺度：不按「本榜最大／最小」拉伸（那會把 4 分差畫成一整截），
     改用固定視窗——視窗寬度取最大值的 12%（至少 12 分），條長＝6%＋94%×(落在視窗內的比例)。
     所以差 4 分大約只差 13% 長度，差 15 分才差到一半；超出視窗的直接壓成短樁。 */
  function rankW(v,mx){
    var win=Math.max(12,mx*0.12),t=(v-(mx-win))/win;
    t=Math.max(0,Math.min(1,t));
    return (6+94*t).toFixed(1);
  }
  /* 類型 → 配色 class（與支援卡庫總覽的 typetag 同一套六色） */
  function tpCls(g){
    return {'速度':'tp-speed','持久力':'tp-stamina','力量':'tp-power',
            '意志力':'tp-guts','智力':'tp-wit','友人團體':'tp-friend'}[g]||'';
  }
  function chipsHTML(c,sc){
    var arr=cardSkills(c,{did:sc.did,sid:sc.sid,style:sc.style,gid:0},null).slice(0,4);
    return arr.map(function(s){
      var gd=s[4]||'', ng=!!(gd&&sc.gid&&gd.split(',').indexOf(String(sc.gid))<0);
      var gn=(gd.indexOf('1')>=0?'草地':'沙地');
      return '<span class="skl '+CATC[s[1]]+(s[2]?' gold':'')+(ng?' ng':'')+'"'+icAttr(s[0])+
        ' data-sk="'+esc(s[0])+'" data-cat="'+s[1]+'" data-t="'+(CATN[s[1]]||'')+'"'+
        ' data-desc="'+esc((ng?(gn+'限定，本場景無法觸發。'):'')+(skd()[s[0]]||''))+'">'+esc(s[0])+'</span>';
    }).join('');
  }
  function cxOpts(cx,kc,r,mx){var o='';for(var i=0;i<5;i++)o+='<option value="'+i+'"'+(i===cx?' selected':'')+'>'+i+' 凸 (Lv'+capLv(r,i,mx)+')'+(i===kc?'　★ 關鍵凸':'')+'</option>';return o;}
  /* 卡庫反查：只有 id 失效（舊存檔／改名）時才進來，用「卡名＋馬娘名」找回正確 id */
  function idByName(n,t){
    var pools=[],i,a,p;
    try{ if(CLD&&CLD().all&&CLD().all.length)pools.push(CLD().all); }catch(e){}
    if(D&&D.own&&D.own.length)pools.push(D.own);
    for(p=0;p<pools.length;p++){
      a=pools[p];
      if(t){ for(i=0;i<a.length;i++){ if(a[i].n===n&&a[i].t===t&&a[i].id!=null)return String(a[i].id); } }
      for(i=0;i<a.length;i++){ if(a[i].n===n&&a[i].id!=null)return String(a[i].id); }
    }
    return '';
  }
  /* 卡面載入失敗自癒：PNG ↔ 縮圖 webp 互為退路，再按名稱反查 id 重試一次，全失敗才顯示「無圖」 */
  window.__simImgErr=function(im){
    var d=im.dataset||{},cand=[d.f,d.p],i,u;
    for(i=0;i<cand.length;i++){
      u=cand[i];
      if(!u||d['try'+i]==='1')continue;
      if(im.src.indexOf(u)>=0){ d['try'+i]='1'; continue; }
      d['try'+i]='1'; im.src=u; return;
    }
    if(d.look!=='1'){
      d.look='1';
      var id=idByName(d.nm||'',d.ti||'');
      if(id&&id!==(d.iid||'')){
        d.iid=id;
        d.f='uma_assets/supports/'+id+'.png';
        d.p='uma_assets/supports_t/'+id+'.webp';
        d.try0='';d.try1='';
        im.src=(im.className.indexOf('sm')>=0?d.p:d.f);
        return;
      }
    }
    im.style.visibility='hidden';
    if(im.parentNode)im.parentNode.classList.add('noimg');
  };
  function coverHTML(c,sz){
    var r=(c.r||'SSR').toUpperCase();
    var f=(r==='SSR')?'ssr':((r==='SR')?'sr':'r');
    var s=(sz==='sm')?' sm':'';
    /* 小卡槽走 webp 縮圖（160 寬，2x 於 56×72），大圖仍用原 PNG；兩者互為退路 */
    var id=(c.id!=null&&c.id!=='')?String(c.id):'';
    if(!id&&c.n){ id=idByName(c.n,c.t)||''; if(id)c.id=id; }
    var full=(id?('uma_assets/supports/'+id+'.png'):'');
    var thumb=(id?('uma_assets/supports_t/'+id+'.webp'):'');
    var src=(sz==='sm'?thumb:full);
    var err=' onerror="window.__simImgErr&&window.__simImgErr(this)"';
    return '<span class="cov '+f+s+'"><img class="cover'+s+'" alt="" loading="lazy"'+
      (src?(' src="'+src+'" data-f="'+full+'" data-p="'+thumb+'" data-iid="'+id+'"'+
        ' data-nm="'+esc(c.n||'')+'" data-ti="'+esc(c.t||'')+'"'+err):err)+
      '></span>';
  }
  var GTH=[44.3,37.2,31.2,25.7,20.9];
  function gradeOf(p){
    if(p>=GTH[0])return 'S+';
    if(p>=GTH[1])return 'S';
    if(p>=GTH[2])return 'A';
    if(p>=GTH[3])return 'B+';
    if(p>=GTH[4])return 'B';
    return 'C';
  }
  function gradeTag(p,gr){
    var g=gr||gradeOf(p);
    if(!g)return '';
    var cls='g'+g.replace('+','p');
    var tip=gr?'六卡版塊同源評級':'面板評級：按台服已實裝卡的面板分分位（S+ 前10%／S 前25%／A 前45%／B+ 前65%／B 前85%）';
    return '<span class="grade '+cls+'" title="'+tip+'">'+g+'</span>';
  }
  /* 劇本評級（只影響顯示徽章，不動算分）：有 sg 的卡按當前副本取名凸檔，
     副本不在表內→「其他」；「全部劇本」／沒選副本→用通用 c.gr */
  function scenGradeOf(c,scen){
    if(!c)return '';
    var sg=c.sg;
    if(!sg||!scen||scen.indexOf('全部')>=0)return c.gr||'';
    if(sg[scen])return sg[scen];
    if(sg['其他'])return sg['其他'];
    return c.gr||'';
  }
  function slotHTML(i,sl,TMPL,sc,prev){
    var pos=(sl&&sl.c&&sl.c.g)?sl.c.g:'';
    var h='<div class="simslot'+(sl?' has':'')+'" data-i="'+i+'">'+
      '<div class="sshd">'+(pos?('<span class="pico p-'+pos+'"></span><b>'+pos+'</b>'):'')+
      (prev?'<button class="ssu" title="回退上一張選卡">↺</button>':'')+
      '<span class="ssidx">'+(i+1)+'</span></div>';
    if(!sl){ return h+'<div class="ssempty">點此選卡</div></div>'; }
    var c=sl.c,b=bonusAt(sl);
    var lvtxt, keycx=false, dimcx=false, kctip='';
    if(c.srcOwn){
      var kc=(c.kc==null?-1:c.kc);
      keycx=(kc>=0&&(c.cx||0)>=kc);
      dimcx=(kc>=0&&!keycx);
      lvtxt='凸'+c.cx+'·Lv'+effLv(c)+(keycx?' <i class="kcstar">★</i>':'');
      if(kc>=0)kctip=' ｜ 關鍵凸 '+kc+(keycx?'（已達）':'（未達，差 '+(kc-(c.cx||0))+' 凸）');
    }
    else{
      var cxn=(sl.cx||0); keycx=(c.kc===cxn);
      lvtxt='凸'+cxn+'·Lv'+capLv(c.r,cxn,c.mx)+(keycx?' <i class="kcstar">★</i>':'');
      kctip=' ｜ 關鍵凸 '+c.kc+'（此凸增幅最大）';
    }
    h+='<div class="ssmain">'+coverHTML(c)+       '<div class="ssinfo"><div class="ssname">'+esc(c.t||'')+'</div>'+
       '<div class="ssuma">'+esc(c.n)+'<em>'+esc(c.r||'')+'</em></div>'+
       ((c.u&&c.u.charAt(0)!=='{')?('<div class="ssuniq" title="'+esc(c.u)+'">固有：'+esc(c.u)+'</div>'):'')+
       '</div></div>'+
       '<div class="ssmeta"><span class="tag full'+(keycx?' key':(dimcx?' dim':''))+'" title="'+esc(kctip)+'">'+
       (keycx?('<i class="kcgrad">'+lvtxt+'</i>'):lvtxt)+'</span>'+
       '<span class="tag">'+esc(c.tgd||c.tg0||'通用')+'·'+esc((c.tg||[])[1]||'通用')+'</span>'+
       ((b['靈感Lv']||0)>0?('<span class="tag">靈感Lv'+fmt(b['靈感Lv'])+'</span>'):'')+'</div>'+
       '<div class="ssbonus">'+esc(bonusText(b))+'</div>'+
       '<div class="sskill">'+chipsHTML(c,sc)+'</div>';
    if(!c.srcOwn)h+='<div class="sscx">凸數<select class="cxsel">'+cxOpts(sl.cx||0,c.kc,c.r,c.mx)+'</select></div>';
    var eff=slotPanel(sl,sc),raw=pscore(b);
    h+='<div class="ssfoot'+(c.srcOwn?'':' bw')+'"><span>實效 <b>'+fmt(eff)+'</b>'+
       '<i class="sspn" title="面板分（未計距離／腳質適配與成長率）">面板 '+fmt(raw)+'</i> '+gradeTag(raw,scenGradeOf(c,sc&&sc.copy))+'</span>'+
       '<span class="sskind'+(c.srcOwn?'':' b')+'">'+(c.srcOwn?'自有':'借卡')+'</span>'+
       '<button class="ssx" title="移除">✕</button></div></div>';
    return h;
  }
  /* ── 配卡結構規則：唯一真源＝配卡結構規則.json，建置時整份注入（勿在此另寫常數） ── */
  var RULE=__DECK_RULE__;
  var SCNF=__DECK_SCNF__;
  var SIXT=RULE.six_types, PROT=RULE.protect_types;
  function isProt(t){ return PROT.indexOf(t)>=0; }
  /* 保護格（智力、劇本友人）＝永不參與頂替 */
  function protSlots(tmpl){ var a=[];for(var i=0;i<tmpl.length;i++){ if(isProt(tmpl[i]))a.push(i); } return a; }
  /* 該（副本, 距離）是否允許雙速：距離用中文全稱比對（sc.did 是 1–4 的編號） */
  function canDouble(sc){
    var d=RULE.double_speed||{};
    if((d.forbidden_scenarios||[]).indexOf(sc.copy)>=0)return false;
    return (d.allowed_dist||[]).indexOf(DSH[sc.did])>=0;
  }
  /* 可被速度頂掉的格：意志力／力量 */
  function donorSlots(tmpl){
    var a=[],dt=(RULE.double_speed||{}).donor_types||[];
    for(var i=0;i<tmpl.length;i++){ if(dt.indexOf(tmpl[i])>=0)a.push(i); }
    return a;
  }
  /* 換格門檻：淨增益要同時滿足絕對分與比例（第二次換格門檻另計） */
  function swapPass(gain,base,nth){
    if(!(base>0))return false;
    var t=RULE.swap_threshold||{},m=(nth>1)?(t.second_gain_mult||2):1;
    var minGain=(t.min_gain||0)*m;
    var minRatio=(nth>1)?(t.second_swap_ratio||0.06):(t.min_ratio||0.03);
    return gain>=Math.max(minGain,base*minRatio);
  }
  /* 該型卡能不能被另一型頂掉：同型可以；跨型只允許「速度頂意志／力量」且該距離允許雙速、增益過門檻 */
  function lockSlots(tmpl,g){
    var a=[],i;
    for(i=0;i<tmpl.length;i++){ if(tmpl[i]===g)a.push(i); }
    if(a.length)return a;
    for(i=0;i<tmpl.length;i++){ if(!isProt(tmpl[i]))a.push(i); }
    return a;
  }
  function typeSwapOK(fromT,toT,sc,gain,base,nth){
    if(!fromT||fromT===toT)return true;
    var dt=(RULE.double_speed||{}).donor_types||[];
    return toT==='速度'&&dt.indexOf(fromT)>=0&&canDouble(sc)&&swapPass(gain,base,nth);
  }
  function tipsHTML(slots,sc,ownset,copy){
    if(!slots.some(function(x){return !!x;}))return '';
    var li=[];
    var _nf=slots.filter(function(x){return !!x;}).length,_nb=0,_b0=-1;
    slots.forEach(function(sl,i){ if(sl&&sl.c&&!sl.c.srcOwn){_nb++;if(_b0<0)_b0=i;} });
    if(_nf===6&&_nb===0) li.push(['warn','六格都是自有卡，還沒編借卡：留一格借滿破卡通常能補面板或關鍵技能（點該格選「總庫全部」，位置隨意）']);
    if(_nb>1) li.push(['bad','目前有 '+_nb+' 張借卡：一場只能借一張，請只留一格']);
    slots.forEach(function(sl){ if(!sl)return; var c=sl.c;
      var cx=c.cx||0, kc=(c.kc==null?-1:c.kc);
      if(!c.srcOwn){
        if(c.kc>=0&&(sl.cx||0)<c.kc)
          li.push(['warn',c.t+' 借卡凸 '+(sl.cx||0)+' 未達關鍵凸 '+c.kc+'：調到 '+c.kc+' 凸性價比最高']);
        return;
      }
      /* Q128：等級自動跟隨凸數，不再提示手動補等級；只保留凸數／關鍵凸建議 */
      if(cx===0&&kc>=2) li.push(['bad',c.t+' 0 凸（關鍵凸 '+kc+'）：0 凸幾乎沒有效果，建議補到 '+kc+' 凸或直接換卡']);
      else if(kc>=0&&cx<kc) li.push(['warn',c.t+' '+cx+' 凸（關鍵凸 '+kc+'）：差 '+(kc-cx)+' 凸，補到 '+kc+' 凸才有質變']);
    });
    if(sc.gid){
      var gl=[];
      slots.forEach(function(sl){ if(!sl)return; (sl.c.sk||[]).forEach(function(s){
        var gd=s[5]||''; if(gd&&gd.split(',').indexOf(String(sc.gid))<0)gl.push(s[0]);});});
      if(gl.length) li.push(['warn','有 '+gl.length+' 條技能為'+(sc.gid===2?'草地':'沙地')+
        '限定（'+gl.slice(0,3).join('、')+(gl.length>3?' 等':'')+'），本場景（'+(GRD[sc.gid]||'')+'）無法觸發；改挑對應場地系的卡或換場地']);
      var ap=(sc.gapt||{})[GRD[sc.gid]]||'';
      if(ap&&'CDEFG'.indexOf(ap)>=0)
        li.push(['bad','本馬 '+(GRD[sc.gid]||'')+'適性 '+ap+'：跑這個場地會持續掉速，這份配置只適合當技能取向參考']);
    }
    var tot={};
    slots.forEach(function(sl){ if(!sl)return; var b=bonusAt(sl);
      for(var k in b){ if(!b[k])continue; var kk=(k==='初期技能Pt'?'技能Pt':(k==='支援協力'?'屬性加成':k)); if(!(kk in AGTH))continue;
        tot[kk]=(tot[kk]||0)+b[k]; } });
    var lacks=[];
    AGLB.forEach(function(p){var k=p[0],v=tot[k]||0,th=AGTH[k];if(!th||!v)return;
      if(v<th[0])lacks.push([p[1],v,th[0]]);});
    if(lacks.length){
      var t2=lacks.slice(0,3).map(function(x){return x[0]+' '+fmt(x[1])+'（及格 '+x[2]+'）';}).join('、');
      li.push(['tip','支援效果不足：'+t2+(lacks.length>3?(' 等 '+lacks.length+' 項'):'')+'，可換同位置更強的卡或補凸']);
    }
    if(!li.length) li.push(['ok','目前六卡沒有明顯短板；等級、凸數、支援效果都在合格線以上。']);
    var cls={bad:'o-bad',warn:'o-warn',ok:'o-ok',tip:'o-tip'};
    return '<div class="opt"><span class="sclb">優化空間</span><ul>'+
      li.map(function(x){return '<li class="'+cls[x[0]]+'">'+esc(x[1])+'</li>';}).join('')+'</ul></div>';
  }
  function sceneHTML(slots,sc,copy){
    var n=0,dHit=0,sHit=0,dGen=0,sGen=0,allSk=0,liveSk=0,gLost=0;
    slots.forEach(function(sl){ if(!sl)return; n++;
      var tg=sl.c.tg||['通用','通用'];
      if(tg[0]==='通用')dGen++; else if(tg[0]===DTG[sc.did])dHit++;
      if(tg[1]==='通用')sGen++; else if(tg[1]===sc.style)sHit++;
      allSk+=(sl.c.sk||[]).length;
      liveSk+=cardSkills(sl.c,sc,null).length;
      if(sc.gid)(sl.c.sk||[]).forEach(function(s){var gd=s[5]||'';if(gd&&gd.split(',').indexOf(String(sc.gid))<0)gLost++;});
    });
    if(!n)return '';
    return '<div class="scene"><span class="sclb">適用場景</span>'+
      '<span class="sc">距離 <b>'+esc(sc.dshort)+'</b></span>'+
      '<span class="sc">腳質 <b>'+esc(sc.style)+'</b></span>'+
      '<span class="sc">場地 <b>'+esc(sc.gid?(GRD[sc.gid]||'全部'):'全部')+'</b></span>'+
      '<span class="sc">副本 <b>'+esc(copy||'—')+'</b></span>'+
      '<span class="sc'+(dHit?' hot':'')+'">距離適配 <b>專屬 '+dHit+'</b>＋通用 '+dGen+(n-dHit-dGen>0?('／不符 '+(n-dHit-dGen)):'')+'</span>'+
      '<span class="sc'+(sHit?' hot':'')+'">腳質適配 <b>專屬 '+sHit+'</b>＋通用 '+sGen+(n-sHit-sGen>0?('／不符 '+(n-sHit-sGen)):'')+'</span>'+
      '<span class="sc">技能 <b>'+allSk+'</b> 個｜本場景可觸發 <b>'+liveSk+'</b>'+(gLost?'（場地不符 '+gLost+' 條）':'')+'</span></div>';
  }
  // 六卡綜合分分檔：依距離分開校準（長距離訓練門檻高、分數天然偏高，不能共用一套）
  // 每組門檻取自該距離自有卡庫全方案的分位（S+≈前10%、S≈前25%、A≈中位、B+≈後25%）
  // 已隨「不計覺醒地板分」同步下修 6 分，維持原本分檔口徑
  var AGT={
    short:[[231.5,'S+',5],[226,'S',4],[219,'A',3],[206,'B+',2],[-1e9,'B',1]],
    mile: [[230.5,'S+',5],[228,'S',4],[223,'A',3],[212,'B+',2],[-1e9,'B',1]],
    mid:  [[231.5,'S+',5],[226,'S',4],[220,'A',3],[210,'B+',2],[-1e9,'B',1]],
    long: [[248,'S+',5],[240,'S',4],[237,'A',3],[229,'B+',2],[-1e9,'B',1]]
  };
  var AGTNM={short:'短距離',mile:'一哩',mid:'中距離',long:'長距離'};
  // 相容舊呼叫：不帶距離時用中距離
  var AGTIER=AGT.mid;
  function agTier(v,k){
    var tb=AGT[k]||AGT.mid;
    for(var i=0;i<tb.length;i++){ if(v>=tb[i][0]) return tb[i]; }
    return tb[tb.length-1];
  }
  function agTierTip(t,k){
    var tb=AGT[k]||AGT.mid, nm=AGTNM[k]||AGTNM.mid, i, j;
    for(i=0;i<tb.length;i++){ if(t===tb[i]) break; }
    if(i>=tb.length) return nm+'　'+t[1];
    if(i===0) return nm+'　'+t[1]+'　≥ '+fmt(t[0]);
    if(i===tb.length-1) return nm+'　'+t[1]+'　＜ '+fmt(tb[i-1][0]);
    return nm+'　'+t[1]+'　'+fmt(t[0])+' – '+fmt(tb[i-1][0]);
  }
  function scoreHTML(r,delta,dk,ach){
    var d='';
    if(delta!=null&&Math.abs(delta)>=0.05){
      d='<span class="dl '+(delta>0?'up':'down')+'" title="與上一版配卡組相比">'+
        (delta>0?'▲ +':'▼ ')+fmt(delta)+'</span>';
    }
    var has=r.total>0;
    var t = has ? agTier(r.total,dk) : null;
    var tb = t ? '<i class="tier t'+t[2]+'" title="'+agTierTip(t,dk)+'">'+t[1]+'</i>' : '';
    /* 達成度緊接在總分下面：與「當前版本最優六卡」比，不是滿點、也不是分數 */
    var ac='';
    if(ach){
      /* 100%＝六格正好是當前版本最強那六張（含劇本鎖定友人）；95% 以上算咬住版本 */
      var top=ach.pct>=99.95, near=!top&&ach.pct>=95;
      var tag=top?'<em title="六格＝當前台服最強六張，達成度封頂">版本最優</em>'
             :(near?'<em title="離當前版本最優還差不到 5%">接近版本最優</em>':'');
      ac='<div class="agach'+(top?' top':(near?' near':''))+'" title="'+esc(ach.dist+'・適性 '+ach.apt+
        '｜這套卡預計練出 '+ach.num+' 點，當前台服最優六卡 '+ach.den+' 點'+
        '｜預計五維 '+ADIM.map(function(k){return k+' '+ach.pred[k];}).join('／')+
        '｜短板 '+ach.weak.join('、')+'｜適性不計入達成度')+'">'+
        '<span>預估達成度</span><b>'+ach.pct+'%</b>'+tag+
        '<i>適性'+ach.apt+(ach.weak.length?'・短板'+ach.weak.join('、'):'・全項達標')+'</i></div>';
    }
    return '<div class="agsum"><div class="agbig">'+
      '<b class="'+(t?'t'+t[2]:'t0')+'">'+(has?fmt(r.total):'—')+'</b>'+tb+d+'</div>'+ac+'</div>';
  }
  function aggHTML(slots,sc,ownset,copy){
    var tot={};
    slots.forEach(function(sl){ if(!sl)return; var b=bonusAt(sl);
      for(var k in b){ if(!b[k])continue; var kk=(k==='初期技能Pt'?'技能Pt':(k==='支援協力'?'屬性加成':k));
        if(!(kk in AGTH))continue; tot[kk]=(tot[kk]||0)+b[k]; } });
    var cells='';
    var ai=null;
    if(slots.some(function(x){return !!x;}))ai=achieve(slots,sc);
    AGLB.forEach(function(p){ var k=p[0],v=tot[k]||0; if(!v)return;
      var th=AGTH[k]||[0,1e9,1e9],cls=v>=th[2]?'ag-hi':(v>=th[1]?'ag-gold':(v>=th[0]?'ag-ok':'ag-lo'));
      var tx=AGPCT[k]?('+'+fmt(v)+'%'):(k==='靈感Lv'?fmt(v):('+'+fmt(v)));
      cells+='<div class="'+cls+'" title="'+p[1]+'：及格 '+th[0]+'｜強 '+th[1]+'｜破格 '+th[2]+'"><span>'+p[1]+'</span><b>'+tx+'</b></div>';});
    return '<div class="aggr">'+(cells||'<div class="ag-lo"><span>尚未選卡</span><b>—</b></div>')+'</div>'+
      '<div class="simnote">綜合評分＝與下方借卡建議同一套加權：支援效果先乘距離／腳質適性（1.25／1.15／0.55／0.72）'+
      '與該馬成長率，再加評級加成；技能同名去重後按訓練門檻折算。自有卡按實際凸數等級，借卡按所選凸數上限。</div>'+
      sceneHTML(slots,sc,copy)+tipsHTML(slots,sc,ownset,copy);
  }

  /* 借卡位最優替換：自動配卡與下方建議共用這一份，避免兩邊結論不一致
     候選＝總庫滿破卡（鎖類型時只取該類型；副本必帶友人時只取該友人卡）；
     格位＝當前借卡位，六卡全自有時逐格試（副本友人位不動） */
  Sim.prototype.bestSwap=function(){
    var sc=this.scene(),n=this.slots.length,self=this;
    if(!this.slots.some(function(x){return !!x;}))return null;
    var base=evalDeck(this.slots,sc,this.ownset).total;
    var used={},bslot=-1;
    for(var i=0;i<n;i++){
      if(this.slots[i]){ used[this.slots[i].c.n]=1; if(!this.slots[i].c.srcOwn&&bslot<0)bslot=i; }
    }
    var pref=SCNF[sc.copy]||[],fi=-1;
    for(i=0;i<n;i++){ if(this.TMPL[i]==='友人團體'){fi=i;break;} }
    /* 全自有：不談借卡，沒有替換建議 */
    if(this.borLock==='全自有')return null;
    /* 鎖六色：借卡只能頂替同類型那一格，候選＝所有類型混在一起比 */
    if(this.borLock==='六色'){
      /* 六色：整組只能有一個借卡位，候選一律以六色自有卡組為底；
         增益＝與「目前這組」比，不是與全自有組比 */
      var d60=sixOwn(this,sc);
      var base0=evalDeck(this.slots.length?this.slots:d60,sc,this.ownset).total;
      var r60=sixCand(this,sc,d60).map(function(o){
        return {s:o.s,c:o.c,cx:4,t:o.v,g:o.v-base0,deck:o.deck};
      });
      return r60.length?{res:r60.slice(0,12),bslot:r60[0].s}:null;
    }
    var self2=this;
    var prefOK=function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});};
    var ownF=(fi>=0&&this.slots[fi]&&this.slots[fi].c.srcOwn)?this.slots[fi].c:null;
    /* 副本必帶友人、自家又沒有那張 → 借卡位被友人占死，其他類型借不進來 */
    if(pref.length&&!(ownF&&prefOK(ownF))){
      if(fi<0)return null;
      /* 鎖的是其他類型時，借卡位被必帶友人占死，沒有第二個借卡位 */
      if(this.borLock&&this.borLock!=='友人團體')return null;
      var frp=(CLD().all||[]).filter(function(c){
        if(c.srcOwn||used[c.n]||(self2.uma&&c.n===self2.uma))return false;
        return c.g==='友人團體'&&prefOK(c);
      });
      var fr=[];
      frp.forEach(function(c){
        var keep=self2.slots[fi]; self2.slots[fi]={c:c,cx:4};
        var tot=evalDeck(self2.slots,sc,self2.ownset).total;
        self2.slots[fi]=keep;
        fr.push({s:fi,c:c,t:tot,g:tot-base});
      });
      fr.sort(function(a,b){return b.t-a.t;});
      return fr.length?{res:fr.slice(0,12),bslot:fi}:null;
    }
    var pool=(CLD().all||[]).filter(function(c){
      if(c.srcOwn||used[c.n]||(self.uma&&c.n===self.uma))return false;
      if(self.borLock==='友人團體')return c.g==='友人團體'&&(!pref.length||prefOK(c));
      /* 副本必帶友人、自家已有那張：借卡位只能給屬性類型，不能換成別的友人 */
      if(pref.length&&c.g==='友人團體')return false;
      if(self.borLock)return (c.g||'')===self.borLock;
      return true;
    });
    var want=[];
    var _tm2=this.TMPL;
    if(this.borLock==='友人團體'){
      want=[fi>=0?fi:Math.max(0,n-1)];
    }else if(pref.length){
      /* 必帶友人已由自有卡占位：借卡位留給鎖定的類型，友人位不動 */
      if(bslot>=0&&bslot!==fi)want=[bslot];
      else for(i=0;i<n;i++){ if(i!==fi&&!isProt(_tm2[i]))want.push(i); }
    }else if(bslot>=0){
      want=[bslot];
    }else{
      for(i=0;i<n;i++){ if(i!==fi&&!isProt(_tm2[i]))want.push(i); }
    }
    var res=[];
    want.forEach(function(s){
      var curT=(self.slots[s]&&self.slots[s].c.g)||_tm2[s];
      for(var j=0;j<pool.length;j++){
        var c=pool[j],keep=self.slots[s];
        self.slots[s]={c:c,cx:4};
        var tot=evalDeck(self.slots,sc,self.ownset).total;
        self.slots[s]=keep;
        /* 建議也守結構：跨型（改卡型）只有雙速那條路且增益過門檻才列出來 */
        if(curT===(c.g||'')||!typeSwapOK(curT,c.g,sc,tot-base,base,1))continue;
        res.push({s:s,c:c,t:tot,g:tot-base});
      }
    });
    res.sort(function(a,b){return b.t-a.t;});
    var seen={},out=[];
    for(var q=0;q<res.length&&out.length<12;q++){
      var key=res[q].c.n+'|'+res[q].c.t;
      if(seen[key])continue; seen[key]=1; out.push(res[q]);
    }
    return out.length?{res:out,bslot:bslot}:null;
  };
  /* 動態借卡建議：按當前卡型＋已選六卡即時重算（取代舊的靜態清單） */
  Sim.prototype.borrowHTML=function(){
    var sc=this.scene();
    var got=this.bestSwap();
    if(!got){
      if(!this.borLock||this.borLock==='全自有')return '';
      var pr=SCNF[sc.copy]||[],f0=-1;
      for(var q0=0;q0<this.TMPL.length;q0++){ if(this.TMPL[q0]==='友人團體'){f0=q0;break;} }
      var of0=(f0>=0)?this.slots[f0]:null;
      var ownOK=!!(of0&&of0.c.srcOwn&&pr.some(function(p){
        return p[0]===of0.c.n&&(!p[1]||p[1]===of0.c.t);
      }));
      var why=(pr.length&&!ownOK)
        ? (this.borLock==='友人團體'
            ? ('此副本必帶友人「'+(pr[0][0]||'指定卡')+'」，你沒有可用的自有卡，借卡位固定借它（沒有其他選擇）')
            : ('此副本必帶友人「'+(pr[0][0]||'指定卡')+'」，你沒有可用的自有卡，借卡位已被它佔用，無法再借「'+this.borLock+'」'))
        : (pr.length&&ownOK&&this.borLock==='友人團體'
            ? ('第'+(f0+1)+'格已是自家「'+of0.c.t+'」（'+(of0.cx||0)+'凸），借滿破同一張不會更高；本副本固定帶這張，沒有其他友人可換')
            : ('已鎖定「'+this.borLock+'」，但當前六卡沒有這類卡位；按「自動配卡」會自動補一格'));
      return '<div class="dynb"><div class="dynbhd"><b>動態借卡建議</b><span>'+esc(why)+'</span></div></div>';
    }
    var res=got.res,bslot=got.bslot,bs=res[0],cur=this.slots[bs.s];
    var head='<div class="dynbhd"><b>動態借卡建議</b>'+
      '<span>按當前卡型與已選六卡即時重算；借卡一律滿破、只佔一格</span></div>';
    var top=res.slice(0,5),shortLine;
    if(bs.g<0.05){
      var msg=bslot>=0&&cur?'借卡位 <b>'+esc(cur.c.n)+'</b>'+esc(cur.c.t):
        (cur?'短板卡 <b>'+esc(cur.c.n)+'</b>'+esc(cur.c.t):'目前六卡');
      shortLine='<div class="bshort">'+msg+
        '<span>已是本卡型最佳借卡；以下為同型其他選擇（皆低於現值，可留作備選）</span></div>';
    }else if(bslot>=0&&cur){
      shortLine='<div class="bshort">借卡位 目前 <b>'+esc(cur.c.n)+'</b>'+esc(cur.c.t)+
        '<span>加權 '+fmt(slotPanel(cur,sc))+' → 換成下方借卡 +'+fmt(bs.g)+'</span></div>';
    }else if(cur){
      shortLine='<div class="bshort">短板卡 <b>'+esc(cur.c.n)+'</b>'+esc(cur.c.t)+
        '<span>'+esc(cur.c.g||'')+'位 · 加權 '+fmt(slotPanel(cur,sc))+' → 換成下方借卡 +'+
        fmt(bs.g)+'</span></div>';
    }else{
      shortLine='<div class="bshort">空位 <b>第'+(bs.s+1)+'格</b><span>補上借卡 '+esc(bs.c.t)+' +'+
        fmt(bs.g)+'</span></div>';
    }
    var rows=top.map(function(o,idx){
      var c=o.c,sl={c:c,cx:4};
      var b=bonusAt(sl),sk=cardSkills(c,sc,null);
      var chips=sk.slice(0,6).map(function(x){
        return '<span class="skl '+CATC[x[1]]+(x[2]?' gold':'')+'"'+icAttr(x[0])+' data-sk="'+esc(x[0])+
          '" data-cat="'+x[1]+'" data-t="'+(CATN[x[1]]||'')+'" data-desc="'+esc(skd()[x[0]]||'')+'">'+esc(x[0])+'</span>';
      }).join('');
      var fitN=sk.length;
      var names=sk.slice(0,4).map(function(x){return x[0];}).join('、');
      var gr=scenGradeOf(c,sc&&sc.copy)||gradeOf(pscore(b));
      var tg=c.tg||['通用','通用'];
      return '<div class="dbc'+(idx===0?' top':'')+'" data-i="'+o.s+'" data-r="'+idx+'">'+
        '<div class="dbch"><span class="dbpos"><span class="pico p-'+esc(c.g||this.TMPL[o.s])+
        '"></span>'+esc(c.g||this.TMPL[o.s])+'</span>'+
        '<span class="dbtg">'+esc(tg[0]===tg[1]?tg[0]:tg[0]+'·'+tg[1])+'</span>'+
        '<span class="dbrk">'+(idx===0?'首選':'第'+(idx+1)+'名')+'</span>'+
        '<span class="grade g'+gr.replace('+','p')+'">'+gr+'</span>'+
        '<b class="dbnm">'+esc(c.t)+'</b><span class="dbti">'+esc(c.n)+'</span>'+
        '<span class="dblv">滿破 · Lv50</span>'+
        '<span class="dbsc"><em>新六卡總評</em><b>'+fmt(o.t)+'</b>'+
        (function(sf,v){var _t=v>0?agTier(v,sf._dk||'mid'):null;
          return _t?'<em class="btier t'+_t[2]+'" title="'+agTierTip(_t,sf._dk||'mid')+'">'+_t[1]+'</em>':'';})(this,o.t)+
        '<i class="'+(o.g>=0?'up':'down')+'">'+
        (o.g>=0?'+':'')+fmt(o.g)+'</i></span></div>'+
        '<div class="dbcb">'+coverHTML(c,'sm')+
        '<div class="dbci"><p class="ag">'+bonusText(b)+'</p>'+
        '<p class="sk">'+chips+'</p>'+
        '<p class="fit">面板 '+fmt(pscore(b))+'（本場景加權 '+fmt(slotPanel(sl,sc))+'）｜對口 '+fitN+' 條'+
        (names?('：'+esc(names)):'')+'</p></div></div></div>';
    },this).join('');
    this._bbrows=top;
    return '<div class="dynb">'+head+shortLine+'<div class="dynlist">'+rows+'</div></div>';
  };
  /* 技能優先學習排行：本次六卡（依凸數解放的靈感）＋馬娘覺醒／初期技能，
     逐條判斷腳質／距離／場地／名次區間，再按馬娘位置傾向與距離調整優先度。 */
  Sim.prototype.skillRankHTML=function(){
    var sc=this.scene(),sid=sc.sid,did=sc.did,band=sc.band||null;
    var tend=this.tend||'均衡',self=this;
    var TCLS={'偏前':'tq','偏後':'th','中段':'tm','均衡':'te'};
    var seen={};
    function add(n,cat,gold,src,k,d,st,dt,gd,lo,hi){
      if(!n)return;
      if(seen[n]){ if(src&&seen[n].src.indexOf(src)<0)seen[n].src+=' · '+src; return; }
      seen[n]={n:n,cat:parseInt(cat,10)||0,gold:gold?1:0,src:src||'',k:k||'',d:d||'',
               st:st||'',dt:dt||'',gd:gd||'',lo:(lo==null||lo===''?0:parseFloat(lo)),
               hi:(hi==null||hi===''?100:parseFloat(hi))};
    }
    (this.slots||[]).forEach(function(sl){
      if(!sl)return;
      var c=sl.c,hs=(c.sk||[]);
      if(c.srcOwn)hs=hs.slice(0,1+Math.min(4,c.cx||0));
      hs.forEach(function(s){ add(s[0],s[1],s[2],c.t,'',skd()[s[0]]||'',s[3],s[4],s[5],s[6],s[7]); });
      /* 事件技能：卡劇情觸發的金技／普通技，不吃靈感，也不受凸數限制 */
      var ev=(CLD().evk||{})[c.n+'|'+c.t]||[];
      ev.forEach(function(e){ add(e[0],e[1],e[2],c.t,'ev',e[3]||'',e[4],e[5],e[6],e[7],e[8]); });
    });
    /* 劇本專屬技能：learn＝要花 SP 學（如青春盃點火／燃燒），進排行
       連結角色組：育成該角色或牌組帶該角色支援卡，第 3 年 9 月後半可選一位拿到（一白一金） */
    var _ss=(window.SCENSK||{})[this.scene().copy]||null;
    if(_ss){
      (_ss.learn||[]).forEach(function(s){ add(s[0],s[1],s[2],'劇本','sc'); });
      var _lk=_ss.link||{}, _self=this;
      var _linkOf=function(nm){
        var arr=_lk[nm];
        if(!arr||!arr.length)return;
        arr.forEach(function(s){
          add(s[0],s[1],s[2],'連結角色','lk',skd()[s[0]]||'');
        });
      };
      _linkOf(_self.uma||_self.el.dataset.name||'');
      (_self.slots||[]).forEach(function(sl){ if(sl&&sl.c)_linkOf(sl.c.n); });
    }
    (this.umaSk||[]).forEach(function(a){
      if(a[1]==='固有')return;    /* 固有技能育成開始就有，不花 SP，不進排行 */
      add(a[0],a[2],a[3],'',(a[1]==='覺醒'?'aw':(a[1]==='事件'?'ev':'iu')),a[4]||'',a[5],a[6],a[7],a[8],a[9]);
    });
    var rows=[],bad=[],_n;
    for(_n in seen){
      var r=seen[_n],pr=sPow(r.n,r.cat),base=pr[0],cost=pr[1];
      var why='';
      if(r.st&&r.st.split(',').indexOf(String(sid))<0)why='腳質不符：'+nmList(r.st,STN)+'限定';
      else if(r.dt&&r.dt.split(',').indexOf(String(did))<0)why='距離不符：'+nmList(r.dt,DTN)+'限定';
      else if(r.gd&&sc.gid&&r.gd.split(',').indexOf(String(sc.gid))<0)why='場地不符';
      /* 名次段：偏前／偏後的馬娘對同向技能放寬，反向技能收緊 */
      var pz=0;
      if(r.hi<=40)pz=1; else if(r.lo>=50)pz=2;
      else if(r.n.indexOf('前方')>=0||r.n.indexOf('領先')>=0||r.n.indexOf('領跑')>=0)pz=1;
      else if(r.n.indexOf('後方')>=0||r.n.indexOf('最後')>=0)pz=2;
      var edge=false;
      if(!why&&band&&(r.lo>band[1]||r.hi<band[0])){
        var gap=Math.max(r.lo-band[1],band[0]-r.hi);
        var allow=((tend==='偏前'&&pz===1)||(tend==='偏後'&&pz===2))?22:12;
        if(gap<=allow)edge=true;
        else why='名次區間不符：'+bandTxt(r.lo,r.hi);
      }
      var tf=1;
      if(pz){
        if(tend==='偏前')tf=(pz===1?1.15:0.88);
        else if(tend==='偏後')tf=(pz===2?1.15:0.88);
        else if(tend==='中段')tf=1.06;
      }
      if(!why&&tf<0.9)why='與馬娘傾向相反（'+tend+'馬學'+(pz===1?'前方':'後方')+'技）';
      var v=Math.round(base*catMod(r.cat,did)*(why?0:(edge?0.8:1))*tf*10)/10;
      var o={n:r.n,cat:r.cat,gold:r.gold,src:r.src,k:r.k,d:r.d,v:v,p:base,cost:cost,why:why,edge:edge};
      if(why)bad.push(o); else rows.push(o);   /* 只有「場景／傾向衝突」才進不推薦，分低只是排在後面 */
    }
    if(!rows.length&&!bad.length){
      return '<div class="skrk"><div class="hd"><b>技能優先學習排行</b>'+
        '<span>六格還是空的：先配好卡，排行才有可學技能</span></div></div>';
    }
    rows.sort(function(a,b){return (b.v-a.v)||(a.n>b.n?1:-1);});
    bad.sort(function(a,b){return (b.p-a.p)||(a.v-b.v)||(a.n>b.n?1:-1);});
    var gname={1:'草地',2:'沙地'};
    var stt='<div class="stt">場景 <b>'+esc((DTN[did]||'')+'・'+this.ssel.value+(sc.gid?('・'+(gname[sc.gid]||'')):''))+'</b>'+
      (sc.copy?('<i>'+esc(sc.copy)+'</i>'):'')+
      '<i>六卡 '+this.slots.filter(function(x){return !!x;}).length+' 張 · 可學技能 '+rows.length+' 條</i>'+
      '<span style="margin-left:6px">位置傾向 <b class="tdtag '+(TCLS[tend]||'te')+'" title="'+
      esc((self.tendWhy||'由固有／覺醒／初期技能推測')+'；名次區間會依此微調')+'">'+esc(tend)+'</b></span></div>';
    function chip(o){
      return '<span class="skl '+CATC[o.cat]+(o.gold?' gold':'')+'"'+icAttr(o.n)+' data-t="'+(CATN[o.cat]||'')+
        '" data-desc="'+esc(o.d||skd()[o.n]||'')+'">'+esc(o.n)+'</span>';
    }
    function ktag(o){
      if(!o.k)return '';
      var lbl={aw:'覺醒',iu:'初期',ev:'事件',sc:'劇本',lk:'連結'}[o.k]||'';
      return '<span class="k '+o.k+'">'+lbl+'</span>';
    }
    function item(o,i,isBad){
      var head='<div class="skrow2'+(isBad?' bad':'')+'"><span class="no">'+(i+1)+'</span>'+
        '<span class="nm">'+chip(o)+ktag(o)+'</span>'+
        (isBad?'':('<b class="v">'+fmt(o.v)+'</b>'+(o.cost?('<span class="sp">'+o.cost+'SP</span>'):'')))+'</div>';
      return isBad?(head+'<div class="skwhy">'+esc(o.why)+'</div>'):head;
    }
    function col(title,arr,cls,sub,limit,isBad){
      if(!arr.length&&!isBad)return '';
      var body=(limit?arr.slice(0,limit):arr).map(function(o,i){return item(o,i,isBad);}).join('')||
        '<div class="skrow2"><span class="why">沒有明顯不建議的技能</span></div>';
      return '<div class="skcol '+(cls||'')+'"><h5>'+esc(title)+(sub?('<em>'+esc(sub)+'</em>'):'')+'</h5>'+body+'</div>';
    }
    var grid=col('總排行',rows,'all',rows.length+' 條',0,false);
    SKCAT_ORDER.forEach(function(ci){
      var arr=rows.filter(function(o){return o.cat===ci;});
      grid+=col(CATN[ci]+'系',arr,'',arr.length+' 條',0,false);
    });
    grid+=col('不推薦',bad,'nr',bad.length+' 條',0,true);
    var foot='<p class="skfoot">優先度＝技能強度（效果量換算 0–100）× 場景係數（加速技短距加權、回復技長距加權、妨害／視野打折）× 契合度（條件正好命中 +10%、只在名次邊緣貼合 ×0.8）× 馬娘傾向係數（偏前／偏後同向 +15%、反向 −12%），三項加成吃滿時會超過 100。名次區間本身已按位置傾向平移過，這裡再按傾向放寬／收緊判定。固有技能自動取得，不列入；「劇本」＝當前劇本專屬技，「連結」＝育成角色或牌組裡有該連結角色時第 3 年 9 月後半可拿到的那組。</p>';
    var sa=(window.SCENSK||{})[sc.copy]||null;
    var grant=(sa&&sa.grant&&sa.grant.length)
      ? ('<div class="skgrant">本劇本自動取得（不花 SP）：'+sa.grant.map(function(g){
          return '<span class="skl '+CATC[g[1]]+(g[2]?' gold':'')+'"'+icAttr(g[0])+' data-t="'+(CATN[g[1]]||'')+
            '" data-desc="'+esc(skd()[g[0]]||'')+'">'+esc(g[0])+'</span>';
        }).join('')+'</div>')
      : '';
    return '<div class="skrk"><div class="hd"><b>技能優先學習排行</b>'+
      '<span>依當前模擬場景與馬娘傾向即時重算 · 六卡的靈感＋事件技能、馬娘的覺醒／初期／事件技能</span></div>'+
      stt+'<div class="skgrid">'+grid+'</div>'+grant+foot+'</div>';
  };
  function Sim(el){
    this.el=el;
    this.TMPL=(el.dataset.tmpl||'速度,持久力,力量,意志力,智力,友人團體').split(',');
    this.ownset={}; (JSON.parse(el.dataset.ownsk||'[]')).forEach(function(n){this.ownset[n]=1;},this);
    this.awlv=parseInt(el.dataset.awlv||'0',10);
    try{this.awmap=JSON.parse(el.dataset.awmap||'{}');}catch(e){this.awmap={};}
    try{this.baseSk=JSON.parse(el.dataset.base||'[]');}catch(e){this.baseSk=[];}
    /* 技能排行用：馬娘位置傾向與自帶技能（固有／覺醒／初期，含各自條件） */
    this.tend=el.dataset.tend||'均衡';
    this.tendWhy=el.dataset.tendwhy||'';
    try{this.umaSk=JSON.parse(el.dataset.umask||'[]');}catch(e){this.umaSk=[];}
    window.__SIMBY=window.__SIMBY||{};
    if(el.dataset.full)window.__SIMBY[el.dataset.full]=this;
    this.slots=this.TMPL.map(function(){return null;});
    this.prev=this.TMPL.map(function(){return null;});
    this.dsel=el.querySelector('.simd'); this.ssel=el.querySelector('.sims');
    this.gsel=el.querySelector('.simg');
    this.csel=el.querySelector('.simc');
    this.uma=el.dataset.uma||'';
    /* 同名角色可能有兩套衣裝（成長率、覺醒技都不同），方案要按衣裝分開存 */
    this.full=el.dataset.full||this.uma;
    this.gdef=this.gsel?(parseInt(this.gsel.value,10)||1):1;
    try{this.grow=JSON.parse(el.dataset.grow||'{}');}catch(e){this.grow={};}
    try{this.gapt=JSON.parse(el.dataset.gapt||'{}');}catch(e){this.gapt={};}
    /* 當前五維（依綻放等級取分段面板）與距離適性，供「預估達成度」計算 */
    try{this.cur=JSON.parse(el.dataset.cur||'{}');}catch(e){this.cur={};}
    try{this.dapt=JSON.parse(el.dataset.dapt||'{}');}catch(e){this.dapt={};}
    try{this.band=JSON.parse(el.dataset.band||'{}');}catch(e){this.band={};}
    var self=this;
    this.dsel.addEventListener('change',function(){self.render();});
    this.ssel.addEventListener('change',function(){self.render();});
    if(this.gsel)this.gsel.addEventListener('change',function(){self.render();});
    if(this.csel)this.csel.addEventListener('change',function(){self.render();});
    /* 屬性目標表：跟隨副本下拉切換 */
    this.plan=el.querySelector('.simplan');
    try{this.scen=JSON.parse((this.plan&&this.plan.dataset.scen)||'{}');}catch(e){this.scen={};}
    if(this.plan){
      this.scenNow=this.plan.querySelector('.scnow');
      this.scenCap=this.plan.querySelector('.pcap');
      this.scenLow=this.plan.querySelector('.plow');
      this.scenBld=this.plan.querySelectorAll('.scbuild');
      if(this.csel)this.csel.addEventListener('change',function(){self.renderScen();});
    }
    this.renderScen();
    this.typebar=el.querySelector('.simtype');
    this.myBox=el.querySelector('.mysav');
    /* 自訂方案那一行常駐：存／分享／導入都走同一層委派，重繪後不用重新綁 */
    if(this.myBox)this.myBox.addEventListener('click',function(e){
      var b=e.target.closest('[data-act]');
      if(b){
        var a=b.getAttribute('data-act');
        if(a==='mysave'){ self.mySave(); }
        else if(a==='share'){ self.myShare(); }
        else if(a==='import'){ self.myImport(); }
        return;
      }
      var del=e.target.closest('.mydel');
      if(del){ e.stopPropagation(); self.myDel(parseInt(del.getAttribute('data-mdd'),10)); return; }
      var c=e.target.closest('.mychip');
      if(c){ var i=parseInt(c.getAttribute('data-md'),10), dk=self.myList()[i]; if(dk)self.myLoad(dk); }
    });
    if(this.typebar)this.typebar.addEventListener('click',function(e){
      if(e.target.closest('.cfgclr')){self.clearType();return;}
      var b=e.target.closest('.cfgm'); if(!b)return;
      self.setType(b.dataset.k,parseInt(b.dataset.d,10));
    });
    /* 鎖定借卡類型：只換該型那一格；保護格（智力／友人）不動；雙速受距離與換格門檻約束 */
    this.borLock=null;
    this._manual=false;   /* 有沒有手動改過凸數／換卡（改過就先問一句再重配） */
    var blk=el.querySelector('.borlock');
    if(blk)blk.addEventListener('click',function(e){
      if(e.target.closest('[data-act]'))return;   /* 存為方案、總分排行有自己的處理，不進重配流程 */
      var run=function(){
        var d=e.target.closest('button[data-dir]');
        if(d){
          var dg=d.getAttribute('data-dir');
          if(dg==='自由'||dg==='可借卡'){ self.setBorLock(null); self.auto(); return; }
          self.setBorLock(self.borLock===dg?null:dg); self.auto(); return;
        }
        var b=e.target.closest('button[data-bor]'); if(!b)return;
        self.setBorLock(b.getAttribute('data-bor')||null);
        self.auto();
      };
      /* 站內浮層取代原生 confirm：改過凸數／換卡才問，確定後這次直接重配 */
      if(self._manual && !self._forceOnce){
        if(window.uiConfirm){
          window.uiConfirm('目前這組卡有手動調整（凸數或換卡），按「確定」會整組重配、原本的調整會消失。',
            function(){ self._forceOnce=true; run(); self._forceOnce=false; },
            {title:'要重配嗎'});
        } else if(!window.confirm('目前這組卡有手動調整（凸數或換卡），按「確定」會整組重配、原本的調整會消失。要繼續嗎？')) {
          return;
        } else { run(); }
        return;
      }
      self._forceOnce=false;
      run();
    });
    var ab=el.querySelector('[data-act="auto"]');
    if(ab)ab.addEventListener('click',function(){self.auto();});
    var rb=el.querySelector('[data-act="reset"]');
    if(rb)rb.addEventListener('click',function(){self.resetType();});
    var cb=el.querySelector('[data-act="clear"]');
    if(cb)cb.addEventListener('click',function(){
      for(var i=0;i<self.slots.length;i++){self.prev[i]=self.slots[i];}
      self.slots=self.TMPL.map(function(){return null;});
      self._manual=false;   /* 空卡組沒東西要保護 */
      self.render();self.toast('已清空（↺ 可逐格回退）');
    });
    this.borRankOn=false;
    var rk=el.querySelector('[data-act="rank"]');
    if(rk)rk.addEventListener('click',function(){self.toggleRank();});
    dirWatch(this);
  }
  /* 屬性值 → 評價點折算（1200 以下官方表插值，以上二次外推） */
  var _PTAB=[[0,0],[100,66],[200,181],[300,352],[400,577],[500,847],[600,1143],[700,1463],[800,1808],[900,2209],[1000,2635],[1100,3171],[1200,3841]];
  function ptOf(x){
    if(!x)return 0;
    if(x<=1200){
      for(var i=1;i<_PTAB.length;i++){
        if(x<=_PTAB[i][0]){
          var a=_PTAB[i-1],b=_PTAB[i];
          return Math.round(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]));
        }
      }
      return 3841;
    }
    return Math.round(0.0067*Math.pow(x-1000,2)+4.69*(x-1000)+2635);
  }
  /* 屬性目標：依副本切換五維軟上限與折算分 */
  Sim.prototype.renderScen=function(){
    if(!this.plan||!this.csel)return;
    var k=this.csel.value||'', d=this.scen[k];
    var tc0=this.scenCap?this.scenCap.querySelectorAll('td:not(.pdist)'):[];
    var tl0=this.scenLow?this.scenLow.querySelectorAll('td:not(.pdist)'):[];
    if(!d||k.indexOf('全部')>=0){
      if(this.scenNow)this.scenNow.textContent='請選擇具體劇本（全部劇本不提供統一目標）';
      var p0=this.plan.querySelector('.plow .pdist');
      if(p0)p0.textContent='折算分';
      if(this.scenLow)this.scenLow.classList.remove('warn');
      for(var a0=0;a0<tc0.length;a0++)tc0[a0].textContent='—';
      for(var b0=0;b0<tl0.length;b0++)tl0[b0].textContent='—';
      if(this.scenBld)for(var c0=0;c0<this.scenBld.length;c0++)this.scenBld[c0].style.display='none';
      return;
    }
    var caps=d.caps||[];
    var cal=!!d.turns;   /* 有反推回合數＝已有實戰校準 */
    var _sum=0; for(var q=0;q<caps.length;q++){_sum+=ptOf(caps[q]);}
    if(this.scenNow)this.scenNow.innerHTML=k+(d.turns?' · '+d.turns+' 回合':' · 回合數未反推')
      +' · 練滿屬性分 '+_sum.toLocaleString()+(cal?'':'<i class="warnTag">未經實戰校準</i>');
    var pl=this.plan.querySelector('.plow .pdist');
    if(pl)pl.textContent='折算分';
    if(this.scenLow)this.scenLow.classList.remove('warn');
    var tc=tc0, tl=tl0;
    for(var i=0;i<tc.length;i++){var v=caps[i]||0;tc[i].textContent=v||'-';}
    for(var j=0;j<tl.length;j++){tl[j].textContent=caps[j]?ptOf(caps[j]).toLocaleString():'-';}
    if(this.scenBld)for(var m=0;m<this.scenBld.length;m++)
      this.scenBld[m].style.display=(k==='無人島')?'':'none';
  };
  /* 卡型：即時改各位置張數，總數 1–6；六格為上限（遊戲基礎配置） */
  /* 顯示用：以實際卡組為準，空格沿用模板類型 */
  Sim.prototype.compCounts=function(){
    var o={}; TORDER.forEach(function(k){o[k]=0;});
    for(var i=0;i<this.slots.length;i++){
      var tp=(this.slots[i]&&this.slots[i].c&&this.slots[i].c.g)||this.TMPL[i];
      if(o[tp]!=null)o[tp]++;
    }
    return o;
  };
  /* 把模板對齊成實際卡組（手動改卡型前先對齊，避免 ± 與畫面顯示不同步） */
  Sim.prototype.compTmpl=function(){
    var a=[];
    for(var i=0;i<this.slots.length;i++){
      var sl=this.slots[i];
      a.push((sl&&sl.c&&sl.c.g)||this.TMPL[i]);
    }
    return a;
  };
  Sim.prototype.setType=function(k,d){
    if(TORDER.indexOf(k)<0)return;
    this.TMPL=this.compTmpl();
    var c=tmplCounts(this.TMPL),n=0;
    TORDER.forEach(function(x){n+=c[x];});
    if(d>0){
      /* 友人最多 1 張、其餘類型最多 6 張；滿 6 張就先減再加，不再自動跳去別類型 */
      var max=(k==='友人團體'?1:6);
      if(c[k]>=max){this.toast(k==='友人團體'?'友人最多 1 張':'單一類型最多 6 張');return;}
      if(n>=6){this.toast('六格已滿，請先減一張');return;}
      c[k]++;
    }else if(d<0){
      if(c[k]<=0)return;
      c[k]--;
    }
    var arr=[]; TORDER.forEach(function(x){for(var i=0;i<c[x];i++)arr.push(x);});
    while(arr.length<6)arr.push('');
    if(arr.length!==6){this.toast('卡型最多 6 格');return;}
    /* 連續調整卡型視為同一次編輯：基準固定為「開始調之前那組」，中途改動不當上一版 */
    if(!this._cfgBase||Date.now()-(this._cfgAt||0)>2500)this._cfgBase=this._lastTotal||0;
    this._cfgAt=Date.now(); this._cfgPending=true;
    var pool={},old=this.slots;
    old.forEach(function(sl){ if(sl){ (pool[sl.c.g]=pool[sl.c.g]||[]).push(sl); } });
    var next=arr.map(function(tp){ var a=pool[tp]; return (a&&a.length)?a.shift():null; });
    this.TMPL=arr; this.slots=next; this.prev=next.map(function(){return null;});
    this._manual=true;
    this.borLock=null;
    var blk0=this.el.querySelector('.borlock');
    if(blk0)blk0.querySelectorAll('button[data-bor]').forEach(function(x){x.classList.remove('on');});
    this.render();
    var self=this;
    clearTimeout(this._cfgT);
    this._cfgT=setTimeout(function(){
      self._cfgPending=false; self._cfgShow=true; self.render();
    },500);
  };
  /* 清空卡型點數：六格回到空位，6 點重新分配（不自動補到任何類型） */
  Sim.prototype.clearType=function(){
    if(!this._cfgBase||Date.now()-(this._cfgAt||0)>2500)this._cfgBase=this._lastTotal||0;
    this._cfgAt=Date.now(); this._cfgPending=true;
    var next=[null,null,null,null,null,null];
    this.TMPL=['','','','','','']; this.slots=next; this.prev=next.map(function(){return null;});
    this._manual=true;
    this.borLock=null;
    var blk=this.el.querySelector('.borlock');
    if(blk)blk.querySelectorAll('button[data-bor]').forEach(function(x){x.classList.remove('on');});
    this.render();
    var self=this;
    clearTimeout(this._cfgT);
    this._cfgT=setTimeout(function(){
      self._cfgPending=false; self._cfgShow=true; self.render();
    },500);
    this.toast('已清空卡型點數，6 點可分配');
  };
  /* 回復預設卡型：六色各 1 張，原有卡按類型沿用 */
  Sim.prototype.resetType=function(){
    var def=['速度','持久力','力量','意志力','智力','友人團體'];
    if(!this._cfgBase||Date.now()-(this._cfgAt||0)>2500)this._cfgBase=this._lastTotal||0;
    this._cfgAt=Date.now(); this._cfgPending=true;
    var pool={},old=this.slots;
    old.forEach(function(sl){ if(sl)(pool[sl.c.g]=pool[sl.c.g]||[]).push(sl); });
    var kept=0;
    var next=def.map(function(tp){var a=pool[tp];if(a&&a.length){kept++;return a.shift();}return null;});
    this.TMPL=def.slice(); this.slots=next; this.prev=next.map(function(){return null;});
    this._manual=true;
    this.render();
    var self=this;
    clearTimeout(this._cfgT);
    this._cfgT=setTimeout(function(){
      self._cfgPending=false; self._cfgShow=true; self.render();
    },500);
    this.toast('卡型已回復預設六色'+(kept?(kept<6?('（沿用原有 '+kept+' 張）'):''):''));
  };
  Sim.prototype.scene=function(){
    var d=parseInt(this.dsel.value,10)||3,g=(this.gsel?(parseInt(this.gsel.value,10)||0):0);
    var awn=0,m=this.awmap||{};
    for(var _ak in m){ if(parseInt(_ak,10)<=(this.awlv||0))awn++; }
    return {did:d,sid:SID[this.ssel.value]||0,dshort:DTG[d],style:this.ssel.value,
            gid:g,gapt:this.gapt||{},grow:this.grow||{},sand:g===2,
            cur:this.cur||{},dapt:this.dapt||{},
            band:(this.band||{})[this.ssel.value]||null,awn:awn,
            copy:(this.csel&&this.csel.value)||''};
  };
  /* 找與當前場景相同的那份六卡建議（下方版塊的「載入到模擬器」按鈕） */
  Sim.prototype.findDeck=function(sc){
    var box=this.el.closest?this.el.closest('.uma'):null;
    if(!box)box=this.el.parentNode;
    if(!box)return null;
    var want=sc.gid||this.gdef;
    if(want!==this.gdef)return null;   /* 六卡建議只針對馬娘本身的場地 */
    var hits=box.querySelectorAll('.simload');
    for(var i=0;i<hits.length;i++){
      var d=null;
      try{d=JSON.parse(hits[i].dataset.deck);}catch(e){continue;}
      if(!d||d.d!==sc.did||d.s!==sc.style)continue;
      var lab=(hits[i].parentNode.querySelector('b')||{}).textContent||'';
      return {deck:d,lab:lab};
    }
    return null;
  };
  /* 依卡型把自有卡補進空格（已填的格不動），回傳同一陣列 */
  function fillOwn(slots,tmpl,sc,ownset,uma){
    var used={},i,j,N=slots.length;
    for(i=0;i<N;i++)if(slots[i])used[slots[i].c.n]=1;
    for(i=0;i<N;i++){
      if(slots[i])continue;
      var tp=tmpl[i],best=null,bv=-1e9;
      /* 只比「這張卡現在的數據」：面板／訓練效果／友情／幹勁／技能，全部按它的實際凸數與等級取值。
         不判斷「有沒有練」——等級只是卡片數據的一部分，不是准入門檻（Q56）。 */
      for(j=0;j<D.own.length;j++){
        var c=D.own[j];
        if((c.g||'')!==tp||used[c.n]||(uma&&c.n===uma))continue;
        slots[i]={c:c,cx:c.cx||0};
        var v=evalDeck(slots,sc,ownset).total;
        slots[i]=null;
        if(v>bv){bv=v;best=c;}
      }
      if(best){slots[i]={c:best,cx:best.cx||0};used[best.n]=1;}
    }
    /* 收尾修正：上面是「逐格貪心」，空格時看不到後面的訓練效果／技能去重，
       容易把弱卡先塞進去。整組填滿後再對每格做一次全域換卡，直到不再變好。 */
    for(var round=0;round<3;round++){
      var improved=false;
      for(i=0;i<N;i++){
        if(!slots[i])continue;
        var tp2=tmpl[i],cur=slots[i],bestSl=cur,bestTotal=evalDeck(slots,sc,ownset).total;
        var used2={};
        for(j=0;j<N;j++)if(slots[j]&&j!==i)used2[slots[j].c.n]=1;
        for(j=0;j<D.own.length;j++){
          var c2=D.own[j];
          if((c2.g||'')!==tp2||used2[c2.n]||(uma&&c2.n===uma))continue;
          if(c2.n===cur.c.n){continue;}
          slots[i]={c:c2,cx:c2.cx||0};
          var v2=evalDeck(slots,sc,ownset).total;
          if(v2>bestTotal+1e-9){bestTotal=v2;bestSl=slots[i];}
        }
        slots[i]=bestSl;
        if(bestSl!==cur)improved=true;
      }
      if(!improved)break;
    }
    return slots;
  }
  /* 在指定格位裡挑一張借卡（滿破），使六卡總分最高。
     gate(curType,cardType,gain,base) 可選：不通過的候選直接剔除，不是整個放棄——
     這樣「最高分卡非法」時會自動回退到次高分的合法卡（例如智力卡不能塞力量位時，改用同型的速度卡）。 */
  function bestBorrow(slots,sc,ownset,pool,want,gate){
    var used={},base=evalDeck(slots,sc,ownset).total,best=null,rows=[];
    slots.forEach(function(sl){ if(sl)used[sl.c.n]=1; });
    want.forEach(function(s){
      var cur=slots[s],curT=(cur&&cur.c.g)||'';
      for(var j=0;j<pool.length;j++){
        var c=pool[j];
        if(used[c.n])continue;
        var keep=slots[s];
        slots[s]={c:c,cx:4};
        var v=evalDeck(slots,sc,ownset).total;
        slots[s]=keep;
        var gain=v-base;
        if(gain<=1e-6)continue;
        if(gate&&!gate(curT,c.g||'',gain,base))continue;
        rows.push({s:s,c:c,cx:4,t:v,g:gain});
      }
    });
    if(gate){
      rows.sort(function(a,b){return b.t-a.t;});
      return rows.length?rows[0]:null;
    }
    rows.forEach(function(r){ if(!best||r.t>best.t)best=r; });
    return best;
  }
  /* 單類型鎖的最高總分（與自動配卡的鎖類型路徑同口徑，供優先條比較用） */
  function lockScore(sim,sc,g){
    var N=sim.TMPL.length, uma=sim.uma||'', q, fi=-1;
    for(q=0;q<N;q++){ if(sim.TMPL[q]==='友人團體'){fi=q;break;} }
    var allPool=(CLD().all||[]).filter(function(c){return !c.srcOwn&&(!uma||c.n!==uma);});
    var pref=SCNF[sc.copy]||[];
    var okF=function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});};
    var d=new Array(N);
    fillOwn(d,sim.TMPL,sc,sim.ownset,uma);
    var bp=allPool.filter(function(c){return (c.g||'')===g;});
    var want=[];
    if(g==='友人團體'&&fi>=0){
      if(pref.length){ var pf=bp.filter(okF); if(pf.length)bp=pf; }
      want=[fi];
      if(pref.length&&d[fi]&&!okF(d[fi].c)){
        var od=null;(D.own||[]).forEach(function(c){ if(!od&&c.g==='友人團體'&&okF(c))od=c; });
        d[fi]=od?{c:od,cx:od.cx||0}:null;
      }
    }else{
      want=lockSlots(sim.TMPL,g);
    }
    var b=bestBorrow(d,sc,sim.ownset,bp,want,function(f,t,g,bs){
      return typeSwapOK(f,t,sc,g,bs,1);
    });
    return b?b.t:evalDeck(d,sc,sim.ownset).total;
  }
  /* 六色方案：速／持／力／意／智／友各一張；整組只有一個借卡位（先補空著的類型） */
  var SIXL=RULE.six_types.slice();
  function sixOwn(sim,sc){
    var uma=sim.uma||'', d=new Array(SIXL.length);
    fillOwn(d,SIXL,sc,sim.ownset,uma);
    var pref=SCNF[sc.copy]||[];
    if(pref.length){
      var okF=function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});};
      if(!d[5]||!okF(d[5].c)){
        var od=null;
        (D.own||[]).forEach(function(c){ if(!od&&c.g==='友人團體'&&okF(c))od=c; });
        d[5]=od?{c:od,cx:od.cx||0}:null;
      }
    }
    return d;
  }
  /* 借卡位：有空格就必須先補空格，六色齊全時每個類型都能頂替（仍只有一個借卡位） */
  function sixSlots(d){
    var miss=[],all=[],i;
    for(i=0;i<d.length;i++){ if(!d[i])miss.push(i); all.push(i); }
    return miss.length?miss:all;
  }
  /* 逐卡候選：每張借卡只頂替自己類型那一格，附帶整組卡組方便直接載入 */
  function sixCand(sim,sc,d){
    var uma=sim.uma||'', pref=SCNF[sc.copy]||[];
    var okF=function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});};
    var used={}; d.forEach(function(x){ if(x)used[x.c.n]=1; });
    var slots=sixSlots(d), rows=[];
    var pool=(CLD().all||[]).filter(function(c){
      if(c.srcOwn||used[c.n]||(uma&&c.n===uma))return false;
      if((c.g||'')==='友人團體'&&pref.length&&!okF(c))return false;
      return true;
    });
    pool.forEach(function(c){
      var s=-1;
      for(var j=0;j<slots.length;j++){ if(SIXL[slots[j]]===(c.g||'')){ s=slots[j]; break; } }
      if(s<0)return;
      var d2=d.slice(); d2[s]={c:c,cx:4};
      rows.push({s:s,c:c,cx:4,v:evalDeck(d2,sc,sim.ownset).total,deck:d2});
    });
    rows.sort(function(a,b){return b.v-a.v;});
    return rows;
  }
  function sixDeck(sim,sc,withBest){
    var d=sixOwn(sim,sc), base=evalDeck(d,sc,sim.ownset).total;
    if(!withBest)return {d:d,v:base,card:null};
    var rows=sixCand(sim,sc,d), miss=[],i;
    for(i=0;i<d.length;i++)if(!d[i])miss.push(i);
    if(miss.length){
      for(i=0;i<rows.length;i++){
        if(miss.indexOf(rows[i].s)>=0)return {d:d,v:rows[i].v,card:{s:rows[i].s,c:rows[i].c,cx:4}};
      }
      return {d:d,v:base,card:null};
    }
    for(i=0;i<rows.length;i++){
      if(rows[i].v>base+1e-9)return {d:d,v:rows[i].v,card:{s:rows[i].s,c:rows[i].c,cx:4}};
    }
    return {d:d,v:base,card:null};
  }
  /* 六色逐卡排行：以六色自有卡組為底，每張借卡只頂替自己類型那一格 */
  function sixRows(sim,sc){
    var sc0=sc||sim.scene(), d=sixOwn(sim,sc0);
    return {d:d,rows:sixCand(sim,sc0,d),base:evalDeck(d,sc0,sim.ownset).total};
  }
  /* 「自由」＝不鎖型別時實際能拿到的最高總分（與 auto() 自由分支同口徑：
     先填滿自有，再用「一張」借卡頂掉某一格，受保護格與換格門檻約束；
     有必帶友人的副本走友人分支；六色最優一併納入比較） */
  function freeBest(sim,sc,sixV){
    var N=sim.TMPL.length, uma=sim.uma||'', fi=-1, i;
    for(i=0;i<N;i++){ if(sim.TMPL[i]==='友人團體'){fi=i;break;} }
    var pref=SCNF[sc.copy]||[];
    if(pref.length&&fi>=0)return Math.max(lockScore(sim,sc,'友人團體'),sixV||0);
    var allPool=(CLD().all||[]).filter(function(c){return !c.srcOwn&&(!uma||c.n!==uma);});
    var d=new Array(N); fillOwn(d,sim.TMPL,sc,sim.ownset,uma);
    var want=[];
    for(i=0;i<N;i++){ if(i!==fi)want.push(i); }
    if(fi>=0&&!d[fi])want.push(fi);   /* 保護格靠 typeSwapOK 擋跨型，同型升級照樣能挑 */
    var b=bestBorrow(d,sc,sim.ownset,allPool,want,function(f,t,g,bs){
      return typeSwapOK(f,t,sc,g,bs,1);
    });
    var v=b?b.t:evalDeck(d,sc,sim.ownset).total;
    return Math.max(v,sixV||0);
  }
  /* 自動配卡：
     ① 鎖定借卡類型＝只換「該型那一格」的卡（同型頂替）；智力位與劇本友人位是保護格，永不頂替；
        短／一哩／中距在淨增益過門檻（見 配卡結構規則.json）時才允許把速度借卡放進意志／力量格＝雙速，
        長距離與無人島一律不開雙速
     ② 副本有必帶友人：自有該卡 0/1/2/3/4 凸 vs 借滿破，逐檔整套模擬取高者
     ③ 無必帶友人：第六格＝任意類型借卡位，全池全類型試算，但同樣受保護格與換格門檻約束 */
  Sim.prototype.auto=function(){
    var sc=this.scene(),self=this,N=this.TMPL.length;
    if(this._cfgBase>0&&Date.now()-(this._cfgAt||0)<6000)this._lastTotal=this._cfgBase;
    clearTimeout(this._cfgT);
    this._cfgBase=0; this._cfgPending=false;
    var uma=this.uma||'';
    var allPool=(CLD().all||[]).filter(function(c){return !c.srcOwn&&(!uma||c.n!==uma);});
    var pref=SCNF[sc.copy]||[];
    var fi=-1;
    for(var f=0;f<N;f++){ if(this.TMPL[f]==='友人團體'){fi=f;break;} }
    var _tm=this.TMPL;
    /* 候選格一律排除保護格（智力、劇本友人）：任何借卡都不得頂掉它們 */
    var attr=function(){var a=[];for(var q=0;q<N;q++)if(q!==fi)a.push(q);return a;};
    var blank=function(){var a=new Array(N);for(var q=0;q<N;q++)a[q]=null;return a;};
    var bestDeck=null,bTotal=-1e9,usedBorrow=null,mode='',note='',lostType='',dsOK=false;

    /* 副本必帶友人、自家又沒有那張：唯一借卡位必須留給友人，鎖定類型只能靠自有卡 */
    var ownDesF=null;
    if(pref.length){
      for(var qf=0;qf<(D.own||[]).length;qf++){
        var cf=D.own[qf];
        if(cf.g==='友人團體'&&pref.some(function(p){return p[0]===cf.n&&(!p[1]||p[1]===cf.t);})){ownDesF=cf;break;}
      }
    }
    var forceFriend=!!(this.borLock&&this.borLock!=='友人團體'&&pref.length&&fi>=0&&!ownDesF);

    /* ⓿ 全自有方案：完全不動用借卡位（進頁預設，系統推薦基準） */
    if(this.borLock==='全自有'){
      mode='own';
      var d0=blank();
      fillOwn(d0,this.TMPL,sc,this.ownset,uma);
      var missF=false;
      if(pref.length&&fi>=0){
        var okF0=function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});};
        if(!d0[fi]||!okF0(d0[fi].c)){
          var od0=null;
          (D.own||[]).forEach(function(c){ if(!od0&&c.g==='友人團體'&&okF0(c))od0=c; });
          d0[fi]=od0?{c:od0,cx:od0.cx||0}:null;
          missF=!od0;
        }
      }
      bestDeck=d0; bTotal=evalDeck(d0,sc,this.ownset).total;
      note='全自有方案：六格全自有、不動用借卡位（系統推薦基準）'
        +(pref.length&&fi>=0
            ? (missF
                ? '；此副本必帶友人「'+((pref[0]&&pref[0][0])||'指定卡')+'」你沒有自有卡，自有模式無法滿足副本要求'
                : '；副本必帶友人用自有「'+(d0[fi]?d0[fi].c.t:'')+'」（'+(d0[fi]?(d0[fi].cx||0):0)+' 凸）')
            : '');
    }
    /* ① 鎖定借卡類型 */
    else if(this.borLock==='六色'){
      mode='six';
      var six=sixDeck(this,sc,true);
      var d6=six.d.slice();
      if(six.card)d6[six.card.s]={c:six.card.c,cx:4};
      bestDeck=d6; bTotal=six.v; usedBorrow=six.card;
      note=six.card
        ? ('已鎖六色：六類型各一張，第 '+(six.card.s+1)+' 位借 '+six.card.c.t+'（'+six.card.c.g+'）')
        : '已鎖六色：六類型各一張，六卡全自有（借卡沒有增益）';
    }
    else if(this.borLock&&!forceFriend){
      mode='lock';
      var bp=allPool.filter(function(c){return (c.g||'')===self.borLock;});
      /* 鎖「友人」時副本必帶友人仍然有效：只能借這張（或該角色其他卡），不能換成別的友人 */
      if(this.borLock==='友人團體'&&pref.length){
        var pf=bp.filter(function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});});
        if(pf.length)bp=pf;
        /* Q129／Q130：必帶友人已有指定自有卡時不參與借卡，不拿借來的滿破同卡替換 */
        if(ownDesF)bp=[];
      }
      var d1=blank();
      fillOwn(d1,this.TMPL,sc,this.ownset,uma);
      var want1=[];
      /* 鎖類型＝只鎖「該型那一格」用誰；保護格（智力／友人）永不進候選 */
      if(this.borLock==='友人團體'&&fi>=0){
        want1=[fi];
        /* 友人位若被自家其他友人卡占著，改成只用副本指定那張（沒有就留空給借卡） */
        if(pref.length&&d1[fi]){
          var okF=pref.some(function(p){return p[0]===d1[fi].c.n&&(!p[1]||p[1]===d1[fi].c.t);});
          if(!okF){
            var ownDes=(D.own||[]).filter(function(c){return c.g==='友人團體'&&pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});})[0];
            d1[fi]=ownDes?{c:ownDes,cx:ownDes.cx||0}:null;
          }
        }
      }
      else want1=lockSlots(this.TMPL,this.borLock);
      /* 候選在挑選階段就過閘門：最高分的卡不合法時自動回退到次高的合法卡 */
      var b1=bestBorrow(d1,sc,this.ownset,bp,want1,function(f,t,g,b){
        return typeSwapOK(f,t,sc,g,b,1);
      });
      if(b1){
        var oldCard=d1[b1.s];
        if(oldCard&&oldCard.c.g!==b1.c.g)lostType=oldCard.c.g;
        d1[b1.s]={c:b1.c,cx:4};usedBorrow=b1;
      }
      bestDeck=d1; bTotal=b1?b1.t:evalDeck(d1,sc,this.ownset).total;
      /* 鎖「速度」的另一條路：同速位換卡不划算時，才評估「雙速」——把速度借卡放進意志／力量格。
         只有該距離允許、且增益過門檻才採用；兩者取高。 */
      if(this.borLock==='速度'&&canDouble(sc)){
        var dS=blank(); fillOwn(dS,this.TMPL,sc,this.ownset,uma);
        var donors=donorSlots(this.TMPL),sameV=bTotal;
        var bDS=donors.length?bestBorrow(dS,sc,this.ownset,bp,donors):null;
        if(bDS&&bDS.t>sameV&&swapPass(bDS.t-sameV,sameV,1)){
          var dname=dS[bDS.s]?dS[bDS.s].c.g:this.TMPL[bDS.s];
          dS[bDS.s]={c:bDS.c,cx:4};
          bestDeck=dS; bTotal=bDS.t; usedBorrow=bDS; lostType=dname; dsOK=true;
          note='已鎖「速度」：'+(DSH[sc.did]||sc.dshort||'')+'允許雙速，第 '+(bDS.s+1)+' 位（'+dname+'）改放速度借卡'
            +'，淨增益 +'+fmt(bDS.t-sameV)+'（智力位不動）';
        }
      }
      if(this.borLock==='友人團體'&&pref.length){
        var nmF=(b1&&b1.c.g==='友人團體')?b1.c.t:(d1[fi]?d1[fi].c.t:'友人卡');
        note='已鎖友人：副本必帶「'+nmF+'」'
          +(b1&&b1.c.g==='友人團體'?' → 已借滿破':(d1[fi]?(' → 自有 '+(d1[fi].cx||0)+' 凸，借滿破不會更高'):''));
      }
    }
    /* ② 副本必帶友人：0/1/2/3/4 凸自有 vs 借滿破 */
    else if(pref.length&&fi>=0){
      mode='friend';
      var lockOK=function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});};
      var ownF=(D.own||[]).filter(function(c){return c.g==='友人團體'&&lockOK(c);});
      /* Q129／Q130：已有副本必帶的自有友人時，不用借來的滿破同卡頂掉它；沒有時才只能借指定友人 */
      var borF=ownF.length?[]:allPool.filter(function(c){return c.g==='友人團體'&&lockOK(c)&&(!uma||c.n!==uma);});
      var attrP=allPool.filter(function(c){return (c.g||'')!=='友人團體';});
      var rows=[],realRow=null,borRow=null;
      ownF.forEach(function(c0){
        var real=c0.cx||0;
        for(var cv=0;cv<5;cv++){
          var cc={};for(var kk in c0)cc[kk]=c0[kk];
          cc.cx=cv; cc.lv=capLv(cc.r,cv,cc.mx);
          var d2=blank();
          d2[fi]={c:cc,cx:cv};
          fillOwn(d2,self.TMPL,sc,self.ownset,uma);
          var b2=bestBorrow(d2,sc,self.ownset,attrP,attr(),function(f,t,g,b){
            return typeSwapOK(f,t,sc,g,b,1);
          });
          var t2=b2?b2.t:evalDeck(d2,sc,self.ownset).total;
          var lost2=(b2&&d2[b2.s]&&d2[b2.s].c.g!==b2.c.g)?d2[b2.s].c.g:'';
          rows.push({cv:cv,name:c0.t,tot:t2,slots:d2,take:b2,lost:lost2});
          if(cv===real)realRow=rows[rows.length-1];
        }
      });
      borF.forEach(function(c){
        var d3=blank();
        d3[fi]={c:c,cx:4};
        fillOwn(d3,self.TMPL,sc,self.ownset,uma);
        var row={cv:'借',name:c.t,tot:evalDeck(d3,sc,self.ownset).total,slots:d3,take:null};
        rows.push(row);
        if(!borRow||row.tot>borRow.tot)borRow=row;
      });
      var pick=realRow||borRow||rows[0];
      if(borRow&&realRow&&borRow.tot>realRow.tot+1e-6)pick=borRow;
      if(pick){
        bestDeck=pick.slots.slice();
        if(pick.take)bestDeck[pick.take.s]={c:pick.take.c,cx:4};
        bTotal=pick.tot; usedBorrow=pick.take; lostType=pick.lost||'';
      }
      if(borRow&&realRow){
        var ownSorted=rows.filter(function(r){return typeof r.cv==='number';}).sort(function(a,b){return a.cv-b.cv;});
        var need=null,needTot=0;
        for(var q1=0;q1<ownSorted.length;q1++){ if(ownSorted[q1].tot>=borRow.tot-1e-6){need=ownSorted[q1].cv;needTot=ownSorted[q1].tot;break;} }
        note='副本必帶友人「'+(realRow.name||'友人卡')+'」：自有 '+realRow.cv+' 凸 '+fmt(realRow.tot)
          +' ／ 借滿破 '+fmt(borRow.tot)
          +(pick===borRow?' → 已借滿破':' → 用自有')
          +(need!==null&&need>realRow.cv?('；自有升到 '+need+' 凸（'+fmt(needTot)+'）才高於借滿破'):'');
      }else if(realRow){
        note='副本必帶友人「'+(realRow.name||'友人卡')+'」：使用自有 '+realRow.cv+' 凸 '+fmt(realRow.tot)+'，不另借友人';
      }
      if(realRow){
        if(usedBorrow&&lostType)note+='；借卡放在第 '+(usedBorrow.s+1)+' 位（'+usedBorrow.c.g+'），'+lostType+'位被擠出';
        if(usedBorrow&&(usedBorrow.c.g||'')!=='友人團體'&&usedBorrow.g!=null)
          note+='；另借「'+usedBorrow.c.t+'」（'+usedBorrow.c.g+'）頂第 '+(usedBorrow.s+1)+' 位 +'+fmt(usedBorrow.g);
      }else if(borRow){
        note='副本必帶友人「'+(borRow.name||'友人卡')+'」：我庫沒有這張，已借滿破占友人位';
      }
      if(forceFriend){
        note='已鎖「'+this.borLock+'」，但此副本必帶友人「'+(borRow?borRow.name:'指定卡')
          +'」、你沒有自有卡，借卡位只能給友人：'+this.borLock+'改由自有卡提供（'+fmt(bTotal)+'）';
      }
    }
    /* ③ 無必帶友人：第 6 格＝任意類型借卡位 */
    else{
      mode='free';
      var d4=blank();
      fillOwn(d4,this.TMPL,sc,this.ownset,uma);
      var want4=attr();
      if(fi>=0&&!d4[fi])want4.push(fi);
      var b4=bestBorrow(d4,sc,this.ownset,allPool,want4,function(f,t,g,b){
        return typeSwapOK(f,t,sc,g,b,1);
      });
      if(b4){
        var old4=d4[b4.s];
        if(old4&&old4.c.g!==b4.c.g){ lostType=old4.c.g; dsOK=true; }
        d4[b4.s]={c:b4.c,cx:4};usedBorrow=b4;
      }
      bestDeck=d4; bTotal=b4?b4.t:evalDeck(d4,sc,this.ownset).total;
    }
    this.slots=bestDeck;
    this.render();
    this._manual=false;   /* 這次是系統配的，之後鎖定切換可直接重配 */
    var nOwn=bestDeck.filter(function(x){return x&&x.c.srcOwn;}).length;
    var nB=bestDeck.filter(function(x){return x&&!x.c.srcOwn;}).length;
    var msg;
    if((mode==='friend'||mode==='lock'||mode==='six'||mode==='own')&&note)msg=note;
    else if(usedBorrow&&usedBorrow.c.g==='友人團體')msg='已自動配卡：借滿破友人「'+usedBorrow.c.t+'」占第 '+(usedBorrow.s+1)+' 位';
    else msg='已自動配卡：自有 '+nOwn+' 格'+(usedBorrow?('、第 '+(usedBorrow.s+1)+' 位借 '+usedBorrow.c.t):'、未動用借卡位');
    if(mode==='lock'&&usedBorrow&&this.borLock!=='友人團體'){
      msg+=dsOK?'':'・已鎖「'+this.borLock+'」（其餘類型僅供比較）';
      if(lostType&&!dsOK)msg+='；第 '+(usedBorrow.s+1)+' 位改放'+usedBorrow.c.g+'，'+lostType+'位被擠出';
    }else if(mode==='free'&&usedBorrow&&lostType){
      msg+=(dsOK?'；雙速：':'；')+'第 '+(usedBorrow.s+1)+' 位改放'+usedBorrow.c.g+'，'+lostType+'位被擠出'
        +(dsOK?'（'+fmt(usedBorrow.g)+' 分，已過換格門檻）':'');
    }
    this.toast(msg);
  };
  Sim.prototype.setAwaken=function(lv){
    this.awlv=lv;
    var os={}; (this.baseSk||[]).forEach(function(n){os[n]=1;});
    var m=this.awmap||{};
    for(var k in m){ if(parseInt(k,10)<=lv) os[m[k]]=1; }
    this.ownset=os;
    this.render();
  };
  /* ===== 鎖定借卡類型（含型別推薦優先級的點選） ===== */
  Sim.prototype.setBorLock=function(g){
    this.borLock=g||null;
    var blk=this.el.querySelector('.borlock');
    if(blk)blk.querySelectorAll('button[data-bor]').forEach(function(x){
      x.classList.toggle('on',(x.getAttribute('data-bor')||null)===this.borLock);
    },this);
    this.render();
    this.toast(this.borLock
      ? (this.borLock==='全自有'
          ? '已切「全自有」：六格全自有、不佔借卡位（想比借卡收益改「自由」）'
          : (this.borLock==='六色'
              ? '已鎖「六色」：強制速／持／力／意／智／友各一張，借卡只頂替同類型那一格'
              : ('已鎖定「'+this.borLock+'」：只換該型那一格；智力與友人位不動；'
                 +'雙速僅短／一哩／中距且淨增益過門檻才開，長距離與無人島不開')))
      : '已切「自由」：不鎖型別，工具自己挑最划算的一張；不划算就退回全自有');
  };
  /* 借卡類型優先級：每個類型各自「最好的一張滿破借卡」能拿到的六卡總分，由高到低
     友人卡只放友人位；其他卡只放屬性位（已選的卡不重複） */
  Sim.prototype.typeTop=function(){
    var sc=this.scene(), self=this, slots=this.slots.slice(), n=slots.length;
    if(slots.filter(Boolean).length<2)return null;
    if(this.borLock==='全自有')return null;   /* 全自有不談借卡，優先條隱藏 */
    if(this.borLock==='六色'){
      var sx=sixDeck(this,sc,true);
      var arr0=[];
      TORDER.forEach(function(k){ arr0.push({g:k,v:lockScore(this,sc,k)}); },this);
      arr0.push({g:'六色',v:sx.v,c:sx.card?sx.card.c:null});
      arr0.sort(function(a,b){return b.v-a.v;});
      return arr0;
    }
    var pref=SCNF[sc.copy]||[],fi=-1;
    for(var f=0;f<this.TMPL.length;f++){ if(this.TMPL[f]==='友人團體'){fi=f;break;} }
    /* 副本必帶友人且已借滿破：借卡位被友人占死，只比這張友人卡 */
    if(pref.length&&fi>=0&&slots[fi]&&!slots[fi].c.srcOwn){
      var frOnly=(CLD().all||[]).filter(function(c){
        return !c.srcOwn&&c.g==='友人團體'&&pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});
      });
      var bF=null;
      frOnly.forEach(function(c){
        var keep=slots[fi]; slots[fi]={c:c,cx:4};
        var v=evalDeck(slots,sc,self.ownset).total;
        slots[fi]=keep;
        if(!bF||v>bF.v)bF={g:'友人團體',v:v,c:c};
      });
      return bF?[bF]:null;
    }
    var bslot=-1,k;
    for(k=n-1;k>=0;k--){ if(slots[k]&&!slots[k].c.srcOwn&&k!==fi){bslot=k;break;} }
    var attr=[];for(k=0;k<n;k++)if(k!==fi)attr.push(k);
    var want=bslot>=0?[bslot]:attr.slice();
    /* 鎖「友人」＝借卡只能放友人位，屬性類型不列 */
    if(this.borLock==='友人團體')want=[];
    var best={};
    /* 逐格試算：其他格不重複；被替換的那一格本身可以再用（所以現用卡也在候選內） */
    var test=function(s,pool){
      var used={};
      slots.forEach(function(x,j){ if(x&&j!==s)used[x.c.n]=1; });
      for(var j=0;j<pool.length;j++){
        var c=pool[j];
        if(used[c.n])continue;
        if(self.uma&&c.n===self.uma)continue;
        var keep=slots[s]; slots[s]={c:c,cx:4};
        var v=evalDeck(slots,sc,self.ownset).total;
        slots[s]=keep;
        var g=c.g||'其他';
        if(!best[g]||v>best[g].v)best[g]={g:g,v:v,c:c};
      }
    };
    var poolAll=(CLD().all||[]).filter(function(c){return !c.srcOwn;});
    var attrPool=poolAll.filter(function(c){return (c.g||'')!=='友人團體';});
    var frPool=poolAll.filter(function(c){
      if((c.g||'')!=='友人團體')return false;
      if(!pref.length)return true;
      return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});
    });
    want.forEach(function(s){ test(s,attrPool); });
    /* 友人位：自家那張已滿破、又沒鎖友人時就沒得借（借同一張不會更高），不再列同分項 */
    if(fi>=0&&(this.borLock==='友人團體'||!this.borLock&&!(slots[fi]&&slots[fi].c.srcOwn&&(slots[fi].c.cx||0)>=4)))test(fi,frPool);
    var arr=[];
    for(var g2 in best)arr.push(best[g2]);
    arr.sort(function(a,b){return b.v-a.v;});
    return arr;
  };
  /* 借卡優先條的固定七項：六個類型各「鎖它能拿多少」＋六色方案。
     只跟育成馬／場景／自有卡池／卡型模板有關，跟當前這組卡無關，
     所以切換前面卡型時數字與位置完全不變，只換金光與提示。
     同一個模擬器算一次就快取，避免 47 個實例反覆重算。 */
  Sim.prototype.dirVals=function(){
    var sc=this.scene(), self=this;
    var own='';
    if(this.ownset){ var ks=Object.keys(this.ownset).sort(); own=ks.map(function(k){return k+':'+self.ownset[k];}).join(','); }
    var key=(this.uma||'')+'|'+sc.did+'/'+sc.style+'/'+sc.gid+'|'+(sc.copy||'')+'|'+own+'|'+this.TMPL.join(',');
    if(this._dvKey===key&&this._dv)return this._dv;
    var arr=[], _sx=sixDeck(this,sc,true);
    TORDER.forEach(function(k){ arr.push({g:k,v:lockScore(self,sc,k)}); });
    arr.push({g:'六色',v:_sx.v});
    arr.push({g:'全自有',v:sixDeck(this,sc,false).v});
    /* 「自由」不另列：它等於這裡各項的第一名，重複列只會並排三個同分 */
    arr.sort(function(a,b){return b.v-a.v;});
    this._dvKey=key; this._dv=arr;
    return arr;
  };
  /* Q41：「借卡優先」那一行已併入總分排行左欄（dirRankHTML），這裡只把它收起來 */
  Sim.prototype.renderDir=function(){
    var box=this.el.querySelector('.bordir');
    if(!box)return;
    if(!box.hidden||box.innerHTML){ box.hidden=true; box.innerHTML=''; }
    this._dirSig='';
  };
  /* 排行左欄：借卡優先（各類型最高分）＋ 我的方案（自訂卡組），都是圖形化條形排名 */
  Sim.prototype.dirRankHTML=function(){
    var self=this, arr=this.dirVals()||[];
    var rows=[], k, v;
    arr.forEach(function(o){ rows.push({t:'t',g:o.g,v:o.v}); });
    if(this.slots&&this.slots.some(function(s){return !!s;})){
      var cv=this._lastTotal;
      if(typeof cv!=='number'){try{cv=evalDeck(this.slots,this.scene(),this.ownset).total}catch(e){cv=null}}
      if(cv!=null)rows.push({t:'c',name:'目前自訂',v:cv});
    }
    this.myList().forEach(function(dk,idx){
      var mv=self.myScore(dk);
      if(mv!=null)rows.push({t:'d',name:dk.name||('方案'+(idx+1)),v:mv,i:idx});
    });
    rows.sort(function(a,b){return b.v-a.v;});
    var mx=rows.length?rows[0].v:0, mn=rows.length?rows[rows.length-1].v:0;
    var span=Math.max(mx-mn,1);
    var bar=function(x){ return rankW(x,mx); };
    var nDk=0,hasCur=false; rows.forEach(function(r){ if(r.t==='d')nDk++; if(r.t==='c')hasCur=true; });
    var h='<div class="drhd"><b>借卡優先</b><span>各類型最高分'+(hasCur?'＋目前自訂':'')+(nDk?('＋自訂方案 '+nDk+' 套'):'')+'・點一行鎖定／載入</span></div>';
    if(!rows.length){
      h+='<div class="uiempty sm left">先配幾張卡再開排行</div>';
      return h;
    }
    rows.forEach(function(r){
      var isDk=(r.t==='d'), isCur=(r.t==='c');
      var on=!isCur&&!isDk&&(self.borLock===r.g);
      var nm=isDk?r.name:(isCur?'目前自訂':(r.g==='友人團體'?'友人':r.g));
      h+='<div class="drrow'+(isDk?' dk':'')+(isCur?' cur':'')+(r.v===mx?' top':'')+(on?' on':'')+'" '
        +(isCur?'data-cur="1" title="目前檯面上的自訂卡組"':(isDk?('data-dk="'+r.i+'" title="點此載入「'+esc(r.name)+'」（自訂方案）"'):('data-dr="'+esc(r.g)+'" title="'+esc(r.g+'：該類型最高 '+fmt(r.v)+(on?'（目前鎖定）':'・點此鎖定並重配'))+'"')))
        +'><b class="drn">'+esc(nm)+'</b>'+(isDk?'<span class="drtag">方案</span>':(isCur?'<span class="drtag">目前</span>':''))
        +'<span class="drbar"><i style="width:'+bar(r.v)+'%"></i></span>'
        +'<i class="drv">'+fmt(r.v)+'</i>'
        +'<em>'+(r.v===mx?'最高':'−'+fmt(mx-r.v))+'</em></div>';
    });
    return h;
  };
  Sim.prototype.bindDirRank=function(box){
    var self=this;
    [].forEach.call(box.querySelectorAll('.drrow[data-dr]'),function(r){
      r.addEventListener('click',function(){
        var g=r.getAttribute('data-dr'); if(!g)return;
        self.setBorLock(g); self.auto();
      });
    });
    [].forEach.call(box.querySelectorAll('.drrow[data-dk]'),function(r){
      r.addEventListener('click',function(){
        var dk=self.myList()[parseInt(r.getAttribute('data-dk'),10)];
        if(dk)self.myLoad(dk);
      });
    });
  };
  /* 只在模擬器進入視窗時才算優先級：47 個實例全算會卡住主執行緒；
     多個同時進場時排隊串行算，避免一次佔滿主執行緒 */
  var _dirIO=null, _dirQ=[], _dirT=null;
  function _dirNext(){
    _dirT=null;
    var s=_dirQ.shift();
    if(!s)return;
    try{ s.renderDir(); }catch(e){}
    if(_dirQ.length)_dirT=setTimeout(_dirNext,60);
  }
  function _dirPush(s){
    for(var i=0;i<_dirQ.length;i++){ if(_dirQ[i]===s)return; }
    _dirQ.push(s);
    if(!_dirT)_dirT=setTimeout(_dirNext,30);
  }
  function dirWatch(sim){
    if(typeof IntersectionObserver!=='function'){ sim._dirVisible=true; _dirPush(sim); return; }
    if(!_dirIO){
      _dirIO=new IntersectionObserver(function(es){
        es.forEach(function(en){
          var s=en.target.__sim;
          if(!s)return;
          s._dirVisible=!!en.isIntersecting;
          if(en.isIntersecting)_dirPush(s);
        });
      },{rootMargin:'240px 0px'});
    }
    var box=sim.el.querySelector('.bordir');
    var host=sim.el.querySelector('.borlock')||box;
    if(!host)return;
    host.__sim=sim;
    _dirIO.observe(host);
  }
  /* ===== 鎖定總分排行：借卡位逐張試總庫滿破卡，按六卡總分排成條形榜 ===== */
  Sim.prototype.toggleRank=function(){
    this.borRankOn=!this.borRankOn;
    var btn=this.el.querySelector('[data-act="rank"]');
    if(btn)btn.classList.toggle('on',this.borRankOn);
    this.renderRank();
    if(this.borRankOn&&this._rkCount)this.toast('總分排行：'+this._rkCount+' 張候選，取總分前 8');
  };
  Sim.prototype.renderRank=function(){
    var box=this.el.querySelector('.borrank');
    if(!box)return;
    if(!this.borRankOn){ box.hidden=true; box.innerHTML=''; return; }
    box.hidden=false;
    var sc=this.scene(), self=this, slots=this.slots.slice();
    var pref=SCNF[sc.copy]||[],fi=-1,t;
    for(t=0;t<this.TMPL.length;t++){ if(this.TMPL[t]==='友人團體'){fi=t;break;} }
    /* 借卡位＝目前那張總庫卡（優先非友人位）；六卡全自有時取最後一個屬性位試算 */
    var idx=-1,i;
    for(i=slots.length-1;i>=0;i--){ if(slots[i]&&!slots[i].c.srcOwn&&i!==fi){ idx=i; break; } }
    if(idx<0)for(i=slots.length-1;i>=0;i--){ if(slots[i]&&!slots[i].c.srcOwn&&!(pref.length&&i===fi)){ idx=i; break; } }
    if(idx<0&&pref.length&&this.borLock&&this.borLock!=='友人團體'){
      for(i=0;i<slots.length;i++){ if(slots[i]&&slots[i].c.srcOwn&&slots[i].c.g===this.borLock){ idx=i; break; } }
    }
    var ownOnly=false;
    if(idx<0){
      /* 六卡全自有：借卡可以頂任何一格，但智力／友人屬保護格，優先挑非保護格試算 */
      for(i=slots.length-1;i>=0;i--){ if(i!==fi&&!isProt(this.TMPL[i])){ idx=i; break; } }
      if(idx<0)for(i=slots.length-1;i>=0;i--){ if(i!==fi){ idx=i; break; } }
      if(idx<0)idx=slots.length-1;
      ownOnly=true;
    }
    if(slots.filter(Boolean).length<2){
      box.innerHTML='<div class="brhd"><b>總分排行</b><span class="brsub">先自動配卡或點滿幾格再開排行</span></div>';
      this._rkCount=0; return;
    }
    /* 鎖六色：逐卡混排（第一名可能是速度卡、第二名力量卡），點哪行就載入那套六色方案 */
    if(this.borLock==='六色'){
      var SX=sixRows(this,sc), sixBase=SX.d, rows6=SX.rows, sixV0=SX.base;
      this._rkCount=rows6.length;
      var mx6=rows6.length?rows6[0].v:0, mn6=rows6.length?rows6[rows6.length-1].v:0, sp6=Math.max(mx6-mn6,1);
      var h6='<div class="brhd"><b>總分排行</b><span class="brsub">鎖定「六色」・六類型各一張，借卡只頂替同型・'+rows6.length+' 張</span>'
        +'<button type="button" class="brx" data-rankclose="1">收起</button></div>'
        +'<div class="brbase"><span class="bsb b-six">六色不借</span><b>'+fmt(sixV0)+'</b>'
        +'<span class="bsb b-any">六色借一張</span><b>'+fmt(mx6)+'</b>'
        +(mx6>sixV0+1e-9?('<em>借一張 +'+fmt(mx6-sixV0)+'</em>'):'<em>不借更划算</em>')+'</div>';
      if(!rows6.length){
        h6+='<div class="uiempty sm left">沒有可比較的卡</div>';
      }else{
        h6+='<div class="brlist">';
        rows6.slice(0,8).forEach(function(o,i){
          var w=rankW(o.v,mx6);
          h6+='<div class="brrow'+(i===0?' top':'')+'" data-r6="'+i+'" title="'+esc(o.c.t)
            +'・'+(i===0?'最高分':'−'+fmt(mx6-o.v))+'・點此載入這套六色方案">'
            +'<span class="brk">'+(i+1)+'</span>'
            +'<span class="brnm"><span class="bn"><b>'+esc(o.c.n||o.c.t)+'</b>'
            +'<em class="tp '+tpCls(o.c.g)+'">'+esc(o.c.g||'')+'</em></span><i>'+esc(o.c.n?o.c.t:'')+'</i></span>'
            +'<span class="brbar"><i style="width:'+w+'%"></i></span>'
            +'<b class="brv">'+fmt(o.v)+'</b>'
            +'<span class="brd">'+(i===0?'最高':'−'+fmt(mx6-o.v))+'</span></div>';
        });
        h6+='</div>';
      }
      box.innerHTML='<div class="brcols"><div class="brcol c1">'+this.dirRankHTML()+'</div>'
        +'<div class="brcol c2">'+h6+'</div></div>';
      this.bindDirRank(box);
      var xc6=box.querySelector('[data-rankclose]');
      if(xc6)xc6.addEventListener('click',function(){ self.borRankOn=false;
        var b=self.el.querySelector('[data-act="rank"]'); if(b)b.classList.remove('on');
        self.renderRank(); });
      [].forEach.call(box.querySelectorAll('.brrow[data-r6]'),function(r){
        r.addEventListener('click',function(){
          var o=rows6[parseInt(r.getAttribute('data-r6'),10)]; if(!o)return;
          self.prev=self.slots.slice(); self.slots=o.deck.slice(); self.render();
          self.toast('已載入六色方案：第 '+(o.s+1)+' 位借 '+o.c.t+'（'+o.c.g+'）');
        });
      });
      return;
    }
    var used={};
    slots.forEach(function(s,k){ if(s&&k!==idx)used[s.c.n]=1; });
    /* 借卡位只有一個：副本必帶友人、且那張友人已經在場上（自有或已借滿破）時，
       其他類型就不能再借第二張，只列自有卡 */
    var prefOK2=function(c){return pref.some(function(p){return p[0]===c.n&&(!p[1]||p[1]===c.t);});};
    var friendBorrowed=fi>=0&&slots[fi]&&!slots[fi].c.srcOwn;
    var needF=pref.length>0&&fi>=0&&!(slots[fi]&&slots[fi].c.srcOwn&&prefOK2(slots[fi].c));
    var borrowLockedOut=this.borLock!=='友人團體'&&(needF||friendBorrowed);
    /* 鎖「友人」＝只能換第 6 格那張友人卡 */
    if(this.borLock==='友人團體'&&fi>=0)idx=fi;
    var curSlot=slots[idx]||null;
    var curV=curSlot?evalDeck(slots,sc,self.ownset).total:null;
    var base=slots.slice();
    var pool=(CLD().all||[]).filter(function(c){
      if(c.srcOwn||used[c.n]||(self.uma&&c.n===self.uma))return false;
      if(borrowLockedOut)return false;
      if(self.borLock==='友人團體'&&pref.length&&!prefOK2(c))return false;
      if(self.borLock&&self.borLock!=='全自有'&&(c.g||'')!==self.borLock)return false;
      if(curSlot&&!curSlot.c.srcOwn&&c.n===curSlot.c.n)return false;
      return true;
    });
    /* 我庫同類型卡也進排行：借卡位手動換成自有卡後，要能與可借的卡直接比 */
    var mine=(D.own||[]).filter(function(c){
      if(used[c.n]||(self.uma&&c.n===self.uma))return false;
      if(pref.length&&c.g==='友人團體'&&self.borLock!=='友人團體')return false;
      if(self.borLock==='友人團體'&&pref.length&&!prefOK2(c))return false;
      if(self.borLock&&self.borLock!=='全自有'&&(c.g||'')!==self.borLock)return false;
      if(curSlot&&curSlot.c.srcOwn&&c.n===curSlot.c.n)return false;
      return true;
    });
    var rows=[];
    /* 閘門來源型別＝該格的結構型別（借卡進哪一格，就佔那一格的型別；
       速度頂意志／力量要另過距離與門檻，智力／友人不會被頂掉） */
    var fromT=(this.TMPL[idx]||'');
    var gateOK=function(c,v){
      if(!fromT)return true;
      return typeSwapOK(fromT,c.g||'',sc,v-(curV||0),curV||0,1);
    };
    for(var k=0;k<pool.length;k++){
      base[idx]={c:pool[k],cx:4};
      var v1=evalDeck(base,sc,self.ownset).total;
      if(!gateOK(pool[k],v1))continue;
      rows.push({c:pool[k],v:v1,cx:4});
    }
    for(var k2=0;k2<mine.length;k2++){
      base[idx]={c:mine[k2],cx:mine[k2].cx||0};
      var v2=evalDeck(base,sc,self.ownset).total;
      if(!gateOK(mine[k2],v2))continue;
      rows.push({c:mine[k2],v:v2,cx:mine[k2].cx||0,own:true});
    }
    base[idx]=slots[idx];
    if(curSlot)rows.push({c:curSlot.c,v:curV,cur:true,cx:curSlot.cx||0,own:!!curSlot.c.srcOwn});
    /* 基準數字：全自有（不借）／自由（最划算的一張） */
    var _ownV=0,_anyV=0;
    try{ _ownV=sixDeck(this,sc,false).v; }catch(e){ _ownV=0; }
    try{ _anyV=freeBest(this,sc,sixDeck(this,sc,true).v); }catch(e){ _anyV=_ownV; }
    rows.sort(function(a,b){return b.v-a.v;});
    this._rkCount=rows.length;
    var max=rows.length?rows[0].v:0, min=rows.length?rows[rows.length-1].v:0;
    var span=Math.max(max-min,1);
    var rankOf=0, curV2=null;
    if(curSlot){ for(var q=0;q<rows.length;q++){ if(rows[q].cur){rankOf=q+1;curV2=rows[q].v;break;} } }
    var h='<div class="brhd"><b>總分排行</b><span class="brsub">'
      +(this.borLock?(this.borLock==='全自有'?'全自有（不借卡）':('鎖定「'+this.borLock+'」')):'不鎖型（任意類型一張）')
      +'・總庫滿破＋我庫同型'+(curSlot?('・當前 '+(curSlot.cx||0)+' 凸'):'')
      +'・'+(borrowLockedOut?'試算格＝第 ':'借卡位＝第 ')+(idx+1)+' 位・'+rows.length+' 張'
      +(borrowLockedOut?'・借卡位已被必帶友人佔用，只列自有卡':'')
      +((ownOnly&&!slots.some(function(x){return x&&!x.c.srcOwn;}))?'（六卡全自有，試算用第 '+(idx+1)+' 格）':'')+'</span>'
      +'<button type="button" class="brx" data-rankclose="1">收起</button></div>'
      +'<div class="brbase"><span class="bsb b-own">全自有</span><b>'+fmt(_ownV)+'</b>'
      +'<span class="bsb b-any">最佳借一張</span><b>'+fmt(_anyV)+'</b>'
      +(_anyV>_ownV+1e-9?('<em>借一張 +'+fmt(_anyV-_ownV)+'</em>'):'<em>不借更划算</em>')+'</div>';
    if(!rows.length){
      h+='<div class="uiempty sm left">'+(borrowLockedOut?'借卡位已被必帶友人佔用，且沒有可換的同型自有卡':'（總庫與我庫都沒有這類型的卡）')+'</div>';
    }else{
      var rowHTML=function(o,i){
        var w=rankW(o.v,max);
        var isCur=!!o.cur&&self.borLock!=='全自有';
        var ct=isCur?('目前這張・'+(o.cx||0)+' 凸'):(o.own?'自有卡・'+(o.cx||0)+' 凸，點此換上':'（滿破）點此換上');
        return '<div class="brrow'+(i===0?' top':'')+(isCur?' cur':'')+'" data-n="'+esc(o.c.n)+'" data-own="'+(o.own?1:0)+'" title="'+esc((o.c.n?o.c.n+' ':'')+o.c.t)+'・'+ct+'">'
          +'<span class="brk">'+(i+1)+'</span>'
          +'<span class="brnm"><span class="bn"><b>'+esc(o.c.n||o.c.t)+'</b>'
          +(o.c.g?'<em class="tp '+tpCls(o.c.g)+'">'+esc(o.c.g)+'</em>':'')+(o.own&&!isCur?'<em class="cur">自有</em>':'')+(isCur?'<em class="cur">使用中</em>':'')
          +'</span><i>'+esc(o.c.n?o.c.t:'')+'</i></span>'
          +'<span class="brbar"><i style="width:'+w+'%"></i></span>'
          +'<b class="brv">'+fmt(o.v)+'</b>'
          +'<span class="brd">'+(i===0?'最高':'−'+fmt(max-o.v))+'</span></div>';
      };
      h+='<div class="brlist">';
      rows.slice(0,10).forEach(function(o,i){ h+=rowHTML(o,i); });
      if(curSlot&&rankOf>10)h+='<div class="brsep">⋯ 中間略 ⋯</div>'+rowHTML(rows[rankOf-1],rankOf-1);
      h+='</div>';
      if(curSlot){
        var tail=rankOf===1?'，已是最高分':('，距最高 −'+fmt(max-curV2)+(curSlot.c.srcOwn?'':'，換滿破可漲 +'+fmt(max-curV2)));
        h+='<div class="uiempty sm left">當前這張（'+(curSlot.cx||0)+' 凸）第 '+rankOf+'／'+rows.length+' 名'+tail+'</div>';
      }
    }
    box.innerHTML='<div class="brcols"><div class="brcol c1">'+this.dirRankHTML()+'</div>'
      +'<div class="brcol c2">'+h+'</div></div>'
      +'<div class="uiempty sm left" style="margin-top:6px">總庫卡預設滿凸滿等（4凸）參與排行；自有卡按目前凸數即時計分（台服週年後無實際等級，分數依凸數走）。</div>';
    this.bindDirRank(box);
    var xc=box.querySelector('[data-rankclose]');
    if(xc)xc.addEventListener('click',function(){ self.borRankOn=false;
      var b=self.el.querySelector('[data-act="rank"]'); if(b)b.classList.remove('on');
      self.renderRank(); });
    [].forEach.call(box.querySelectorAll('.brrow[data-sp]'),function(r){
      r.addEventListener('click',function(){
        var sp=r.getAttribute('data-sp');
        if(sp==='own'){ self.setBorLock('全自有'); }
        else { self.setBorLock(null); }
        self.auto();
      });
    });
    [].forEach.call(box.querySelectorAll('.brrow[data-n]'),function(r){
      r.addEventListener('click',function(){
        if(r.classList.contains('cur')){ self.toast('這張就是目前用的：要改凸數請用卡片下方的凸數下拉'); return; }
        var nm=r.getAttribute('data-n'),own=r.getAttribute('data-own')==='1',o=null;
        for(var z=0;z<rows.length;z++){ if(rows[z].c.n===nm&&(!!rows[z].own)===own){o=rows[z];break;} }
        if(!o)return;
        self.prev[idx]=self.slots[idx];
        self.slots[idx]={c:o.c,cx:o.own?(o.c.cx||0):4};
        self._manual=true;
        self.render();
        self.toast('第 '+(idx+1)+' 位已換上 '+o.c.t+(o.own?'（自有 '+(o.c.cx||0)+' 凸）':'（滿破）'));
      });
    });
  };
  /* ===== 我的方案（自訂卡組）：存在 localStorage，按「衣裝」分開存 =====
     只做三件事：存下這六張、載回這六張、在總分排行裡比一下當前場景的分數。
     不參與鎖型、不參與推薦、不做類型標籤。
     鍵是完整名（data-full，含 [衣裝]）——同名角色兩套衣裝成長率不同，共用一份會互相串分。 */
  Sim.prototype.myKEY='uma_mydecks_v1';
  Sim.prototype.myAll=function(){
    try{ var o=JSON.parse(localStorage.getItem(this.myKEY)||'{}'); return (o&&typeof o==='object')?o:{}; }
    catch(e){ return {}; }
  };
  Sim.prototype.myList=function(){
    var a=this.myAll()[this.full||this.uma||'']; return Array.isArray(a)?a:[];
  };
  Sim.prototype.myStore=function(a){
    var o=this.myAll(); o[this.full||this.uma||'']=a;
    try{ localStorage.setItem(this.myKEY,JSON.stringify(o)); }
    catch(e){ this.toast('這台瀏覽器不讓存（無痕／私密模式？）'); }
    this.myPush(a);
  };
  /* 推回存檔檔（我的方案存檔.json）；開檔模式或沒起服務時就只留 localStorage */
  Sim.prototype.myPush=function(list){
    if(!window.fetch)return;
    try{
      fetch('/api/decks',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({uma:this.full||this.uma||'',decks:list||this.myList()})}).catch(function(){});
    }catch(e){}
  };
  /* 從存檔檔拉回來：換瀏覽器／清快取／換電腦都靠這一步還原 */
  Sim.prototype.myPull=function(){
    var self=this;
    if(!window.fetch)return;
    fetch('/api/decks',{cache:'no-store'}).then(function(r){return r.json();}).then(function(j){
      if(!j||!j.ok||!j.decks)return;
      var all=self.myAll(), hit=false, u;
      for(u in j.decks){
        if(!Object.prototype.hasOwnProperty.call(j.decks,u))continue;
        _deckKeys(u).forEach(function(k){
          all[k]=JSON.parse(JSON.stringify(j.decks[u]));   /* 深拷貝，免得兩套衣裝共用同一個陣列 */
        });
        hit=true;
      }
      if(!hit)return;
      try{ localStorage.setItem(self.myKEY,JSON.stringify(all)); }catch(e){}
      [].forEach.call(document.querySelectorAll('.sim'),function(el){
        var sm=el.__sim; if(!sm)return;
        try{ sm.renderMy(); if(sm.borRankOn)sm.renderRank(); }catch(e){}
      });
    }).catch(function(){});
  };
  Sim.prototype.myFind=function(n,own,t){
    /* 同名不同卡（同一匹馬娘有多張支援卡）必須靠完整名 t 分辨，否則會抓到別張、分數對不上 */
    var i,c,own_=(typeof D!=='undefined'&&D.own)?D.own:[];
    if(own){
      for(i=0;i<own_.length;i++){ c=own_[i]; if(c.n===n&&(!t||c.t===t))return c; }
      for(i=0;i<own_.length;i++){ c=own_[i]; if(c.n===n)return c; }
    }
    var all=(typeof CLD==='function'?(CLD().all||[]):[]);
    for(i=0;i<all.length;i++){ c=all[i]; if(c.n===n&&(!t||c.t===t)&&!c.srcOwn)return c; }
    for(i=0;i<all.length;i++){ c=all[i]; if(c.n===n&&!c.srcOwn)return c; }
    for(i=0;i<all.length;i++){ c=all[i]; if(c.n===n)return c; }
    return null;
  };
  Sim.prototype.myDeck=function(dk){
    var self=this, slots=[], ok=0;
    (dk.slots||[]).forEach(function(x){
      if(!x){ slots.push(null); return; }
      var c=self.myFind(x.n,!!x.own,x.t);
      if(!c){ slots.push(null); return; }
      slots.push({c:c,cx:x.own?Math.min(4,Math.max(0,x.cx||0)):4}); ok++;
    });
    while(slots.length<6)slots.push(null);
    return {slots:slots,ok:ok};
  };
  Sim.prototype.myScore=function(dk){
    var r=this.myDeck(dk);
    if(r.ok<6)return null;
    try{ return evalDeck(r.slots,this.scene(),this.ownset).total; }catch(e){ return null; }
  };
  /* 自訂名稱浮層：沿用站內 uicf 樣式，避免原生 prompt 破壞風格 */
  Sim.prototype.myAskName=function(def,cb){
    var mask=document.createElement('div'); mask.className='uicf-mask';
    mask.innerHTML='<div class="uicf"><div class="uicf-t">存為方案</div>'
      +'<div class="uicf-m" style="padding-bottom:4px">給這套卡取個名字（最多 12 字，排行左欄就顯示這個）</div>'
      +'<div style="padding:0 16px 12px"><input class="uicf-in" maxlength="12" value="'+esc(def)+'"></div>'
      +'<div class="uicf-b"><button type="button" class="uicf-no">取消</button>'
      +'<button type="button" class="uicf-yes">存檔</button></div></div>';
    document.body.appendChild(mask);
    var inp=mask.querySelector('.uicf-in');
    setTimeout(function(){ inp.focus(); inp.select(); },30);
    function close(){ if(mask.parentNode)mask.parentNode.removeChild(mask); }
    function ok(){ var v=(inp.value||'').trim()||def; close(); cb(v.slice(0,12)); }
    mask.querySelector('.uicf-no').addEventListener('click',close);
    mask.querySelector('.uicf-yes').addEventListener('click',ok);
    mask.addEventListener('keydown',function(e){
      if(e.key==='Enter'){ e.preventDefault(); ok(); }
      else if(e.key==='Escape'){ close(); }
    });
    mask.addEventListener('click',function(e){ if(e.target===mask)close(); });
  };
  Sim.prototype.mySave=function(){
    var self=this;
    if(this.slots.filter(Boolean).length<6){ this.toast('六格都填滿才能存成方案'); return; }
    var used={}, i2=1; this.myList().forEach(function(x){ used[x.name]=1; });
    while(used['方案'+i2])i2++;
    this.myAskName('方案'+i2,function(nm){ self.mySaveDo(nm); });
  };
  Sim.prototype.mySaveDo=function(name){
    var list=this.myList(), slots=this.slots;
    var d=slots.map(function(s){ return {n:s.c.n,t:s.c.t,own:!!s.c.srcOwn,cx:(s.cx||0)}; });
    var sig=d.map(function(x){ return x.n+':'+x.cx; }).join(',');
    for(var i=0;i<list.length;i++){
      if((list[i].sig||'')===sig){ this.toast('這組已經存過了：'+(list[i].name||('方案'+(i+1)))); return; }
    }
    var nm=(name||'').trim()||('方案'+(list.length+1));
    if(list.some(function(x){ return x.name===nm; })){
      var k2=2; while(list.some(function(x){ return x.name===nm+'·'+k2; }))k2++;
      nm=nm+'·'+k2;
    }
    list.push({name:nm,slots:d,sig:sig,t:Date.now()});
    this.myStore(list);
    this.renderMy();
    this.toast('已存為「'+nm+'」：可在總分排行左欄比對分數');
  };
  Sim.prototype.myLoad=function(dk){
    var r=this.myDeck(dk);
    if(r.ok<6){ this.toast('這套有卡片已失效，先手動補滿再存一次'); }
    this.prev=this.slots.slice();
    this.slots=r.slots; this._manual=true;
    this.borLock=null;
    var blk1=this.el.querySelector('.borlock');
    if(blk1)blk1.querySelectorAll('button[data-bor]').forEach(function(x){x.classList.remove('on');});
    this.render();
    if(r.ok===6)this.toast('已載入「'+(dk.name||'方案')+'」');
  };
  Sim.prototype.myDel=function(i){
    var self=this, list=this.myList(), nm=(list[i]||{}).name||'';
    var go=function(){ list.splice(i,1); self.myStore(list); self.renderMy(); self.renderRank(); self.toast('已刪除「'+nm+'」'); };
    if(window.uiConfirm){ window.uiConfirm('刪除「'+nm+'」這套方案？',go,{title:'刪除方案'}); }
    else if(window.confirm('刪除「'+nm+'」這套方案？')){ go(); }
  };
  /* ===== 分享／導入配卡連結 =====
     整套卡直接編進網址（#deck=…），不經伺服器：換電腦、斷網、丢給別台都還在。
     每張卡用「卡名＋完整卡名」算 7 位短碼，同名的兩張支援卡也不會撞。 */
  Sim.prototype.myH32=function(str){
    var h=2166136261,i=0;
    for(;i<str.length;i++){ h^=str.charCodeAt(i); h=Math.imul(h,16777619)>>>0; }
    return h>>>0;
  };
  Sim.prototype.myCode=function(n,t){
    var x=this.myH32(String(n||'')+'|'+String(t||'')).toString(36);
    while(x.length<7)x='0'+x;
    return x;
  };
  Sim.prototype.myB64u=function(v){
    var str=String(v==null?'':v), raw='', i, b;
    if(window.TextEncoder){ b=new TextEncoder().encode(str); for(i=0;i<b.length;i++)raw+=String.fromCharCode(b[i]); }
    else raw=unescape(encodeURIComponent(str));
    return btoa(raw).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
  };
  Sim.prototype.myUnB64u=function(v){
    var x=String(v||'').replace(/-/g,'+').replace(/_/g,'/'), raw, out, i;
    while(x.length%4)x+='=';
    raw=atob(x);
    if(window.TextDecoder){ var u=new Uint8Array(raw.length); for(i=0;i<raw.length;i++)u[i]=raw.charCodeAt(i); return new TextDecoder().decode(u); }
    return decodeURIComponent(escape(raw));
  };
  /* 一套方案 → 一段可貼的文字（不含網址前綴，複製時再拼） */
  Sim.prototype.myPack=function(dk){
    var sc=this.scene(), self=this;
    var cards=(dk.slots||[]).map(function(x){
      if(!x||!x.n)return '-';
      return self.myCode(x.n,x.t)+'.'+(x.cx||0)+'.'+(x.own?1:0);
    }).join('~');
    return '2.'+this.myB64u(this.full||this.uma||'')+'.'+this.myB64u(this.uma||'')+'.'
      +this.myB64u(dk.name||'')+'.'
      +sc.did+'!'+this.myB64u(sc.style)+'!'+sc.gid+'.'+cards;
  };
  /* 貼上的文字 → 解析結果；網址、純代碼都吃 */
  Sim.prototype.myUnpack=function(txt){
    var str=String(txt||'').trim();
    if(!str)return null;
    var m=str.match(/[#?&]deck=([^\s&#]+)/), pay=m?m[1]:str;
    if(pay.slice(0,5)==='UMA1-')pay=pay.slice(5);
    var p=pay.split('.');
    if(p.length<5)return null;
    var ver=p[0];
    if(ver!=='1'&&ver!=='2')return null;
    var off=(ver==='2')?5:4;
    var arr=p.slice(off).join('.').split('~'), cards=[], i, x, q;
    for(i=0;i<arr.length;i++){
      x=arr[i];
      if(!x||x==='-'){ cards.push(null); continue; }
      q=x.split('.');
      if(!q[0])return null;
      cards.push({code:q[0],cx:parseInt(q[1],10)||0,own:q[2]==='1'});
    }
    if(cards.length!==6)return null;
    var uma='', full='', nm='', sc;
    try{
      if(ver==='2'){ full=this.myUnB64u(p[1]); uma=this.myUnB64u(p[2]); nm=this.myUnB64u(p[3]); sc=String(p[4]||'').split('!'); }
      else { uma=this.myUnB64u(p[1]); nm=this.myUnB64u(p[2]); sc=String(p[3]||'').split('!'); }
    }catch(e){ return null; }
    return {ver:ver,uma:uma,full:full,name:nm,did:parseInt(sc[0],10)||3,
            style:this.myUnB64u(sc[1]||''),gid:parseInt(sc[2],10)||0,cards:cards};
  };
  /* 短碼對照表：own＝自有卡；all＝總庫（含自有卡的滿凸借卡版本，CLD().all 本身就是全池）
     Q139：自有卡不可塞進 all，否則分享碼裡 own=0 的滿凸借卡會還原成自有低凸卡 */
  Sim.prototype.myCodeSets=function(){
    if(window.__CKSETS)return window.__CKSETS;
    var self=this, own={}, all={};
    function put(t,c){ if(!c||!c.n)return; var k=self.myCode(c.n,c.t); if(!t[k])t[k]=c; }
    (D.own||[]).forEach(function(c){ put(own,c); });
    ((CLD().all)||[]).forEach(function(c){ if(!c.srcOwn)put(all,c); });
    window.__CKSETS={own:own,all:all};
    return window.__CKSETS;
  };
  /* 對照回六格；同時算出缺哪幾張（防呆用） */
  Sim.prototype.myPlan=function(pk){
    var sets=this.myCodeSets(), slots=[], missOwn=[], missB=[], nOwn=0, i, x, c;
    for(i=0;i<6;i++){
      x=pk.cards[i];
      if(!x){ slots.push(null); continue; }
      /* 舊版 v1 碼沒帶 own 旗標：沿用舊規則（自有優先） */
      if(x.own||(pk.ver==='1'&&!!sets.own[x.code])){
        nOwn++;
        c=sets.own[x.code]||null;
        if(!c){ missOwn.push((sets.all[x.code]||{}).t||('#'+x.code)); slots.push(null); continue; }
        slots.push({c:c,cx:Math.min(4,Math.max(0,x.cx))});
      }else{
        c=sets.all[x.code]||null;
        if(!c){ missB.push('#'+x.code); slots.push(null); continue; }
        slots.push({c:c,cx:4});
      }
    }
    return {slots:slots,missOwn:missOwn,missB:missB,nOwn:nOwn};
  };
  /* 舊資料是按角色名存的；一個角色可能有兩套衣裝，展開成兩個鍵（深拷貝，免得以後互相改到） */
  function _deckKeys(k){
    var out=[], els=document.querySelectorAll('.sim'), i, sm;
    if(String(k).indexOf('[')>=0)return [k];
    for(i=0;i<els.length;i++){
      sm=els[i].__sim;
      if(sm&&sm.uma===k&&out.indexOf(sm.full||k)<0)out.push(sm.full||k);
    }
    return out.length?out:[k];
  }
  Sim.prototype.mySimByFull=function(f){
    if(!f)return null;
    var els=document.querySelectorAll('.sim'), i, sm;
    for(i=0;i<els.length;i++){ sm=els[i].__sim; if(sm&&(sm.full||sm.uma)===f)return sm; }
    return null;
  };
  Sim.prototype.mySimByUma=function(u){
    if(!u)return null;
    var els=document.querySelectorAll('.sim'), i, sm;
    for(i=0;i<els.length;i++){ sm=els[i].__sim; if(sm&&sm.uma===u)return sm; }
    return null;
  };
  Sim.prototype.mySetScene=function(did,style,gid){
    if(this.dsel&&did)this.dsel.value=String(did);
    if(this.ssel&&style){
      var o=this.ssel.options, i;
      for(i=0;i<o.length;i++){ if(o[i].value===style){ this.ssel.value=style; break; } }
    }
    if(this.gsel&&gid!=null)this.gsel.value=String(gid);
  };
  /* 站內浮層外殼：body 是 HTML，btns=[{v,t,k}]，回傳 mask */
  Sim.prototype.myDlg=function(title,body,btns){
    var mask=document.createElement('div'); mask.className='uicf-mask';
    var b='';
    btns.forEach(function(x){ b+='<button type="button" class="'+(x.k||'uicf-no')+'" data-b="'+x.v+'">'+x.t+'</button>'; });
    mask.innerHTML='<div class="uicf"><div class="uicf-t">'+title+'</div>'
      +'<div class="uicf-m mydlg">'+body+'</div><div class="uicf-b">'+b+'</div></div>';
    document.body.appendChild(mask);
    return mask;
  };
  function myClose(mask){ if(mask&&mask.parentNode)mask.parentNode.removeChild(mask); }
  function myCopy(textarea){
    try{
      if(navigator.clipboard&&navigator.clipboard.writeText){
        navigator.clipboard.writeText(textarea.value); return true;
      }
    }catch(e){}
    try{ textarea.focus(); textarea.select(); return document.execCommand('copy'); }
    catch(e2){ return false; }
  }
  /* 分享：選一套 → 給連結與代碼 */
  Sim.prototype.myShare=function(){
    var self=this, list=this.myList();
    if(!list.length){ this.toast('先存一套方案，才能分享'); return; }
    var h='', i, v;
    for(i=0;i<list.length;i++){
      v=this.myScore(list[i]);
      h+='<label class="op'+(i===0?' on':'')+'" data-i="'+i+'">'
        +'<input type="radio" name="myshr" value="'+i+'"'+(i===0?' checked':'')+'>'
        +'<b>'+esc(list[i].name||('方案'+(i+1)))+'</b><i>'+(v==null?'—':fmt(v))+'</i></label>';
    }
    var mask=this.myDlg('分享配卡連結',
      '<div class="myhint">選一套，生成自帶資料的連結——對方貼進「導入配卡連結」就能還原這六張，不用伺服器。</div>'
      +'<div class="mysel">'+h+'</div>',
      [{v:'no',t:'取消',k:'uicf-no'},{v:'go',t:'生成連結',k:'uicf-yes'}]);
    var sel=mask.querySelector('.mysel');
    sel.addEventListener('change',function(){
      [].forEach.call(sel.querySelectorAll('.op'),function(o){
        var r=o.querySelector('input');
        o.classList.toggle('on',!!(r&&r.checked));
      });
    });
    mask.querySelector('[data-b="no"]').addEventListener('click',function(){ myClose(mask); });
    mask.querySelector('[data-b="go"]').addEventListener('click',function(){
      var r=sel.querySelector('input:checked');
      var dk=list[parseInt(r?r.value:'0',10)]||list[0];
      var pay=self.myPack(dk);
      var link=location.href.split('#')[0]+'#deck='+pay;
      var code='UMA1-'+pay;
      var body=mask.querySelector('.mydlg');
      body.innerHTML='<div class="myhint">這台點開＝直接問你要不要導入；發給別人請複製<b>代碼</b>那行，讓他粘進「導入配卡連結」。</div>'
        +'<div class="myhint" style="margin-bottom:3px">連結（'+link.length+' 字）</div>'
        +'<textarea class="myshare-in" readonly></textarea>'
        +'<div class="myhint" style="margin:7px 0 3px">代碼</div>'
        +'<textarea class="myshare-in" readonly></textarea>'
        +'<div class="myok" hidden></div>';
      var ta=body.querySelectorAll('.myshare-in');
      ta[0].value=link; ta[1].value=code;
      var btns=mask.querySelector('.uicf-b');
      btns.innerHTML='<button type="button" class="uicf-no" data-b="cl">複製連結</button>'
        +'<button type="button" class="uicf-no" data-b="cc">複製代碼</button>'
        +'<button type="button" class="uicf-yes" data-b="no">完成</button>';
      var ok=body.querySelector('.myok');
      btns.querySelector('[data-b="cl"]').addEventListener('click',function(){
        ok.hidden=false; ok.textContent=myCopy(ta[0])?'連結已複製':'這台不讓自動複製，請手動全選';
      });
      btns.querySelector('[data-b="cc"]').addEventListener('click',function(){
        ok.hidden=false; ok.textContent=myCopy(ta[1])?'代碼已複製':'這台不讓自動複製，請手動全選';
      });
      btns.querySelector('[data-b="no"]').addEventListener('click',function(){ myClose(mask); });
    });
  };
  /* 導入：貼上 → 解析 → 防呆 → 確認 → 存進連結那隻馬娘名下 */
  Sim.prototype.myImport=function(pre){
    var self=this;
    var mask=this.myDlg('導入配卡連結',
      '<div class="myhint">把別人分享的連結或代碼整段貼進來。</div>'
      +'<textarea class="myimp-in" placeholder="http://127.0.0.1:8472/…html#deck=…　或　UMA1-…"></textarea>'
      +'<div class="myerr" hidden></div>',
      [{v:'no',t:'取消',k:'uicf-no'},{v:'go',t:'讀取',k:'uicf-yes'}]);
    var ta=mask.querySelector('.myimp-in'), err=mask.querySelector('.myerr');
    if(pre)ta.value=String(pre);
    setTimeout(function(){ try{ ta.focus(); }catch(e){} },40);
    mask.querySelector('[data-b="no"]').addEventListener('click',function(){ myClose(mask); });
    mask.querySelector('[data-b="go"]').addEventListener('click',function(){
      var pk=self.myUnpack(ta.value);
      if(!pk){ err.hidden=false; err.textContent='這不是配卡連結：格式對不上，或貼的時候被截斷了'; return; }
      self.myImportCheck(mask,pk);
    });
    mask.addEventListener('keydown',function(e){ if(e.key==='Escape')myClose(mask); });
    /* 直接點分享連結進來的：已經有內容就直接跳到「要導入嗎」，不用再按一次讀取 */
    if(pre){
      var pk0=self.myUnpack(pre);
      if(pk0)setTimeout(function(){ try{ self.myImportCheck(mask,pk0); }catch(e){} },120);
    }
  };
  Sim.prototype.myImportCheck=function(mask,pk){
    var self=this, tgt=this.mySimByFull(pk.full)||this.mySimByUma(pk.uma);
    var body=mask.querySelector('.mydlg'), btns=mask.querySelector('.uicf-b');
    if(!tgt){
      body.innerHTML='<div class="myerr">這台機器的庫裡沒有「'+esc(pk.uma||'?')+'」這隻馬娘，導入不了。'
        +'<br>可能對方用的是別版本，或這匹還沒收錄。</div>';
      btns.innerHTML='<button type="button" class="uicf-yes" data-b="no">知道了</button>';
      btns.querySelector('[data-b="no"]').addEventListener('click',function(){ myClose(mask); });
      return;
    }
    var res=tgt.myPlan(pk);
    var need=(res.nOwn>=2)?2:1;
    var cells='', i, s0, missMap={};
    res.missOwn.forEach(function(x){ missMap[x]=1; });
    for(i=0;i<6;i++){
      s0=res.slots[i];
      if(s0) cells+='<span'+(s0.c.srcOwn?'':' class="lend"')+'>'+esc(s0.c.g||'')+'・'+esc(s0.c.n)+'</span>';
      else cells+='<span class="miss">空（缺卡）</span>';
    }
    var lead='<div class="myhint">來自 <b>'+esc(tgt.full||pk.uma)+'</b> 的 <b>'+esc(pk.name||'未命名方案')+'</b>'
      +'（'+esc(DTG[pk.did]||('距離'+pk.did))+'・'+esc(pk.style||'?')+'・'+esc(GRD[pk.gid]||'全部')+'）</div>'
      +'<div class="myslots">'+cells+'</div>';
    if(res.missOwn.length>=need){
      body.innerHTML=lead+'<div class="myerr">這套有 '+res.missOwn.length+' 張自有卡你這邊沒有：'
        +esc(res.missOwn.join('、'))+'。<br>缺 '+need+' 張以上多半是卡池對不上，硬導入只會缺格、分數算不出來，先不存。</div>';
      btns.innerHTML='<button type="button" class="uicf-yes" data-b="no">知道了</button>';
      btns.querySelector('[data-b="no"]').addEventListener('click',function(){ myClose(mask); });
      return;
    }
    var warn='';
    if(res.missOwn.length) warn+='<div class="myerr">缺 1 張自有卡（'+esc(res.missOwn.join('、'))+'）：導入後那格會空著，記得手動補。</div>';
    if(res.missB.length) warn+='<div class="myerr">另有 '+res.missB.length+' 張借卡位在總庫找不到，同樣會空著。</div>';
    body.innerHTML=lead+warn+'<div class="myhint" style="margin-top:8px">'
      +'<label><input type="checkbox" class="mycut" checked> 同時切到這套的場景（分數才對得上）</label></div>';
    btns.innerHTML='<button type="button" class="uicf-no" data-b="no">取消</button>'
      +'<button type="button" class="uicf-yes" data-b="ok">存進「'+esc(tgt.full||tgt.uma)+'」</button>';
    btns.querySelector('[data-b="no"]').addEventListener('click',function(){ myClose(mask); });
    btns.querySelector('[data-b="ok"]').addEventListener('click',function(){
      var cut=body.querySelector('.mycut');
      tgt.myImportStore(pk,res,!!(cut&&cut.checked));
      myClose(mask);
    });
  };
  Sim.prototype.myImportStore=function(pk,res,cutScene){
    var tgt=this, list=tgt.myList().slice(), base=(pk.name||'分享方案').slice(0,12), nm=base, k2=2;
    while(list.some(function(x){ return x.name===nm; })){ nm=base+'·'+k2; k2++; }
    var slots=res.slots.map(function(s){ return s?{n:s.c.n,t:s.c.t,own:!!s.c.srcOwn,cx:(s.cx||0)}:null; });
    var sig=slots.map(function(x){ return x?(x.n+':'+x.cx):'-'; }).join(',');
    if(list.some(function(x){ return x.sig===sig; })){ tgt.toast('這套已經存過了'); return; }
    list.push({name:nm,slots:slots,sig:sig,t:Date.now()});
    tgt.myStore(list); tgt.renderMy();
    if(tgt.borRankOn)tgt.renderRank();
    if(cutScene){
      tgt.mySetScene(pk.did,pk.style,pk.gid);
      tgt.render(); if(tgt.borRankOn)tgt.renderRank();
    }
    tgt.toast('已導入「'+nm+'」到 '+(tgt.full||tgt.uma)+' 的自訂方案');
  };
  /* 常駐那一行：抬頭＋方案 chips＋三顆鈕；沒方案也留一行 */
  Sim.prototype.renderMy=function(){
    var box=this.myBox; if(!box)return;
    var self=this, list=this.myList(), h='<em>自訂方案</em>';
    if(!list.length){
      h+='<span class="myempty">還沒有方案：六格填滿後按「存為方案」</span>';
    }else{
      list.forEach(function(dk,i){
        var v=self.myScore(dk);
        h+='<span class="mychip'+(v==null?' bad':'')+'" data-md="'+i+'" title="'
          +(v==null?'有卡片失效，載入後請補滿':'點此載入這套；數字＝當前場景分數')+'">'
          +'<b>'+esc(dk.name||('方案'+(i+1)))+'</b><i>'+(v==null?'—':fmt(v))+'</i></span>'
          +'<span class="mydel" data-mdd="'+i+'" title="刪除這套">×</span>';
      });
    }
    h+='<span class="mybtns">'
      +'<button type="button" class="myb sav" data-act="mysave" title="把現在這六張存成一套">存為方案</button>'
      +'<button type="button" class="myb shr" data-act="share" title="選一套已存方案，生成可複製的連結">分享配卡連結</button>'
      +'<button type="button" class="myb imp" data-act="import" title="貼上別人分享的連結，存成方案">導入配卡連結</button>'
      +'</span>';
    box.innerHTML=h;
  };
  Sim.prototype.myRankHTML=function(){
    var self=this, list=this.myList();
    if(!list.length)return '';
    var items=[];
    list.forEach(function(dk,i){
      var v=self.myScore(dk);
      if(v!=null)items.push({name:dk.name||('方案'+(i+1)),v:v,i:i});
    });
    if(!items.length)return '';
    items.sort(function(a,b){return b.v-a.v;});
    var best=items[0].v;
    var h='<div class="mygrp"><div class="myghd"><b>我的方案</b>'
      +'<span>'+items.length+' 套・分數按當前場景現算・點一行載入</span></div>';
    items.forEach(function(o){
      h+='<div class="myrow" data-my="'+o.i+'" title="點此載入「'+esc(o.name)+'」">'
        +'<b>'+esc(o.name)+'</b><i>'+fmt(o.v)+'</i>'
        +'<em>'+(o.v===best?'最高':'−'+fmt(best-o.v))+'</em></div>';
    });
    return h+'</div>';
  };
  Sim.prototype.bindMyRank=function(box){
    var self=this;
    [].forEach.call(box.querySelectorAll('.myrow'),function(r){
      r.addEventListener('click',function(){
        var dk=self.myList()[parseInt(r.getAttribute('data-my'),10)];
        if(dk)self.myLoad(dk);
      });
    });
  };
  Sim.prototype.render=function(){
    var sc=this.scene(),self=this;
    var box=this.el.querySelector('.simslots');
    var sig=this.slots.map(function(s){return s?(s.c.n+'|'+s.c.t+'|'+(s.cx||0)):'-';}).join(',');
    var r=evalDeck(this.slots,sc,this.ownset);
    var dl=null, scKey=sc.did+'/'+sc.style+'/'+sc.gid;
    if(this._lockMe){
      /* 載入方案：一律與載入前那組比（跨距離／腳質也比，因為那是「上一版配卡組」的分數） */
      if(this._baseLock>0)dl=r.total-this._baseLock;
    }else if(this._cfgShow){
      /* 卡型調整後（停手 0.5 秒）才算一次：跟「開始調之前那組」比 */
      if(this._cfgBase>0)dl=r.total-this._cfgBase;
      this._cfgShow=false;
    }else if(this._sig!=null&&this._lastTotal>0&&this._lastSc===scKey&&this._sig!==sig
             &&!this._cfgPending){
      dl=r.total-this._lastTotal;
    }
    this._sig=sig; this._lastTotal=r.total; this._lastSc=scKey;
    if(this.typebar){
      var cnt=this.compCounts();
      var totalN=0; TORDER.forEach(function(k){totalN+=cnt[k];});
      var bar='<span class="cfgnm">卡型 <b>'+shortOf(cnt)+'</b><em>'+totalN+'/6</em></span>';
      TORDER.forEach(function(k){
        var maxN=(k==='友人團體'?1:6);
        bar+='<span class="cfgw"><i>'+k+'</i>'+
          '<button class="cfgm" data-k="'+k+'" data-d="-1" title="減一張"'+(cnt[k]<=0?' disabled':'')+'>−</button>'+
          '<b>'+cnt[k]+'</b>'+
          '<button class="cfgm" data-k="'+k+'" data-d="1" title="加一張"'+(cnt[k]>=maxN?' disabled':'')+'>＋</button></span>';
      });
      bar+='<button type="button" class="cfgclr" title="清空卡型點數，重新分配 6 點">清空點數</button>';
      this.typebar.innerHTML=bar;
    }
    var top=this.el.querySelector('.simtop');
    if(top){
      var DMAP={'短距離':'short','一哩':'mile','中距離':'mid','長距離':'long'};
      var dk='mid', sels=this.el.querySelectorAll('select');
      for(var _si=0;_si<sels.length;_si++){
        var _op=sels[_si].options[sels[_si].selectedIndex];
        if(_op&&DMAP[_op.text]){ dk=DMAP[_op.text]; break; }
      }
      var ach=null;
      if(this.slots.some(function(x){return !!x;})){ try{ ach=achieve(this.slots,sc); }catch(e){ ach=null; } }
      top.innerHTML=scoreHTML(r,dl,dk,ach);
      this._dk=dk;
      var _tb=top.querySelector('.tier');
      if(_tb){
        if(this._tk && this._tk!==_tb.textContent) _tb.className+=' pulse';
        this._tk=_tb.textContent;
      }else{ this._tk=''; }
    }
    box.innerHTML=this.slots.map(function(sl,i){return slotHTML(i,sl,self.TMPL,sc,self.prev[i]);}).join('');
    this.el.querySelector('.simsum').innerHTML=aggHTML(this.slots,sc,this.ownset,sc.copy);
    var bb=this.el.querySelector('.simbb');
    if(bb)bb.innerHTML=this.borrowHTML();
    var kb=this.el.querySelector('.simskill');
    if(kb){ try{ kb.innerHTML=this.skillRankHTML(); }catch(e){ kb.innerHTML=''; } }
    if(bb){
      [].forEach.call(bb.querySelectorAll('.dbc[data-r]'),function(row){
        row.classList.add('bclick');
        row.title='點此把第 '+(parseInt(row.dataset.i,10)+1)+' 格換成這張（滿破）';
        row.addEventListener('click',function(e){
          if(e.target.closest('.skl'))return;      /* 點技能名只開說明 */
          var o=(self._bbrows||[])[parseInt(row.dataset.r,10)];
          if(!o)return;
          /* 六色方案：整組替換（只能有一個借卡位），不是單格換卡 */
          if(o.deck){
            self.prev=self.slots.slice(); self.slots=o.deck.slice();
            self._cfgBase=0; self._manual=true; self.render();
            self.toast('已換成六色方案：第 '+(o.s+1)+' 位借 '+o.c.t+'（'+o.c.g+'）');
            return;
          }
          var i=o.s;
          self.prev[i]=self.slots[i];
          self.slots[i]={c:o.c,cx:4};
          self._cfgBase=0; self._manual=true;
          self.render();
          self.toast('第 '+(i+1)+' 格已換上 '+o.c.t+'（滿破）');
        });
      });
    }
    [].forEach.call(box.querySelectorAll('.simslot'),function(t){
      var i=parseInt(t.dataset.i,10);
      t.addEventListener('click',function(e){
        if(e.target.closest('.ssx')){self.prev[i]=self.slots[i];self.slots[i]=null;self._manual=true;self.render();return;}
        if(e.target.closest('.ssu')){self.undo(i);return;}
        if(e.target.closest('.cxsel'))return;
        if(e.target.closest('.skl'))return;   /* 點技能名＝看說明，不開選卡 */
        self.openPicker(i);
      });
    });
    [].forEach.call(box.querySelectorAll('.cxsel'),function(s){
      var i=parseInt(s.closest('.simslot').dataset.i,10);
      s.addEventListener('change',function(){ if(self.slots[i]){self.slots[i].cx=parseInt(s.value,10);self._manual=true;self.render();} });
      s.addEventListener('click',function(e){e.stopPropagation();});
    });
    try{ this.renderMy(); }catch(e){}
    if(this.borRankOn||this._dirVisible){
      clearTimeout(this._rkT);
      var _rk=this.borRankOn;
      this._rkT=setTimeout(function(){
        if(_rk&&self.borRankOn)self.renderRank();
        if(self._dirVisible)_dirPush(self);
      },_rk?140:300);
    }
  };
  Sim.prototype.toast=function(msg){
    if(this._quiet)return;
    if(window.UI&&UI.toast){UI.toast(msg,1600);return;}
    var t=this.el.querySelector('.simtoast')||document.querySelector('.simtoast');
    if(!t)return; t.textContent=msg; t.style.display='block';
    clearTimeout(window.__stt); window.__stt=setTimeout(function(){t.style.display='none';},1600);
  };
  Sim.prototype.undo=function(i){
    var p=this.prev[i]; if(!p)return;
    this.prev[i]=this.slots[i]; this.slots[i]=p; this.render();
    this._manual=true;
  };
  Sim.prototype.setSlot=function(i,val){
    this.prev[i]=this.slots[i]; this.slots[i]=val; this.render();
    this._manual=true;
  };
  Sim.prototype.load=function(deck){
    var self=this;
    /* 載入方案＝換一整組配卡：基準鎖在「載入前畫面上那組」的分數，中途不因換距離／腳質而漂移 */
    this._baseLock=this._lastTotal||0;
    this._lockMe=true;
    this._cfgBase=0;
    for(var k=0;k<this.slots.length;k++){this.prev[k]=this.slots[k];}
    if(deck.t&&deck.t.length===6)this.TMPL=deck.t.slice();
    if(deck.d)this.dsel.value=String(deck.d);
    if(deck.s)this.ssel.value=deck.s;
    this.slots=this.TMPL.map(function(){return null;});
    (deck.own||[]).forEach(function(k,i){
      if(!k)return;
      var c=OWNK[k[0]+'|'+k[1]]; if(c&&i<self.slots.length)self.slots[i]={c:c,cx:c.cx||0};
    });
    if(deck.b){
      var bp=deck.b[2]||'', card=null;
      (CLD().all||[]).forEach(function(c){if(c.n===deck.b[0]&&c.t===deck.b[1])card=c;});
      if(card){
        var put=-1;
        /* 先按「被替換的那張卡」定位（與六卡版塊的建議換借卡一致） */
        if(deck.b[3]){
          for(var i0=0;i0<self.slots.length;i0++){
            if(self.slots[i0]&&self.slots[i0].c.n===deck.b[3]&&self.slots[i0].c.t===deck.b[4]){put=i0;break;}
          }
        }
        if(put<0){ for(var i=0;i<self.slots.length;i++){ if(self.TMPL[i]===bp){ put=i; break; } } }
        if(put<0)put=self.slots.length-1;
        self.slots[put]={c:card,cx:4};
      }
    }
    this.render();
    this._lockMe=false;
    this._manual=false;
  };
  Sim.prototype.usedKeys=function(skip){
    var s=this.slots,out={};
    s.forEach(function(sl,i){if(sl&&i!==skip)out[sl.c.n]=1;});
    return out;
  };
  Sim.prototype.openPicker=function(slotIdx){
    PICKER.open(this,slotIdx);
  };

  /* ---------- 卡型（張數即時調整） ---------- */
  var TORDER=['速度','持久力','力量','意志力','智力','友人團體'];
  function tmplCounts(t){
    var o={}; TORDER.forEach(function(k){o[k]=0;});
    (t||[]).forEach(function(k){ if(o[k]!=null)o[k]++; });
    return o;
  }
  /* 依張數給短名（卡型列與實際卡組共用） */
  function shortOf(c){
    var one=function(ex){return TORDER.every(function(k){return k===ex||c[k]<=1;});};
    if(TORDER.every(function(k){return c[k]===1;}))return '六色';
    if(c['速度']>=2&&one('速度'))return (c['速度']===2?'雙速':(c['速度']===3?'三速':c['速度']+'速'));
    if(c['智力']>=2&&one('智力'))return (c['智力']===2?'雙智':c['智力']+'智');
    if(c['力量']>=2&&one('力量'))return (c['力量']===2?'雙力':c['力量']+'力');
    if(c['持久力']>=2&&one('持久力'))return (c['持久力']===2?'雙持久':c['持久力']+'持久');
    if(c['意志力']>=2&&one('意志力'))return (c['意志力']===2?'雙意志':c['意志力']+'意志');
    return '自訂';
  }
  /* ---------- 選卡彈窗 ---------- */
  var PICKER=(function(){
    var box=document.getElementById('simpick');
    if(!box)return {open:function(){}};
    var q=box.querySelector('.spq');
    var skList=box.querySelector('.spsuglist');
    var resBox=box.querySelector('.spresults'), cnt=box.querySelector('.spcount');
    var who=box.querySelector('.spwho'), chipsBox=box.querySelector('.spchips');
    var sortSel=box.querySelector('.spsort');
    var prevBtn=box.querySelector('.sprev');
    var st={type:'',rar:'',dist:[],style:[],cx:[],cats:[],own:true,q:'',skills:[],sort:'score'};
    var sim=null, idx=0;

    function btn(k,v,on){[].forEach.call(box.querySelectorAll('.sfb[data-k="'+k+'"]'),function(b){
      if(b.dataset.v===v)b.classList.toggle('on',on);});}
    function pool(){ return st.own?D.own:CLD().all; }
    function qTokens(s){return String(s||'').split(/[\s\u3000]+/).filter(function(x){return !!x;});}
    function bof(c){   /* 自有取實際凸數對應等級面板；總庫取滿破面板（與 val() 一致） */
      if(c.srcOwn){ try{ return bonusAt({c:c,cx:c.cx||0})||c.b||{}; }catch(e){ return c.b||{}; } }
      var b={};for(var k in (c.bl||{})){if(c.bl[k][4])b[k]=c.bl[k][4];}
      return b;
    }
    function hitTok(c,qq){
      if(!qq)return true;
      if(fz(hay(c),qq))return true;          /* 卡名／馬娘名／技能名 */
      var bb=bof(c);
      for(var i=0;i<AGLB.length;i++){var k=AGLB[i][0];
        if((bb[k]||0)>0&&fz(nrm(k),qq))return true;}   /* 加成欄位名 */
      return false;
    }
    function hitBonusHTML(c){
      var toks=qTokens(st.q); if(!toks.length)return '';
      var bb=bof(c),out=[];
      AGLB.forEach(function(p){var k=p[0],v=bb[k]||0; if(!v)return;
        for(var i=0;i<toks.length;i++){var qq=nrm(toks[i]);
          if(qq&&fz(nrm(k),qq)){out.push('<b>'+p[1]+'</b> '+(k==='靈感Lv'?('Lv'+fmt(v)):(fmt(v)+(AGPCT[k]?'%':''))));break;}}});
      return out.length?('<div class="srhit">'+out.join('　')+'</div>'):'';
    }
    function passes(c){
      if(sim&&sim.uma&&c.n===sim.uma)return false;   /* 與育成馬娘同名的支援卡無法編入 */
      if(st.type&&c.g!==st.type)return false;
      if(st.rar&&c.r!==st.rar)return false;
      /* 選卡浮層是「定位」用途：多詞維持嚴格 AND，不做 0 條放寬 */
      if(st.q){var tk=qTokens(st.q);for(var qi=0;qi<tk.length;qi++){if(!hitTok(c,nrm(tk[qi])))return false;}}
      if(st.dist.length&&st.dist.indexOf(c.tgd||'通用')<0)return false;
      if(st.style.length&&st.style.indexOf((c.tg||[])[1]||'通用')<0)return false;
      if(st.cx.length){var cx=String(c.srcOwn?(c.cx||0):4);if(st.cx.indexOf(cx)<0)return false;}
      if(st.cats.length){var cm={};(c.sk||[]).forEach(function(s){cm[s[1]]=1;});
        for(var ci=0;ci<st.cats.length;ci++){if(!cm[parseInt(st.cats[ci],10)])return false;}}
      if(st.skills.length){var names=(c.sk||[]).map(function(s){return s[0];});
        for(var i=0;i<st.skills.length;i++){if(names.indexOf(st.skills[i])<0)return false;}}
      return true;
    }
    function val(c){
      var b,cxs;
      if(!c.srcOwn){ var tmp={},i=4;for(var k in (c.bl||{})){if(c.bl[k][i])tmp[k]=c.bl[k][i];}
        b=tmp;cxs=4; }
      else { b=bof(c); cxs=c.cx||0; }
      var raw=pscore(b),eff=null,dt=null;
      if(sim){
        var sc0=sim.scene();
        try{eff=slotPanel({c:c,cx:cxs},sc0);}catch(e){eff=null;}
        try{
          var base=evalDeck(sim.slots,sc0,sim.ownset).total;
          var d2=sim.slots.slice(); d2[idx]={c:c,cx:cxs};
          dt=evalDeck(d2,sc0,sim.ownset).total-base;
        }catch(e){dt=null;}
      }
      return {score:raw,raw:raw,eff:(eff==null?raw:eff),delta:dt,b:b};
    }
    function rowHTML(c){
      var v=val(c),b=v.b;
      var tg=(c.tg||['通用','通用']);
      var tgd=(c.tgd||'通用')+'·'+(tg[1]||'通用');
      /* 適配標記：距離／腳質不吃通用時標出，讓「為什麼分低」看得見 */
      var sc2=sim?sim.scene():null, fit=[];
      if(sc2){
        if(tg[0]!=='通用'&&tg[0]!==DTG[sc2.did])fit.push('距離✗');
        if(tg[1]!=='通用'&&tg[1]!==sc2.style)fit.push('腳質✗');
        if(fit.length)fit=['<span class="srmis">'+fit.join(' ')+'</span>'].concat(fit);else fit=['<span class="srok">適配✓</span>'];
      }
      var fitHTML=fit.length?fit[0]:'';
      var chips=(c.sk||[]).slice(0,5).map(function(s){return '<span class="skl '+CATC[s[1]]+(s[2]?' gold':'')+'"'+icAttr(s[0])+' data-t="'+(CATN[s[1]]||'')+'" data-desc="'+esc(skd()[s[0]]||'')+'">'+esc(s[0])+'</span>';}).join('');
      var num=(b['訓練效果']?('訓練'+fmt(b['訓練效果'])+'% '):'')+(b['友情']?('友'+fmt(b['友情'])+'% '):'')+
              (b['幹勁']?('幹'+fmt(b['幹勁'])+'% '):'')+(b['擅長率']?('擅'+fmt(b['擅長率'])):'');
      var cx=c.srcOwn?('凸'+(c.cx||0)+'·Lv'+effLv(c)):('總庫・借（滿凸）Lv'+(c.mx||50));
      var ATR={'速度':'a-spd','持久力':'a-sta','力量':'a-pow','意志力':'a-gut','智力':'a-wit',
               '友人團體':'a-fr','友人':'a-fr','團體':'a-fr'};
      var acls=ATR[c.g]||'a-x';
      var rcls=({'SSR':'r-ssr','SR':'r-sr'})[c.r]||'';
      return '<div class="srow" data-n="'+esc(c.n)+'" data-t="'+esc(c.t)+'">'+
        coverHTML(c,'sm')+
        '<div class="srmain"><span class="srn">'+esc(c.t)+'</span><span class="sru">'+esc(c.n)+'</span>'+
        '<div class="srtags"><span class="'+acls+'">'+esc(c.g||'')+'</span>'+
        '<span class="'+rcls+'">'+esc(c.r||'')+'</span><span>'+esc(tgd)+'</span><span>'+esc(cx)+'</span>'+
        (c.srcOwn?('<span style="color:#7ee2a8;border-color:#3f6b4d">自有</span>'+
          ((c.kc>=0)?('<span class="'+((c.cx||0)>=c.kc?'keycx':'kcxdim')+'">★ 關鍵凸 '+c.kc+
            ((c.cx||0)>=c.kc?'·已達':'·未達')+'</span>'):'')):
          ('<span class="keycx">★ 關鍵凸 '+c.kc+'</span>'))+'</div>'+
        '<div class="srsk">'+chips+'</div>'+fitHTML+hitBonusHTML(c)+'</div>'+
        '<div class="srnum">'+(v.delta==null?'<b>'+fmt(v.eff)+'</b>':'<b class="'+(v.delta>=0?'dtp':'dtn')+'">'+(v.delta>=0?'+':'')+fmt(v.delta)+'</b><span class="dthd">整組總分</span>')+
        gradeTag(v.raw,scenGradeOf(c,sc2?sc2.copy:''))+
        '<span>實效 '+fmt(v.eff)+'</span><span>面板 '+fmt(v.raw)+'</span><span>'+num+'</span></div></div>';
    }
    function render(){
      var arr=pool().filter(passes);
      var sc=sim?sim.scene():{did:3,style:'前列',sid:2};
      var V={}; arr.forEach(function(c){V[c.n+'|'+c.t]=val(c);});
      if(st.sort==='name')arr.sort(function(a,b){return (a.n+a.t).localeCompare(b.n+b.t,'zh-Hant');});
      else arr.sort(function(a,b){
        var A=V[a.n+'|'+a.t],B=V[b.n+'|'+b.t],f=(st.sort==='score')?null:st.sort;
        if(f){var ka=({'tr':'訓練效果','fr':'友情','yk':'幹勁','sp':'擅長率'})[f];return (B.b[ka]||0)-(A.b[ka]||0);}
        if(A.delta!=null&&B.delta!=null)return B.delta-A.delta;
        return B.eff-A.eff;});
      var cap=arr.slice(0,90).map(rowHTML).join('');
      resBox.innerHTML=cap||'<div class="srtags" style="padding:20px;color:#7b8798">沒有符合條件的卡，放寬篩選看看。</div>';
      cnt.textContent='符合 '+arr.length+' 張'+(arr.length>90?'（前 90）':'');
      [].forEach.call(resBox.querySelectorAll('.srow'),function(r){
        r.addEventListener('click',function(){ pick(r.dataset.n,r.dataset.t); });
      });
    }
    function pick(n,t){
      if(!sim)return;
      var c=null;
      (st.own?D.own:CLD().all).forEach(function(x){if(x.n===n&&x.t===t)c=x;});
      if(!c){sim.toast('找不到這張卡，請重新整理頁面再試');return;}
      /* Q139：同卡已在卡組（含自有低凸）時，提示目前選了哪張／哪格，不覆蓋不跳轉 */
      var hitI=-1;
      (sim.slots||[]).forEach(function(s,i){ if(s&&s.c&&s.c.n===n&&s.c.t===t)hitI=i; });
      if(hitI>=0){
        var hitS=sim.slots[hitI], hitLab=hitS.c.srcOwn
          ? ((hitS.c.cx||0)+'凸「'+hitS.c.n+'」')
          : ('滿凸「'+hitS.c.n+'」（借卡）');
        sim.toast('目前已選了 '+hitLab+'（卡位'+(hitI+1)+'），同一張卡不能重複選');
        return;
      }
      var used=sim.usedKeys(idx);
      if(used[n]){sim.toast('這個角色的卡已在其他卡位（同名只能編一張）');return;}
      /* 六格有且只有一張借卡：位置不限，但不能出現第二張 */
      if(!c.srcOwn){
        var at=-1;
        (sim.slots||[]).forEach(function(s,i){ if(s&&i!==idx&&s.c&&!s.c.srcOwn)at=i; });
        if(at>=0){sim.toast('6 格只能編一張借卡；目前在第 '+(at+1)+' 格，請先把那格換回自有卡');return;}
      }
      sim.setSlot(idx, c.srcOwn?{c:c,cx:c.cx||0}:{c:c,cx:4});
      close();
    }
    function close(){box.classList.remove('on');}
    function open(s,i){
      sim=s; idx=i;
      var cur=s.slots[i];
      st.own=cur?!!cur.c.srcOwn:true;
      var bat=-1;
      (s.slots||[]).forEach(function(x,k){ if(x&&k!==i&&x.c&&!x.c.srcOwn)bat=k; });
      who.textContent='卡位 '+(i+1)+'・'+(s.TMPL[i]||'')+'　'+(st.own?'篩選：自有卡庫':'篩選：總庫（借卡）')+
        (cur?('　目前：'+cur.c.t+(cur.c.srcOwn?'（自有）':'（借卡）')):'　空')+
        (bat>=0?('　｜借卡已用：第 '+(bat+1)+' 格'):'　｜尚未編借卡');
      btn('own','1',st.own); btn('own','',!st.own);
      [].forEach.call(box.querySelectorAll('.sown'),function(x){x.style.display='';});
      prevBtn.style.display=s.prev[i]?'':'none';
      prevBtn.textContent='↺ 上一張：'+(s.prev[i]?s.prev[i].c.t:'');
      st.q='';q.value='';st.skills=[];chipsBox.innerHTML='';
      st.type=(s.TMPL[i]||'');st.rar='';st.dist=[];st.style=[];st.cx=[];st.cats=[];
      [].forEach.call(box.querySelectorAll('.sfb'),function(x){
        if(x.dataset.k==='own')return;
        if(x.dataset.k==='type'){x.classList.toggle('on',x.dataset.v===st.type);return;}
        x.classList.toggle('on',x.dataset.v==='');
      });
      resBox.scrollTop=0;
      if(skList)skList.classList.remove('on');
      box.classList.add('on');
      render();
    }
    [].forEach.call(box.querySelectorAll('.sfb'),function(b){
      b.addEventListener('click',function(){
        var k=b.dataset.k,v=b.dataset.v;
        if(k==='own'){ st.own=(v==='1'); btn('own','1',v==='1'); btn('own','',v!=='1'); }
        else if(k==='type'||k==='rar'){
          var cur=st[k];
          if(cur===v&&v!==''){ st[k]=''; } else { st[k]=v; }
          [].forEach.call(box.querySelectorAll('.sfb[data-k="'+k+'"]'),function(x){x.classList.toggle('on',x.dataset.v===st[k]);});
        }
        else if(k==='cat'){
          var a2=st.cats,p2=a2.indexOf(v);
          if(p2>=0){a2.splice(p2,1);b.classList.remove('on');} else {a2.push(v);b.classList.add('on');}
        }
        else{ var arr=st[k]; var p=arr.indexOf(v); if(p>=0){arr.splice(p,1);b.classList.remove('on');} else {arr.push(v);b.classList.add('on');} }
        render();
      });
    });
    sortSel.addEventListener('change',function(){ st.sort=sortSel.value; render(); });
    prevBtn.addEventListener('click',function(){ if(sim){sim.undo(idx);} close(); });
    box.querySelector('.spclose').addEventListener('click',close);
    box.querySelector('.spmask').addEventListener('click',close);
    document.addEventListener('keydown',function(e){ if(e.key==='Escape')close(); });

    var skIdx={};
    function skillIndex(){
      var seen={},arr=[];
      CLD().all.concat(D.own).forEach(function(c){(c.sk||[]).forEach(function(s){
        if(seen[s[0]])return; seen[s[0]]=1; arr.push({n:s[0],cat:s[1],g:s[2]});});});
      skIdx._arr=arr;
    }
    var SUG=[], sugHi=-1;
    function sugUpdate(){
      var v=q.value.trim();
      if(!v||/[\s\u3000]/.test(v)){skList.classList.remove('on');skList.innerHTML='';SUG=[];sugHi=-1;return;}
      if(!skIdx._arr)skillIndex();
      var nq=nrm(v);
      SUG=skIdx._arr.filter(function(s){return fz(nrm(s.n),nq);}).sort(function(a,b){
        var A=nrm(a.n),B=nrm(b.n),ia=A.indexOf(nq),ib=B.indexOf(nq);
        return ((ia<0?99:ia)-(ib<0?99:ib))||(A.length-B.length);}).slice(0,10);
      sugHi=-1;
      skList.innerHTML=SUG.map(function(s,i){
        return '<div data-i="'+i+'"><span class="dot" style="background:'+CATCOL[s.cat]+'"></span>'+esc(s.n)+
          '<em>'+CATN[s.cat]+(s.g?'・金':'')+'</em></div>';}).join('')
        ||'<div class="none">沒有符合的技能名</div>';
      skList.classList.add('on');
      [].forEach.call(skList.querySelectorAll('div[data-i]'),function(d){
        d.addEventListener('mousedown',function(e){e.preventDefault();});
        d.addEventListener('click',function(){ addSkill(SUG[parseInt(d.dataset.i,10)].n); });
      });
    }
    function chipsRedraw(){
      chipsBox.innerHTML=st.skills.map(function(x){return '<span class="tag" data-s="'+esc(x)+'">'+esc(x)+' ✕</span>';}).join('');
      [].forEach.call(chipsBox.querySelectorAll('.tag'),function(t){
        t.addEventListener('click',function(){
          var p=st.skills.indexOf(t.dataset.s);
          if(p>=0)st.skills.splice(p,1);
          chipsRedraw(); render();
        });
      });
    }
    function addSkill(n){
      if(n&&st.skills.indexOf(n)<0)st.skills.push(n);
      q.value='';st.q='';skList.classList.remove('on');skList.innerHTML='';SUG=[];sugHi=-1;
      chipsRedraw(); render();
    }
    q.addEventListener('input',function(){ st.q=q.value.trim(); sugUpdate(); render(); });
    q.addEventListener('keydown',function(e){
      if(e.key==='Enter'&&SUG.length){e.preventDefault();addSkill(SUG[Math.max(0,sugHi)].n);return;}
      if((e.key==='ArrowDown'||e.key==='ArrowUp')&&SUG.length){
        e.preventDefault();
        sugHi=(sugHi+(e.key==='ArrowDown'?1:-1)+SUG.length)%SUG.length;
        [].forEach.call(skList.querySelectorAll('div[data-i]'),function(d){
          d.classList.toggle('hi',parseInt(d.dataset.i,10)===sugHi);});
      }
    });
    q.addEventListener('blur',function(){setTimeout(function(){skList.classList.remove('on');},120);});
    return {open:open};
  })();

  /* ---------- 技能說明：統一由 _ui 的 [data-desc] 懸停浮層負責（勿在此另寫） ---------- */

  /* ---------- 綁定 ---------- */
  function applyCardState(st){
    var hit=0;
    (D.own||[]).forEach(function(c){
      var s=st[c.n+'|'+c.t]; if(!s)return;
      if(s.cx!=null){c.cx=+s.cx;}
      /* Q128：伺服器舊資料的 lv 不再採用；等級一律按凸數換算 */
      c.lv=effLv(c);
      hit++;
    });
    if(hit){ for(var _k in (window.__SIMBY||{})){ try{window.__SIMBY[_k].render();}catch(e){} } }
  }
  function pullCardState(){
    if(!window.fetch)return;
    window.fetch('http://127.0.0.1:8472/api/cards-state',{cache:'no-store'}).then(function(r){return r.json();}).then(function(j){
      if(j&&j.ok)applyCardState(j.cards||{});
    }).catch(function(){});
  }
  document.addEventListener('visibilitychange',function(){if(!document.hidden)pullCardState();});
  window.addEventListener('focus',pullCardState);
  window.addEventListener('DOMContentLoaded',function(){pullCardState();});
  function init(){
    /* Q43：進頁不再自動配卡（原本每滾到一隻就 auto() 一次，浪費算力又會突然冒出一套卡）；
       要推薦請按「自動配卡」 */
    var _first=null;
    [].forEach.call(document.querySelectorAll('.sim'),function(el){
      var sim=new Sim(el); sim.render();
      el.__sim=sim;
      if(!_first)_first=sim;
    });
    /* 舊資料是按角色名存的，換成按衣裝：複製到該角色的每一套，一條不丟 */
    try{
      var raw=localStorage.getItem('uma_mydecks_v1'), obj=raw?JSON.parse(raw):null;
      if(obj&&typeof obj==='object'){
        var _ch=false;
        Object.keys(obj).forEach(function(k){
          if(k.indexOf('[')>=0)return;
          var ks=_deckKeys(k), i;
          if(ks.length===1&&ks[0]===k)return;   /* 對不上任何馬娘，原樣留著 */
          for(i=0;i<ks.length;i++){
            if(!obj[ks[i]])obj[ks[i]]=JSON.parse(JSON.stringify(obj[k]));
          }
          delete obj[k]; _ch=true;
        });
        if(_ch)localStorage.setItem('uma_mydecks_v1',JSON.stringify(obj));
      }
    }catch(e){}
    if(_first)setTimeout(function(){ try{ _first.myPull(); }catch(e){} },500);
    /* 分享連結直接點開：拉完存檔後認一次 hash，問要不要導入 */
    if(_first)setTimeout(function(){
      try{
        if(/[#&]deck=/.test(location.hash||'')){
          _first.myImport(location.hash);
          history.replaceState(null,'',location.pathname+location.search);
        }
      }catch(e){}
    },900);
    [].forEach.call(document.querySelectorAll('.simload'),function(b){
      b.addEventListener('click',function(e){
        e.stopPropagation();
        var sec=b.closest('.uma'), simEl=sec&&sec.querySelector('.sim');
        if(!simEl||!simEl.__sim)return;
        try{ simEl.__sim.load(JSON.parse(b.getAttribute('data-deck'))); }
        catch(err){ simEl.__sim.toast('載入失敗'); }
        simEl.scrollIntoView({block:'center'});
      });
    });
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init); else init();
})();
"""


def payload(g):
    """g = 生成器 globals；回傳可直接塞進 <script> 的 JSON 字串。"""
    import io
    GROUPS = g["GROUPS"]
    skc = g["sk"]
    sup = g["sup"]
    bonus_at, panel_own = g["bonus_at"], g["panel_own"]
    _bonus_at_lv = g["_bonus_at_lv"]
    card_tags, short_d = g["card_tags"], g["short_d"]
    HINT, SKMAP, skcolor, num = g["HINT_MAP"], g["SKMAP"], g["skcolor"], g["num"]
    CARD_IDX = g["CARD_IDX"]
    CATC = {"spd": 0, "rec": 1, "deb": 2, "acc": 3, "con": 4, "vw": 5, "uni": 6}
    TGF = {"短距": "短距離", "一哩": "一哩", "中距": "中距離", "長距": "長距離", "通用": "通用"}
    skd = {}

    def skmeta(nm, ti):
        out = []
        for hh in (HINT.get((nm, ti)) or []):
            n = hh.get("name")
            s = SKMAP.get(n) or {}
            cat, gold = skcolor(s)
            st, dt, gt = set(), set(), set()
            lo, hi = 0.0, 100.0
            for cg in (s.get("condition_groups") or []):
                cc = str(cg.get("condition") or "") + " " + str(cg.get("precondition") or "")
                st |= {int(x) for x in re.findall(r"running_style==(\d)", cc)}
                dt |= {int(x) for x in re.findall(r"distance_type==(\d)", cc)}
                gt |= {int(x) for x in re.findall(r"ground_type==(\d)", cc)}
                for m in re.finditer(r"order_rate>=(\d+)", cc):
                    lo = max(lo, float(m.group(1)))
                for m in re.finditer(r"order_rate<=(\d+)", cc):
                    hi = min(hi, float(m.group(1)))
                for m in re.finditer(r"order_rate_in(\d+)_cont", cc):
                    hi = min(hi, float(m.group(1)))
                for m in re.finditer(r"order_rate_out(\d+)_cont", cc):
                    lo = max(lo, float(m.group(1)))
            out.append([n, CATC.get(cat, 0), 1 if gold else 0,
                        ",".join(map(str, sorted(st))), ",".join(map(str, sorted(dt))),
                        ",".join(map(str, sorted(gt))), lo, hi])
            if n not in skd:
                skd[n] = (s.get("desc") or "").strip()
        return out

    own = []
    grmap = {}
    sgmap = {}   # 劇本評級：{卡: {副本: 滿凸檔}}，只給有填的卡
    def _lvls(s):
        """0–4凸對應等級：每凸 +5，起點依滿級反推（R 20／SR 25／SSR 30），封頂於滿級。"""
        mx = int(s.get("max_level") or 50)
        base = max(0, mx - 20)
        return [min(base + 5 * i, mx) for i in range(5)]

    _score_bonus = g["_score_bonus"]

    def _key_cx(s):
        """關鍵凸：0→4 凸之間面板分增幅最大的那一凸（同幅取較低凸）。"""
        sc = []
        for lv in _lvls(s):
            try:
                sc.append(_score_bonus(_bonus_at_lv(s, lv)))
            except Exception:
                sc.append(0.0)
        ds = [round(sc[i + 1] - sc[i], 2) for i in range(4)]
        best = max(ds) if ds else 0
        if best <= 0:
            return -1
        return ds.index(best) + 1

    def _utext(u):
        """固有加分文字；少數卡 GameTora 只存 raw 序列化（以 { 開頭），不可讀則留空。"""
        t = (u or {}).get("text") or ""
        return "" if t.strip().startswith("{") else t

    KC_BY_ID = {}
    SUP_BY_ID = {}
    for _s in sup:
        if _s.get("id"):
            KC_BY_ID[_s["id"]] = _key_cx(_s)
            SUP_BY_ID[_s["id"]] = _s

    def _lvcurve(sid, cx):
        s = SUP_BY_ID.get(sid)
        if not s:
            return []
        lvls = _lvls(s)
        cap = lvls[max(0, min(4, int(cx)))]
        out = []
        for lv in lvls:
            if lv > cap:
                break
            try:
                out.append([lv, round(_score_bonus(_bonus_at_lv(s, lv)), 2)])
            except Exception:
                pass
        return out

    _BAL = g["_bonus_at_lv"]

    # 屬性名池：bx 只存索引，前端還原，省掉大量重複鍵名
    BK = []
    _BKI = {}

    def _bi(k):
        i = _BKI.get(k)
        if i is None:
            i = len(BK)
            _BKI[k] = i
            BK.append(k)
        return i

    def _bx(sid):
        """等級×凸數 → 支援效果分項，冷資料用：[[cx,lv,idx,val,...], ...]。

        前端載入冷資料時還原成 {cx:{lv:{屬性:值}}}，與舊版同形。
        """
        s = SUP_BY_ID.get(sid)
        if not s:
            return []
        lvls = [1, 10, 20, 25, 30, 35, 40, 45, 50]
        caps = _lvls(s)
        rows = []
        for cx in range(5):
            cap = caps[cx]
            for lv in lvls:
                if lv > cap:
                    break
                try:
                    b = _BAL(s, lv)
                except Exception:
                    continue
                row = [cx, lv]
                for k, v in b.items():
                    if not v:
                        continue
                    v = round(v, 2)
                    row.append(_bi(k))
                    row.append(int(v) if float(v).is_integer() else v)
                rows.append(row)
        return rows

    BXR = {}
    for gg in GROUPS:
        for c in skc[gg]:
            key = (c["名稱"], c["卡名"])
            if (c.get("評級") or "").strip():
                grmap[key] = c["評級"].strip()
            if isinstance(c.get("劇本評級"), dict) and c.get("劇本評級"):
                sgmap[key] = c["劇本評級"]
            tg = card_tags(c)
            rec = CARD_IDX.get(key) or {}
            _cid = rec.get("id") or c.get("_id")
            if _cid is not None and str(_cid) not in BXR:
                BXR[str(_cid)] = _bx(_cid)
            own.append({
                "n": c["名稱"], "t": c["卡名"], "g": gg, "id": _cid,
                "r": c.get("稀有") or rec.get("rarity") or "SSR",
                "cx": int(num(c.get("凸數")) or 0),
                "lv": int(num(c.get("目前等級")) or 1),
                "tg": [short_d(tg[0]), tg[1]], "tg0": tg[0],
                "tgd": TGF.get(short_d(tg[0]), tg[0]),
                "b": {k: round(v, 2) for k, v in bonus_at(c).items() if v},
                "sc": round(panel_own(c), 2),
                "gr": (c.get("評級") or "").strip(),
                "sg": (sgmap.get(key) or None),
                "kc": KC_BY_ID.get(_cid, -1),
                "lcp": _lvcurve(_cid, int(num(c.get("凸數")) or 0)),
                "sk": skmeta(c["名稱"], c["卡名"]),
                "u": _utext(rec.get("unique")),
            })

    def _tgmap(t):
        """GameTora 的 type 把友人卡與團體卡分開寫，頁面一律歸到「友人團體」。"""
        t = (t or "").strip()
        if t in ("友人", "團體", "友人團體", "团队", "團隊"):
            return "友人團體"
        return t

    _score_bonus = g["_score_bonus"]

    def _key_cx(s):
        """關鍵凸：0→4 凸之間面板分增幅最大的那一凸（同幅取較低凸）。"""
        sc = []
        for lv in _lvls(s):
            try:
                sc.append(_score_bonus(_bonus_at_lv(s, lv)))
            except Exception:
                sc.append(0.0)
        ds = [round(sc[i + 1] - sc[i], 2) for i in range(4)]
        best = max(ds) if ds else 0
        if best <= 0:
            return -1
        return ds.index(best) + 1
    allc = []
    TODAY = g.get("TODAY") or ""
    for s in sup:
        rel = s.get("release_zh_tw") or ""
        if not rel or (TODAY and rel > TODAY):
            continue          # 只放台服已實裝的卡（與六卡借卡池同口徑）
        # 2026-12-15：卡池口徑統一＝台服已實裝全稀有度（SSR／SR／R），
        # 與總庫 472 張一致，手機版同一份池子。原本只收 SSR 的過濾已移除。
        nm, ti = s.get("name"), s.get("title")
        tg = card_tags({"名稱": nm, "卡名": ti})
        bl = {}
        for i, lv in enumerate(_lvls(s)):
            b = _bonus_at_lv(s, lv)
            for k, v in b.items():
                if v:
                    bl.setdefault(k, [0, 0, 0, 0, 0])[i] = round(v, 2)
        allc.append({
            "n": nm, "t": ti, "g": _tgmap(s.get("type")), "r": s.get("rarity"), "id": s.get("id"),
            "mx": s.get("max_level") or 50,
            "tg": [short_d(tg[0]), tg[1]], "tg0": tg[0],
            "tgd": TGF.get(short_d(tg[0]), tg[0]),
            "bl": bl, "sk": skmeta(nm, ti), "gr": grmap.get((nm, ti), ""),
            "sg": (sgmap.get((nm, ti)) or None),
            "kc": _key_cx(s), "u": _utext(s.get("unique")),
        })

    skills = sorted(skd.keys())

    def _pow(s):
        """技能強度（0–100）：只看效果量，不看稀有度；金技自然因為數值高而排前。
        27／22＝目標速度、31＝加速力、9＝回復、8＝視野、1–5／32＝屬性、21＝負向加速（妨害）。"""
        spd = acc = heal = vis = stat = deb = 0.0
        for cg in (s.get("condition_groups") or []):
            for e in (cg.get("effects") or []):
                try:
                    t = int(e.get("type"))
                    x = abs(float(e.get("value") or 0)) / 10000.0
                except (TypeError, ValueError):
                    continue
                if t in (27, 22):
                    spd += x
                elif t == 31:
                    acc += x
                elif t == 9:
                    heal += x
                elif t == 8:
                    vis += x
                elif t in (1, 2, 3, 4, 5, 32):
                    stat += x
                elif t == 21:
                    deb += x
        p = spd * 150 + acc * 145 + heal * 1400 + vis * 1.0 + stat * 0.25 + deb * 90
        return round(min(100.0, p), 1)

    skp = {}
    for _nm, _s in SKMAP.items():
        skp[_nm] = [_pow(_s), int(_s.get("cost") or 0)]

    def _sk_cond_rec(s):
        """本檔只做技能排行用：跑法／距離／場地／名次區間（%），與 _deck_io.sk_cond 同規則。"""
        sts, dts, gts = set(), set(), set()
        lo, hi = 0.0, 100.0
        for g in (s.get("condition_groups") or []):
            cc = str(g.get("condition") or "") + " " + str(g.get("precondition") or "")
            sts |= {int(x) for x in re.findall(r"running_style==(\d)", cc)}
            dts |= {int(x) for x in re.findall(r"distance_type==(\d)", cc)}
            gts |= {int(x) for x in re.findall(r"ground_type==(\d)", cc)}
            for m in re.finditer(r"order_rate>=(\d+)", cc):
                lo = max(lo, float(m.group(1)))
            for m in re.finditer(r"order_rate<=(\d+)", cc):
                hi = min(hi, float(m.group(1)))
            for m in re.finditer(r"order_rate_in(\d+)_cont", cc):
                hi = min(hi, float(m.group(1)))
            for m in re.finditer(r"order_rate_out(\d+)_cont", cc):
                lo = max(lo, float(m.group(1)))
        return sts, dts, gts, lo, hi

    # 事件技能：支援卡劇情觸發、不需靈感，六卡一換就整套跟著換，排行要把這些算進來
    EVK = {}
    for _s in sup:
        _rel = _s.get("release_zh_tw") or ""
        if not _rel or (TODAY and _rel > TODAY):
            continue
        _lst = []
        for _e in (_s.get("event_skills") or []):
            _n2 = _e.get("name")
            if not _n2:
                continue
            _c2, _g2 = skcolor(SKMAP.get(_n2) or _e)
            _st2, _dt2, _gd2, _lo2, _hi2 = _sk_cond_rec(SKMAP.get(_n2) or _e)
            _lst.append([_n2, CATC.get(_c2, 0), 1 if _g2 else 0,
                         (SKMAP.get(_n2) or _e).get("desc") or "",
                         ",".join(map(str, sorted(_st2))), ",".join(map(str, sorted(_dt2))),
                         ",".join(map(str, sorted(_gd2))), _lo2, _hi2])
        if _lst:
            EVK[(str(_s.get("name") or "") + "|" + str(_s.get("title") or ""))] = _lst

    # 首屏只解析「自有卡 + 屬性名池」；以下四塊體積大且首屏用不到，放冷資料，
    # 前端第一次真正用到時才 JSON.parse（單頁、file:// 仍可直開）。
    data = {"own": own, "bk": BK}
    cold = {"all": allc, "bx": BXR, "skd": skd, "skills": skills, "skp": skp, "evk": EVK}
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    cjs = json.dumps(cold, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    # Q67：冷資料 ~700KB 原文 → gzip lv9 + base64 約 140KB；前端 CLD() 用內嵌 fflate 同步解壓
    import gzip as _gz, base64 as _b64
    _pack = _b64.b64encode(_gz.compress(cjs.encode("utf-8"), 9, mtime=0)).decode("ascii")
    return js.replace("</", "<\\/"), _pack


# —— 評分標準注入：折算分表與外推公式只在 評分標準.json 維護 ——
import os as _os2
_GRADE = json.load(open(_os2.path.join(_os2.path.dirname(_os2.path.dirname(_os2.path.abspath(__file__))), "評分標準.json"), encoding="utf-8"))
_P = _GRADE["points"]
_E = _P["extrapolate"]
_OLD_TAB = "var _PTAB=[[0,0],[100,66],[200,181],[300,352],[400,577],[500,847],[600,1143],[700,1463],[800,1808],[900,2209],[1000,2635],[1100,3171],[1200,3841]];"
_NEW_TAB = "var _PTAB=" + json.dumps(_P["bands"], separators=(",", ":")) + ";"
JS = JS.replace(_OLD_TAB, _NEW_TAB)
JS = JS.replace("if(x<=1200){", "if(x<=%d){" % _P["cap"])
JS = JS.replace("      return 3841;", "      return %d;" % _P["bands"][-1][1])
JS = JS.replace(
    "return Math.round(0.0067*Math.pow(x-1000,2)+4.69*(x-1000)+2635);",
    "return Math.round(%s*Math.pow(x-%d,2)+%s*(x-%d)+%s);"
    % (_E["a"], _E["pivot"], _E["b"], _E["pivot"], _E["c"]))

# —— 配卡結構規則注入：保護格／雙速距離／換格門檻只在 配卡結構規則.json 維護 ——
from . import deck_rule as _DR
_JS_RULE = "var RULE=" + json.dumps(_DR.RULE, ensure_ascii=False, separators=(",", ":")) + ";"
_JS_SCNF = "var SCNF=" + json.dumps(_DR.FRIEND_LOCK, ensure_ascii=False, separators=(",", ":")) + ";"
JS = JS.replace("var RULE=__DECK_RULE__;", _JS_RULE)
JS = JS.replace("var SCNF=__DECK_SCNF__;", _JS_SCNF)
assert "__DECK_RULE__" not in JS and "__DECK_SCNF__" not in JS, "配卡結構規則注入失敗"

# —— Q67：冷資料 gzip 解壓用的 fflate 0.8.2（MIT）內嵌在 SIMJS 最前面 ——
import os as _os3
_FF_PATH = _os3.path.join(_os3.path.dirname(_os3.path.dirname(_os3.path.abspath(__file__))), "_fflate_0.8.2.min.js")
if _os3.path.isfile(_FF_PATH):
    JS = ("/* fflate 0.8.2 (MIT) https://unpkg.com/fflate@0.8.2/umd/index.js — 冷資料 gzip 解壓 */\n"
          + open(_FF_PATH, encoding="utf-8").read().strip() + "\n" + JS)
