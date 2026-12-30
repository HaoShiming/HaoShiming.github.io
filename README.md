# 郝士铭 Kevin Hao — Law, measured.

云南大学法学院助理教授郝士铭的中英双语个人学术网站。纯静态站点，无第三方追踪、无外部 CDN；字体、图片、脚本与论文 PDF 全部本地化。

- **线上地址**：<https://haoshiming.github.io/>
- **代码仓库**：<https://github.com/HaoShiming/HaoShiming.github.io>
- **托管方式**：GitHub Pages（`main` 分支根目录，已强制 HTTPS）

## 站点结构

六个独立页面（点击主导航跳转，不再依赖单页滚动）：

| 页面 | 文件 | 内容 |
| --- | --- | --- |
| 首页 | `index.html` | 首屏、五个入口卡片、三篇代表作、联系引导 |
| 关于 | `about.html` | 个人简介、研究主张、教育与任职时间线、办公室与邮箱 |
| 研究 | `research.html` | 研究版图：四个方向的图示卡片、“从问题到制度”研究闭环 |
| 论文 | `publications.html` | 15 篇论文（3 英文 + 12 中文），可按语言筛选，附导读 / PDF / DOI |
| 服务 | `service.html` | PLOS ONE 学术编辑与匿名审稿 |
| 联系 | `contact.html` | 邮箱一键复制、学术主页、办公室地址与到访信息（邮编 650500） |

每篇论文另有独立的中英文专栏页 `papers/<slug>.html`：按 **问题 → 研究方法 → 模型和计算 → 结论 → 意义和创新** 五节展开，配有原创 SVG 图示与数据表，并可打开原文 PDF。

- **办公室**：昆明市呈贡区大学城东外环南路，云南大学呈贡校区法学院 2115 室，邮编 650500
- **邮箱**：<haoshiming@ynu.edu.cn>

## 预览

直接双击任意 `.html` 可查看首页，但论文 PDF 与相对路径在各页面间跳转更推荐本地服务器：

```bash
python3 -m http.server 8000
```

打开 `http://localhost:8000`。右上角 **中 / EN** 一键切换语言，选择写入浏览器 `localStorage`，也可用 `?lang=en` / `?lang=zh` 直接指定。

## 目录结构

```text
.
├── index.html / about.html / research.html / publications.html / service.html / contact.html
├── papers/                        # 15 篇论文的中英文专栏页
├── content/papers.json            # 论文元数据、双语简介、图表数据（单一数据源）
├── scripts/
│   ├── build_site.py              # 生成全部 HTML 与 sitemap.xml
│   ├── figures.py                 # 15 幅原创 SVG 图示（中英双语）
│   └── partials/                  # 首页首屏、研究卡片等 HTML 片段
├── assets/
│   ├── css/style.css              # 视觉系统、排版、响应式与动效
│   ├── css/pages.css              # 多页面页头、专栏、表格与附录样式
│   ├── js/main.js                 # 语言切换、菜单、滚动进度、筛选、复制邮箱、滚动显现
│   ├── fonts/                     # 自托管字体（Fraunces / Manrope / IBM Plex Mono）
│   ├── img/kevin-hao.webp|jpg     # 肖像（WebP + JPEG 回退）
│   ├── papers/                    # 14 篇论文原文 PDF（P.08 待补）
│   ├── apple-touch-icon.png       # iOS 主屏幕图标
│   └── favicon.svg                # 朱砂印“郝”字标
├── robots.txt / sitemap.xml       # 21 个可索引 URL
├── 4d7228f8…21b9.txt              # IndexNow 验证文件
├── README.md
├── .nojekyll                      # 避免 Jekyll 处理静态资源
└── .gitignore
```

## 改稿方式

页面由生成脚本产出，**请改 `content/papers.json` 与 `scripts/`，再重新生成**，不要直接改根目录 HTML（会被覆盖）：

```bash
# 改完后重新生成全部页面
python3 scripts/build_site.py
```

- **论文信息**：`content/papers.json` 中每篇含 `title_zh/title_en`、`authors_zh/authors_en`、`author_list`、`venue_*`、`doi`、`pdf`，以及 `one_line_*`、`sections.{problem,methods,model,results,significance}.{zh,en}`、`table`。
- **专栏图示**：`scripts/figures.py` 中每个 `fig_Pxx(lang)` 返回一段 SVG；文案随中英文切换。
- **论文 PDF**：把新 PDF 放入 `assets/papers/`，并在 `content/papers.json` 的 `pdf` 字段写入相对路径；`P.08` 目前显示“PDF 原文待补充”。
- **首页与其它页面文案**：`scripts/build_site.py` 中对应 `build_home()`、`build_about()` 等函数。
- **配色与字号**：`assets/css/style.css` 顶部 `:root` 变量。
- **缓存**：改动 CSS / JS 后，把 `scripts/build_site.py` 顶部的 `VERSION` 加一（例如 `20261230d`），再运行生成脚本。

## 部署与更新

```bash
git add -A
git commit -m "Add paper companions and multipage navigation"
git push
```

GitHub Pages 通常 1–3 分钟内自动重建。也可在 **Cloudflare Pages / Netlify / Vercel** 部署：构建命令留空，输出目录填 `/`；`.nojekyll` 已就位。国内服务器绑定独立域名需先完成 ICP 备案。

## 关于正式域名

- `haoshiming.com` 目前由第三方持有（注册于 2013-10-21，注册商为阿里云，注册人省份为山西，到期日 2027-10-21），**不在郝老师名下，不能直接绑定**。
- `haoshiming.cn` 属于“阜阳好视明亮光学科技有限公司”，同样不可用。
- 可注册的备选：`haoshiming.org`、`haoshiming.me`、`haoshiming.io`、`haoshiming.net`。
- 若日后拿到正式域名：在仓库 **Settings → Pages → Custom domain** 填入域名并按提示配置 DNS，同时把 `scripts/build_site.py` 顶部的 `SITE` 常量改成新域名、重新生成（会同步更新全部 canonical、`og:url`、`sitemap.xml`），最后重新向 IndexNow 提交。

## 搜索引擎收录

- 每个页面都有独立 `<title>`、`description`、`canonical`、`og:*`、`twitter:*`。
- 结构化数据：全站 `WebSite` + `Person` + `WebPage`；论文专栏页另有 `ScholarlyArticle` 与 `BreadcrumbList`。
- `robots.txt` 允许抓取；`sitemap.xml` 列出 21 个页面；IndexNow 已在部署后提交（Bing 等）。
- 建议用本人账号在 Google Search Console、Bing Webmaster Tools、百度搜索资源平台验证站点并提交 sitemap，以加快收录。

## 字体许可

见 `assets/fonts/LICENSE.md`。Fraunces、Manrope、IBM Plex Mono 均为 SIL Open Font License 1.1，可随站点免费分发与自托管。
