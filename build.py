"""生成英美文学作家名录：单文件静态站点。

用法：
    python build.py

读取 data/authors.json（中文）与 data/en.json（英文），
输出一个自包含的 index.html——样式、数据、脚本全部内联。

单文件意味着：双击即可打开，不依赖服务器；放到 GitHub Pages 也不会因为
相对路径失效而出现「暂无数据」。点击人名是在页内切换视图，不跳转页面。
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent
DATA_ZH = ROOT / "data" / "authors.json"
DATA_EN = ROOT / "data" / "en.json"
DATA_IMG = ROOT / "data" / "images.json"
OUT = ROOT / "index.html"

NATION_EN = {"英国": "Britain", "美国": "America", "爱尔兰": "Ireland"}

# 少数没有传世肖像的作家，图版另有来源，需要说明。
IMG_NOTE = {
    "malory": "《亚瑟王之死》温彻斯特手稿书页",
}


def gutenberg_url(query: str) -> str:
    """指向 Project Gutenberg 站内检索。

    不硬写 ebook 编号：编号记错会静默跳到不相干的书，检索链接永远有效。
    """
    return "https://www.gutenberg.org/ebooks/search/?query=" + quote_plus(query)


CSS = r"""
:root {
  --paper: #f7f2e7;
  --paper-deep: #f0e8d8;
  --ink: #211b15;
  --muted: #6b5f50;
  --faint: #8b7f6e;
  --wine: #7b2b26;
  --gold: #9c7b4a;
  --rule: #ddd0b9;
  --side: 252px;
}

* { box-sizing: border-box; }

html { scroll-behavior: smooth; }

body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: "Palatino Linotype", Palatino, "Book Antiqua", Georgia,
               "Songti SC", "STSong", "SimSun", serif;
  font-size: 17px;
  line-height: 1.9;
  -webkit-font-smoothing: antialiased;
}

a { color: inherit; text-decoration: none; }

/* ---------------- sidebar ---------------- */

.sidebar {
  position: fixed;
  left: 0; top: 0; bottom: 0;
  width: var(--side);
  padding: 52px 34px 34px;
  border-right: 1px solid var(--rule);
  background: var(--paper);
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  z-index: 10;
}

.brand { display: block; }

.brand h1 {
  font-size: 25px;
  font-weight: 400;
  letter-spacing: 0.18em;
  margin: 0;
  line-height: 1.4;
}

.brand p {
  font-size: 12.5px;
  font-style: italic;
  color: var(--faint);
  margin: 7px 0 0;
  letter-spacing: 0.03em;
}

.nav {
  margin-top: 32px;
  display: flex;
  flex-direction: column;
}

.nav a {
  font-size: 14.5px;
  color: var(--muted);
  padding: 8px 0 8px 13px;
  margin-left: -14px;
  border-left: 2px solid transparent;
  line-height: 1.5;
  transition: color 0.2s ease, border-color 0.2s ease;
}

.nav a:hover { color: var(--wine); }

.nav a.active {
  color: var(--wine);
  border-left-color: var(--wine);
}

.side-foot {
  margin-top: auto;
  padding-top: 30px;
  font-size: 12.5px;
  color: var(--faint);
  line-height: 1.9;
}

/* ---------------- search ---------------- */

.search {
  position: relative;
  margin-top: 34px;
}

.search input {
  width: 100%;
  box-sizing: border-box;
  font-family: inherit;
  font-size: 14.5px;
  color: var(--ink);
  background: var(--paper-deep);
  border: 1px solid var(--rule);
  border-radius: 0;
  padding: 9px 30px 9px 12px;
  letter-spacing: 0.02em;
  transition: border-color 0.2s ease, background 0.2s ease;
}

.search input::placeholder { color: var(--faint); }

.search input:focus {
  outline: none;
  border-color: var(--wine);
  background: var(--paper);
}

.search .key {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 12.5px;
  color: var(--faint);
  pointer-events: none;
  transition: opacity 0.2s ease;
}

