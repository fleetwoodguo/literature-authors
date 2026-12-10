# 英美文学作家名录 · Literature Authors

「大语言模型与应用」课程个人项目。一个单文件的英美文学作家站点：56 位作家，按七个流派编排，每人一页双语生平、标注出处的名言，代表作直接链到 Project Gutenberg 读原文。

> 在线地址：`https://<你的用户名>.github.io/literature-authors/`
> （首次部署后把这行换成你自己的地址）

**仓库根目录就是站点源码**，没有嵌套子目录，克隆下来 `python build.py` 就能跑。

---

## 项目简介

英语专业读英美文学，作家、流派、代表作、生卒年散落在教材、选集、维基的各个角落。想弄清「这个人属于哪个时期」「他的代表作哪本能免费读」，往往要开三四个页面拼。

这个站点把这件事收成一页：**按流派归类 → 点开看人 → 点作品读原文**。中英双语，因为读文学史时中文更顺，查原文时英文更准。

## 功能介绍

| | |
|---|---|
| **检索** | 侧栏顶部搜索框，输入即筛选，下拉最多 7 条建议；`↑↓` 选择，`Enter` 打开，`/` 全局聚焦 |
| **流派导航** | 七个时期各 8 位：中世纪与文艺复兴、启蒙与十八世纪、浪漫主义、维多利亚、现代主义、美国浪漫主义、美国现实主义 |
| **作家页** | 肖像、一句话定位（中英）、生平（中文段落下附英文）、名言（标注作品与章节）、代表作 |
| **读原文** | 每部作品链到 Project Gutenberg |
| **离线可用** | 双击 `index.html` 即开，无服务器、无构建步骤、无第三方依赖 |

### 检索支持哪些写法

| 输入 | 为什么命中 |
|---|---|
| `austen` · `Austen` · `AUSTEN` · `ＡＵＳＴＥＮ` | 英文姓，不分大小写，全角折半 |
| `jane aust` | 空格分词，每个词都必须命中 |
| `简·奥斯汀` · `简奥斯汀` · `奥斯汀` | 中文全名、去掉间隔号、只输姓 |
| `浪漫主义` · `romantic` · `realism` | 流派中英文，返回整个流派 |
| `Brontë` · `Bronte` | 重音字母可省略 |

点建议直接进作家页；只按回车进结果页，按流派分组、命中的字标酒红。

## 运行说明

```bash
python build.py
```

生成 `index.html`，Python 3.8+ 即可，无需 `pip install` 任何东西。

生成后直接双击 `index.html`；或起本地服务预览：

```bash
python -m http.server 8000
# 浏览器打开 http://localhost:8000
```

## 目录结构

```
literature-authors/
├── data/
│   ├── authors.json     中文内容：作家、流派、生平、名言、作品
│   ├── en.json          英文内容：定位句、生平
│   └── images.json      肖像，base64，按 slug 索引
├── .github/workflows/
│   └── deploy.yml       每次 push 自动重建并发布
├── build.py             生成脚本
├── index.html           生成物：整个站点在这一个文件里
├── LICENSE
└── README.md
```

内容与呈现分离。改文字只动 `data/` 下的 JSON，再跑一次 `build.py`；推上去 workflow 也会自动重建。

三个路由：`#/` 全部作家 · `#/school/<key>` 单个流派 · `#/search/<关键词>` 搜索结果。

## 部署到 GitHub Pages

### 第一步：建仓库并推送

1. 在 GitHub 新建仓库，**不要**勾选 Add a README / .gitignore / license（仓库要空的）。
2. 在本目录下打开终端：

```bash
git init
git add .
git commit -m "Add English & American literature authors site"
git branch -M main
git remote add origin https://github.com/<你的用户名>/literature-authors.git
git push -u origin main
```

### 第二步：打开 Pages

仓库页 → **Settings → Pages → Build and deployment**

- **Source 选 `GitHub Actions`**（不是 `Deploy from a branch`）

仓库自带 `.github/workflows/deploy.yml`，每次 push 会自动跑 `python build.py` 并把结果发布出去，改了 `data/*.json` 不用本机重新构建。

### 第三步：等绿灯

打开 **Actions** 标签页，等任务变绿（约一分钟）。站点出现在：

```
https://<你的用户名>.github.io/literature-authors/
```

### 不想用命令行

装 [GitHub Desktop](https://desktop.github.com/) → `File → Add local repository` 选中本目录 → `Publish repository`（取消勾选 Keep this code private）→ 再回网页做第二步。

## 常见故障

| 现象 | 原因 | 处理 |
|---|---|---|
| 地址 404 | Pages 没开，或分支/目录选错 | Settings → Pages，确认分支 `main`、目录 `/ (root)` |
| Actions 里红叉 | Source 选成了 Deploy from a branch，或 Actions 权限不足 | Pages 的 Source 改回 `GitHub Actions`；再查 Settings → Actions → General → Workflow permissions |
| 页面能开但点人名没反应 | 浏览器缓存了旧版本 | `Ctrl + F5` 强刷 |
| 肖像全没了 | 手改过 `index.html`，破坏了内联的 base64 | 重跑 `python build.py`，别手改生成物 |
| push 被拒 `remote contains work you do not have` | 建仓库时勾了 README | `git pull --rebase origin main` 后再 push |

## 几个设计取舍

**为什么做成单文件。** 最初是「首页 + 每人一个 HTML」，部署到静态托管后点人名会因为相对路径失效而空白。改成把样式、数据、肖像、脚本全部内联，用 hash 路由页内切换，这个故障从根上消失。代价是文件 1.8 MB，其中 1.7 MB 是 56 张肖像。

**为什么代表作链到 Gutenberg 检索页而不是 ebook 编号。** 编号写错会静默跳到不相干的书，页面上看不出来。检索链接多一次点击，但永远不会指错。要改成直链，在 `data/authors.json` 给作品加 `gid` 字段，再改 `build.py` 的 `gutenberg_url()`。

**为什么检索只搜名字和流派，不搜全文。** 全文检索会让每一个结果看起来都相关。范围收窄，命中才可信。要扩，在 `build.py` 的 `keys()` 里加一项即可。

**肖像从哪来。** 全部是 Wikimedia Commons 公有领域文件，压到 380px 宽再转 base64 内联。优先生前肖像或权威馆藏本（夏洛蒂·勃朗特用 George Richmond 1850 年粉笔画，拜伦用 Thomas Phillips 1813 年油画）。托马斯·马洛礼没有传世肖像，用《亚瑟王之死》温彻斯特手稿书页并在图注标明——不臆造。

## 内容说明

生平和作品年份依据通行文学史资料，只写能核实的事实；不确定的细节（如笛福的确切生年）标「约」。

名言全部标出处（作品与章、幕、节），只收录能核对的原文，不做意译改写冒充引文。

## 许可

代码与中文/英文文本：MIT。肖像不适用 MIT，仍属公有领域，各自来源见 Wikimedia Commons 对应文件页。