.search.filled .key { opacity: 0; }

.search .clear {
  position: absolute;
  right: 6px;
  top: 50%;
  transform: translateY(-50%);
  width: 22px;
  height: 22px;
  line-height: 1;
  font-size: 16px;
  font-family: inherit;
  color: var(--muted);
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.15s ease, color 0.15s ease;
}

.search.filled .clear { opacity: 1; pointer-events: auto; }
.search .clear:hover { color: var(--wine); }

/* 输入时的即时建议：挂在 body 下、按搜索框位置定位，
   否则会被侧栏的 overflow 裁掉 */
.suggest {
  position: absolute;
  min-width: 260px;
  background: var(--paper);
  border: 1px solid var(--rule);
  box-shadow: 0 12px 26px rgba(60, 40, 20, 0.13);
  max-height: 320px;
  overflow-y: auto;
  z-index: 60;
  display: none;
}

.suggest.on { display: block; }

.suggest a {
  display: block;
  padding: 9px 12px;
  border-bottom: 1px solid var(--rule);
  line-height: 1.4;
  transition: background 0.12s ease;
}

.suggest a:last-child { border-bottom: none; }
.suggest a:hover, .suggest a.on { background: var(--paper-deep); }

.suggest .s-en {
  display: block;
  font-size: 14px;
  font-style: italic;
}

.suggest .s-zh {
  display: block;
  font-size: 12.5px;
  color: var(--muted);
  margin-top: 2px;
}

.suggest .s-none {
  padding: 11px 12px;
  font-size: 13px;
  color: var(--faint);
}

/* 搜索结果页 */
.result-head {
  display: flex;
  align-items: baseline;
  gap: 16px;
  flex-wrap: wrap;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--rule);
  margin-bottom: 30px;
}

.result-head h1 {
  font-size: 30px;
  font-weight: 400;
  letter-spacing: 0.06em;
  margin: 0;
}

.result-head .count { font-size: 14px; color: var(--faint); letter-spacing: 0.06em; }

.result-head .reset {
  margin-left: auto;
  font-size: 14px;
  color: var(--muted);
  border-bottom: 1px solid var(--rule);
  transition: color 0.2s ease, border-color 0.2s ease;
}

.result-head .reset:hover { color: var(--wine); border-color: var(--wine); }

.empty {
  font-size: 17px;
  line-height: 2;
  color: var(--muted);
  padding: 56px 0 40px;
  border-bottom: 1px solid var(--rule);
}

mark {
  background: none;
  color: var(--wine);
  font-style: normal;
  font-weight: 400;
  box-shadow: inset 0 -1px 0 rgba(123, 43, 38, 0.45);
}


/* ---------------- main ---------------- */

.main {
  margin-left: var(--side);
  padding: 58px 66px 0;
  max-width: 1180px;
}

.masthead { padding: 96px 0 22px; }

.masthead h1 {
  font-size: 58px;
  font-weight: 400;
  letter-spacing: 0.2em;
  margin: 0;
  line-height: 1.2;
}

.masthead p {
  font-size: 19px;
  font-style: italic;
  color: var(--muted);
  margin: 14px 0 0;
}

.group { margin-top: 74px; }

.group:first-of-type { margin-top: 0; }

.group-title {
  font-size: 16px;
  font-weight: 400;
  letter-spacing: 0.28em;
  margin: 0 0 22px;
  display: flex;
  align-items: baseline;
  gap: 16px;
}

.group-title em {
  font-size: 14px;
  font-style: italic;
  letter-spacing: 0.04em;
  color: var(--faint);
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(214px, 1fr));
  gap: 0;
  border-top: 1px solid var(--rule);
  border-left: 1px solid var(--rule);
}

.card {
  background: var(--paper);
  border-right: 1px solid var(--rule);
  border-bottom: 1px solid var(--rule);
  padding: 20px 20px 18px;
  min-height: 178px;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  transition: background 0.3s ease;
}

.card .face {
  display: block;
  width: 100%;
  aspect-ratio: 1 / 1.06;
  object-fit: cover;
  object-position: 50% 16%;
  background: var(--paper-deep);
  border: 1px solid var(--rule);
  padding: 5px;
  margin: 0 0 17px;
  filter: grayscale(1) sepia(0.3) contrast(1.03);
  transition: filter 0.4s ease, border-color 0.3s ease;
}

.card .face.empty { visibility: hidden; }

.card .en {
  font-size: 19px;
  font-style: italic;
  line-height: 1.35;
  margin: 0 0 7px;
  transition: color 0.3s ease;
}

.card .zh {
  font-size: 14.5px;
  letter-spacing: 0.06em;
  color: var(--muted);
  margin: 0 0 12px;
  transition: color 0.3s ease;
}

.card .yrs {
  font-size: 13.5px;
  letter-spacing: 0.1em;
  color: var(--gold);
  margin: 0;
  transition: color 0.3s ease;
}

.card:hover { background: var(--wine); }
.card:hover .face { filter: grayscale(0.15) sepia(0.18); border-color: #b08d78; }
.card:hover .en { color: var(--paper); }
.card:hover .zh { color: #e9dbc7; }
.card:hover .yrs { color: #d9b892; }

/* ---------------- detail ---------------- */

.detail { padding: 58px 0 0; }

.back {
  font-size: 15px;
  letter-spacing: 0.12em;
  color: var(--muted);
  transition: color 0.2s ease;
}

.back:hover { color: var(--wine); }

.d-head {
  margin-top: 52px;
  padding-bottom: 34px;
  border-bottom: 1px solid var(--rule);
  display: grid;
  grid-template-columns: minmax(0, 1fr) 296px;
  gap: 74px;
  align-items: end;
}

.d-head .d-text { min-width: 0; }

.d-portrait { width: 178px; margin: 0; }

.d-portrait img {
  width: 100%;
  aspect-ratio: 1 / 1.16;
  object-fit: cover;
  object-position: 50% 14%;
  border: 1px solid var(--rule);
  padding: 6px;
  background: var(--paper-deep);
  filter: grayscale(1) sepia(0.26);
}

.d-portrait figcaption {
  font-size: 12.5px;
  color: var(--faint);
  line-height: 1.7;
  margin-top: 9px;
  letter-spacing: 0.02em;
}

.d-portrait figcaption:empty { display: none; }

.d-head h1 {
  font-size: 54px;
  font-weight: 400;
  letter-spacing: 0.1em;
  margin: 0;
  line-height: 1.25;
}

.d-head .d-en {
  font-size: 24px;
  font-style: italic;
  color: var(--muted);
  margin: 6px 0 0;
}

.d-head .d-facts {
  font-size: 15px;
  color: var(--gold);
  letter-spacing: 0.08em;
  margin: 22px 0 0;
}

.d-body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 296px;
  gap: 74px;
  padding-top: 42px;
}

.label {
  font-size: 13px;
  font-weight: 400;
  letter-spacing: 0.26em;
  color: var(--gold);
  margin: 0 0 20px;
}

.lede {
  font-size: 21px;
  line-height: 1.85;
  color: var(--wine);
  margin: 0 0 8px;
}

.lede-en {
  font-size: 16px;
  font-style: italic;
  color: var(--faint);
  margin: 0 0 42px;
}

.para { margin-bottom: 30px; }

.para .zh {
  font-size: 17px;
  line-height: 2.05;
  margin: 0 0 10px;
  text-align: justify;
}

.para .en {
  font-size: 14.5px;
  line-height: 1.85;
  color: var(--muted);
  margin: 0;
}

.rail h3 {
  font-size: 13px;
  font-weight: 400;
  letter-spacing: 0.26em;
  color: var(--gold);
  margin: 0 0 16px;
  padding-top: 18px;
  border-top: 1px solid var(--rule);
}

.rail section + section { margin-top: 44px; }

.rail-item {
  margin: 0 0 20px;
  font-size: 15px;
  line-height: 1.9;
  color: var(--muted);
}

.rail-item em { font-style: italic; color: var(--ink); }

.quote {
  font-size: 19px;
  line-height: 1.8;
  font-style: italic;
  color: var(--wine);
  margin: 0 0 12px;
}

.quote::before { content: "\201C"; }

.quote::after { content: "\201D"; }

.cite {
  display: block;
  font-size: 13.5px;
  font-style: normal;
  color: var(--faint);
  line-height: 1.7;
}

.cite::before { content: "\2014\00a0"; }

/* ---------------- works ---------------- */

.works { margin-top: 64px; padding-top: 34px; border-top: 1px solid var(--rule); }

.works h3 {
  font-size: 13px;
  font-weight: 400;
  letter-spacing: 0.26em;
  color: var(--gold);
  margin: 0 0 6px;
}

.work {
  display: grid;
  grid-template-columns: 1fr auto auto;
  align-items: baseline;
  gap: 22px;
  padding: 17px 0;
  border-bottom: 1px solid var(--rule);
  transition: padding-left 0.22s ease;
}

.work:hover { padding-left: 10px; }

.work .wt { font-size: 19px; font-style: italic; }

.work .wz { font-size: 14px; color: var(--muted); letter-spacing: 0.04em; }

.work .wa { font-size: 17px; color: var(--gold); }

.work:hover .wt, .work:hover .wa { color: var(--wine); }

/* ---------------- footer ---------------- */

.foot {
  margin-top: 96px;
  padding: 28px 0 52px;
  border-top: 1px solid var(--rule);
  font-size: 13.5px;
  color: var(--faint);
  display: flex;
  justify-content: space-between;
  gap: 24px;
  flex-wrap: wrap;
  letter-spacing: 0.04em;
}

/* ---------------- responsive ---------------- */

@media (max-width: 940px) {
  .sidebar {
    position: static;
    width: auto;
    padding: 30px 22px 22px;
    border-right: none;
    border-bottom: 1px solid var(--rule);
  }
  .brand h1 { font-size: 22px; }
  .nav { flex-direction: row; flex-wrap: wrap; margin-top: 22px; gap: 0 20px; }
  .nav a {
    margin-left: 0;
    padding: 5px 0;
    border-left: none;
    border-bottom: 2px solid transparent;
    font-size: 14px;
  }
  .nav a.active { border-left: none; border-bottom-color: var(--wine); }
  .side-foot { display: none; }
  .search {
    margin-top: 16px;
    max-width: 360px;
  }
  .suggest { max-height: 260px; }
  .result-head h1 { font-size: 24px; }
  .main { margin-left: 0; padding: 28px 22px 0; }
  .masthead { padding: 56px 0 12px; }
  .masthead h1 { font-size: 36px; letter-spacing: 0.12em; }
  .masthead p { font-size: 16px; }
  .group { margin-top: 52px; }
  .grid { grid-template-columns: repeat(auto-fill, minmax(152px, 1fr)); }
  .card { min-height: 150px; padding: 14px 14px 16px; }
  .card .face { padding: 4px; margin-bottom: 13px; }
  .card .en { font-size: 17px; }
  .d-head { grid-template-columns: 1fr; gap: 26px; }
  .d-portrait { width: 148px; }
  .d-head h1 { font-size: 34px; }
  .d-head .d-en { font-size: 18px; }
  .d-body { grid-template-columns: 1fr; gap: 44px; }
  .lede { font-size: 18px; }
  .work { grid-template-columns: 1fr auto; gap: 6px 16px; }
  .work .wz { grid-column: 1; }
  .work .wa { grid-row: 1; grid-column: 2; }
}
"""

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>英美文学 · English &amp; American Literature</title>
<meta name="description" content="英美文学作家名录：按流派分类，中英双语生平、名言与代表作，附 Project Gutenberg 原文链接。">
<style>__CSS__</style>
</head>
<body>

<aside class="sidebar">
  <a class="brand" href="#/">
    <h1>英美文学</h1>
  </a>
  <div class="search" id="search">
    <input type="search" id="q" placeholder="搜索作家或流派" autocomplete="off" spellcheck="false" aria-label="搜索作家或流派">
    <span class="key">/</span>
    <button class="clear" id="qclear" type="button" aria-label="清空">&times;</button>
  </div>
  <nav class="nav" id="nav">
    <a href="#/" data-school="">全部作家</a>
__NAV__
  </nav>
  <div class="side-foot">
    __COUNT__ 位作家<br>
    代表作链接至 Project Gutenberg
  </div></aside>

<div class="suggest" id="suggest" role="listbox"></div>

<main class="main" id="app"></main>

<script id="data" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById("data").textContent);
const AUTHORS = DATA.authors;
const SCHOOLS = DATA.schools;
const app = document.getElementById("app");
const nav = document.getElementById("nav");

const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const schoolOf = key => SCHOOLS.find(s => s.key === key) || {zh:"", en:""};

function setActive(key) {
  nav.querySelectorAll("a").forEach(a => {
    a.classList.toggle("active", a.dataset.school === key);
  });
}

function card(a, q) {
  const face = a.img
    ? `<img class="face" src="${a.img}" alt="${esc(a.zh)}">`
    : `<span class="face empty"></span>`;
  const year = a.years;
  return `<a class="card" href="#/${esc(a.slug)}">
  ${face}
  <p class="en">${q ? hl(a.en, q) : esc(a.en)}</p>
  <p class="zh">${q ? hl(a.zh, q) : esc(a.zh)}</p>
  <p class="yrs">${esc(year)}</p>
</a>`;
}

function section(key, list, q) {
  const s = schoolOf(key);
  return `<section class="group">
    <h2 class="group-title">${esc(s.zh)}</h2>
    <div class="grid">${list.map(a => card(a, q)).join("")}</div>
  </section>`;
}

/* ---------------- 检索 ---------------- */

// 全角转半角、去音符、统一小写：
// 「Brontë」与「Bronte」、「奥斯汀」与「奥斯汀」、全角空格都能命中
function norm(s) {
  return String(s).toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[\uff01-\uff5e]/g, c => String.fromCharCode(c.charCodeAt(0) - 0xfee0))
    .replace(/\u3000/g, " ")
    .replace(/[.\u00b7\u2022\u30fb\u2027]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

// 多种写法都算命中：Jane Austen / Austen / 简·奥斯汀 / 奥斯汀 / 浪漫主义
function keys(a) {
  const s = schoolOf(a.school);
  const parts = a.zh.split(/[·‧・•]/);
  return [
    a.en,
    a.zh,
    parts.join(""),                 // 简奥斯汀
    parts[parts.length - 1],        // 姓氏：奥斯汀
    parts[0],                       // 名：简
    s.zh, s.en,                     // 流派中英文
    a.years,
  ].map(norm);
}

function searchAll(raw) {
  const q = norm(raw);
  if (!q) return [];
  const terms = q.split(" ").filter(Boolean);
  return AUTHORS.filter(a => {
    const hay = keys(a).join(" ");
    return terms.every(t => hay.indexOf(t) > -1);
  });
}

// 把命中的片段包进 <mark>，其余照常转义
function hl(text, raw) {
  const q = norm(raw);
  if (!q) return esc(text);
  const terms = q.split(" ").filter(Boolean)
    .sort((x, y) => y.length - x.length);
  if (!terms.length) return esc(text);

  // 逐字符拆成「基字母 + 附加符号」，下标与原文一一对应。
  // 不能把整串直接 NFD：Brontë 会多出一个组合字符，后面的下标全错位。
  const base = [];
  for (const ch of String(text)) {
    base.push(ch.normalize("NFD")[0].toLowerCase());
  }
  const flat = base.join("");

  // 记下所有命中区间，最后合并；不能用逐字符标记，
  // 短词会在别的单词里撞出假匹配（搜索 "t s" 时 Eliot 的 t 会被点亮）
  const spans = [];
  terms.forEach(t => {
    let from = 0;
    while (true) {
      const at = flat.indexOf(t, from);
      if (at < 0) break;
      spans.push([at, at + t.length]);
      from = at + t.length;
    }
  });
  if (!spans.length) return esc(text);

  spans.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
  const merged = [];
  spans.forEach(s => {
    const last = merged[merged.length - 1];
    if (last && s[0] <= last[1]) last[1] = Math.max(last[1], s[1]);
    else merged.push(s.slice());
  });

  // 按原文切分，保留重音字符的原貌
  const chars = Array.from(String(text));
  const out = [];
  let cursor = 0;
  merged.forEach(([a, b]) => {
    out.push(esc(chars.slice(cursor, a).join("")));
    out.push(`<mark>${esc(chars.slice(a, b).join(""))}</mark>`);
    cursor = b;
  });
  out.push(esc(chars.slice(cursor).join("")));
  return out.join("");
}

/* ---------------- 搜索栏交互 ---------------- */

const searchBox = document.getElementById("search");
const qInput = document.getElementById("q");
const suggestBox = document.getElementById("suggest");
let sugIndex = -1;

function openSuggest() {
  const r = qInput.getBoundingClientRect();
  suggestBox.style.left = (r.left + window.scrollX) + "px";
  suggestBox.style.top = (r.bottom + window.scrollY + 5) + "px";
  suggestBox.style.width = Math.max(r.width, 268) + "px";
  suggestBox.classList.add("on");
}

function closeSuggest() {
  suggestBox.classList.remove("on");
  suggestBox.innerHTML = "";
  sugIndex = -1;
}

function renderSuggest(raw) {
  const q = norm(raw);
  searchBox.classList.toggle("filled", raw.length > 0);

  if (!q) { closeSuggest(); return; }

  const hits = searchAll(raw).slice(0, 7);

  if (!hits.length) {
    suggestBox.innerHTML = `<div class="s-none">没有匹配的作家</div>`;
    openSuggest();
    sugIndex = -1;
    return;
  }

  suggestBox.innerHTML = hits.map(a => `
    <a href="#/search/${encodeURIComponent(raw.trim())}" data-go="${esc(a.slug)}">
      <span class="s-en">${hl(a.en, raw)}</span>
      <span class="s-zh">${hl(a.zh, raw)} · ${esc(schoolOf(a.school).zh)}</span>
    </a>`).join("");
  openSuggest();
  sugIndex = -1;
}

window.addEventListener("resize", () => {
  if (suggestBox.classList.contains("on")) openSuggest();
});

// hash 没变化时浏览器不发 hashchange，这里手动兜一次
// 内部一律用「#/xxx」的写法，不是「#xxx」
function go(hash) {
  let target = String(hash).replace(/^#?/, "#");
  if (target.charAt(1) !== "/") target = "#/" + target.slice(1);
  if (location.hash === target) { route(); return; }
  location.hash = target;
}

qInput.addEventListener("input", () => renderSuggest(qInput.value));

qInput.addEventListener("focus", () => {
  if (qInput.value.trim()) renderSuggest(qInput.value);
});

// 方向键在建议里移动，回车进入高亮项，否则跳到结果页
qInput.addEventListener("keydown", e => {
  const items = suggestBox.querySelectorAll("a");

  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    if (!items.length) return;
    e.preventDefault();
    sugIndex += e.key === "ArrowDown" ? 1 : -1;
    if (sugIndex < 0) sugIndex = items.length - 1;
    if (sugIndex >= items.length) sugIndex = 0;
    items.forEach((a, i) => a.classList.toggle("on", i === sugIndex));
    items[sugIndex].scrollIntoView({ block: "nearest" });
    return;
  }

  if (e.key === "Enter") {
    e.preventDefault();
    if (sugIndex > -1 && items[sugIndex]) {
      go(items[sugIndex].dataset.go);
    } else if (qInput.value.trim()) {
      go("#/search/" + encodeURIComponent(qInput.value.trim()));
    }
    qInput.blur();
    closeSuggest();
    return;
  }

  if (e.key === "Escape") {
    closeSuggest();
    qInput.blur();
  }
});

// 鼠标点建议项：直接进详情，不必先看结果页
suggestBox.addEventListener("click", e => {
  const a = e.target.closest("a");
  if (!a) return;
  e.preventDefault();
  go(a.dataset.go);
  qInput.blur();
  closeSuggest();
});

document.getElementById("qclear").addEventListener("click", () => {
  qInput.value = "";
  searchBox.classList.remove("filled");
  closeSuggest();
  qInput.focus();
});

document.addEventListener("click", e => {
  if (!searchBox.contains(e.target) && !suggestBox.contains(e.target)) closeSuggest();
});

// 按「/」聚焦搜索框，像 Gutenberg 和 GitHub 那样
document.addEventListener("keydown", e => {
  if (e.key !== "/" || e.ctrlKey || e.metaKey) return;
  const tag = (document.activeElement && document.activeElement.tagName) || "";
  if (tag === "INPUT" || tag === "TEXTAREA") return;
  e.preventDefault();
  qInput.focus();
  qInput.select();
});

/* ---------------- 视图 ---------------- */

function results(raw) {
  const list = searchAll(raw);

  const body = list.length
    ? SCHOOLS.map(s => {
        const sub = list.filter(a => a.school === s.key);
        return sub.length ? section(s.key, sub, raw) : "";
      }).join("")
    : `<div class="empty">
         没有找到与「${esc(raw)}」相关的作家。<br>
         试试输入英文名、中文名或流派名称。
       </div>`;

  app.innerHTML = `
    <div class="results">
      <div class="result-head">
        <h1>搜索结果</h1>
        <span class="count">「${esc(raw)}」· 共 ${list.length} 位</span>
        <a class="reset" href="#/">回到全部作家</a>
      </div>
      ${body}
      <footer class="foot">
        <span>在 ${AUTHORS.length} 位作家中检索</span>
      </footer>
    </div>`;

  setActive("");
  document.title = "搜索：" + raw + " · 英美文学";
  window.scrollTo(0, 0);
}

function home(filter) {
  let body = "";
  if (filter) {
    const list = AUTHORS.filter(a => a.school === filter);
    body = section(filter, list);
  } else {
    body = SCHOOLS.map(s => {
      const list = AUTHORS.filter(a => a.school === s.key);
      return list.length ? section(s.key, list) : "";
    }).join("");
  }

  app.innerHTML = `
    ${body}
    <footer class="foot">
      <span>共 ${AUTHORS.length} 位作家，按流派排列</span>
    </footer>`;

  setActive(filter || "");
  document.title = filter
    ? schoolOf(filter).zh + " · 英美文学"
    : "英美文学 · English & American Literature";
}

function detail(a) {
  const s = schoolOf(a.school);

  const paras = a.bio.map((p, i) => `
    <div class="para">
      <p class="zh">${esc(p)}</p>
      <p class="en">${esc((a.bioEn && a.bioEn[i]) || "")}</p>
    </div>`).join("");

  const works = a.works.map(w => `
    <a class="work" href="${esc(w.url)}" target="_blank" rel="noopener">
      <span class="wt">${esc(w.title)}</span>
      <span class="wz">${esc(w.zh)} · ${esc(w.year)}</span>
      <span class="wa">&nearr;</span>
    </a>`).join("");

  app.innerHTML = `
    <div class="detail">
      <a class="back" href="#/">&larr; 返回</a>

      <header class="d-head">
        <div class="d-text">
          <h1>${esc(a.zh)}</h1>
          <p class="d-facts">${esc(a.years)} · ${esc(a.nation)} · ${esc(s.zh)}</p>
        </div>
        <figure class="d-portrait">
          ${a.img ? `<img src="${a.img}" alt="${esc(a.zh)}">` : ""}
          <figcaption>${esc(a.imgNote || "")}</figcaption>
        </figure>
      </header>

      <div class="d-body">
        <div>
          <h3 class="label">生平</h3>
          <p class="lede">${esc(a.tagline)}</p>
          <p class="lede-en">${esc(a.taglineEn)}</p>
          ${paras}
        </div>
        <aside class="rail">
          <section>
            <h3>名言</h3>
            <blockquote class="quote">${esc(a.quote.text)}</blockquote>
            <cite class="cite">${esc(a.quote.source)}</cite>
          </section>
          <section>
            <h3>信息</h3>
            <p class="rail-item">英文名<br><em>${esc(a.en)}</em></p>
            <p class="rail-item">流派<br>${esc(s.zh)}</p>
          </section>
        </aside>
      </div>

      <section class="works">
        <h3>代表作</h3>
        ${works}
      </section>

      <footer class="foot">
        <span>${esc(a.zh)} · ${esc(a.years)}</span>
        <span>Project Gutenberg</span>
      </footer>
    </div>`;

  setActive(a.school);
  document.title = a.zh + " · " + a.en;
  window.scrollTo(0, 0);
}

function syncSearch(h) {
  // 详情页和首页不动搜索框，免得用户输了字就被清掉
  if (h.indexOf("search/") === 0) {
    const q = h.slice(7);
    if (qInput.value !== q) {
      qInput.value = q;
      searchBox.classList.add("filled");
    }
  }
  if (h === "") {
    qInput.value = "";
    searchBox.classList.remove("filled");
    closeSuggest();
  }
}

function route() {
  const h = decodeURIComponent(location.hash.replace(/^#\/?/, ""));

  syncSearch(h);

  if (h === "") { home(null); return; }

  if (h.indexOf("search/") === 0) { results(h.slice(7)); return; }

  if (h.indexOf("school/") === 0) { home(h.slice(7)); return; }

  const found = AUTHORS.find(a => a.slug === h);
  if (found) detail(found); else home(null);
}

window.addEventListener("hashchange", route);
route();
</script>
</body>
</html>
"""


def build() -> str:
    zh = json.loads(DATA_ZH.read_text(encoding="utf-8"))
    en = json.loads(DATA_EN.read_text(encoding="utf-8"))
    imgs = json.loads(DATA_IMG.read_text(encoding="utf-8")) if DATA_IMG.exists() else {}

    authors = []
    for a in zh["authors"]:
        extra = en.get(a["slug"], {})
        authors.append({
            "slug": a["slug"],
            "zh": a["zh"],
            "en": a["en"],
            "years": a["years"],
            "nation": a["nation"],
            "school": a["school"],
            "tagline": a["tagline"],
            "taglineEn": extra.get("tagline_en", ""),
            "bio": a["bio"],
            "bioEn": extra.get("bio_en", []),
            "quote": a["quote"],
            "img": imgs.get(a["slug"], ""),
            "imgNote": IMG_NOTE.get(a["slug"], ""),
            "works": [
                {
                    "title": w["title"],
                    "zh": w.get("zh", ""),
                    "year": w["year"],
                    "url": gutenberg_url(w["query"]),
                }
                for w in a["works"]
            ],
        })

    nav = "\n".join(
        f'    <a href="#/school/{s["key"]}" data-school="{s["key"]}">{s["zh"]}</a>'
        for s in zh["schools"]
    )

    payload = json.dumps(
        {"schools": zh["schools"], "authors": authors},
        ensure_ascii=False,
        separators=(",", ":"),
    )

    html = (HTML
            .replace("__CSS__", CSS)
            .replace("__NAV__", nav)
            .replace("__COUNT__", str(len(authors)))
            .replace("__DATA__", payload))
    return html


def main() -> None:
    html = build()
    OUT.write_text(html, encoding="utf-8")

    legacy = ROOT / "authors"
    if legacy.exists():
        for f in legacy.glob("*.html"):
            f.unlink()
        legacy.rmdir()

    print(f"生成完成：{OUT}")
    print(f"体积：{OUT.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
