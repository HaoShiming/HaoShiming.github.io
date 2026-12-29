# 郝士铭 Kevin Hao — Law, measured.

云南大学法学院助理教授郝士铭的中英双语个人学术网站。纯静态站点，无构建步骤、无第三方追踪、无外部 CDN 依赖；字体、图片与脚本全部本地化。

- **线上地址**：<https://haoshiming.github.io/>
- **代码仓库**：<https://github.com/HaoShiming/HaoShiming.github.io>
- **托管方式**：GitHub Pages（`main` 分支根目录，已强制 HTTPS）

## 预览

直接双击 `index.html`，或在项目目录执行：

```bash
python3 -m http.server 8000
```

然后访问 `http://localhost:8000`。

中英文切换按钮位于右上角；选择会写入浏览器 `localStorage`，也可用 `?lang=en` 或 `?lang=zh` 直接指定语言。

## 目录结构

```text
.
├── index.html                 # 所有页面内容（语义化 HTML，15 篇论文均为静态节点）
├── assets/
│   ├── css/style.css          # 视觉系统、排版、响应式与动效
│   ├── js/main.js             # 语言切换、菜单、滚动进度、筛选、复制邮箱
│   ├── fonts/                 # 自托管字体（Fraunces / Manrope / IBM Plex Mono）
│   ├── img/kevin-hao.webp     # 肖像（WebP）
│   ├── img/kevin-hao.jpg      # 肖像（JPEG 回退）
│   ├── apple-touch-icon.png   # iOS 主屏幕图标
│   └── favicon.svg            # 朱砂印“郝”字标
├── robots.txt                 # 允许搜索引擎抓取并指向 sitemap
├── sitemap.xml                # 站点地图（https://haoshiming.github.io/）
├── 4d7228f8…21b9.txt          # IndexNow 验证文件（Bing 等搜索引擎提交用）
├── README.md
├── .nojekyll                  # 避免 Jekyll 处理静态资源
└── .gitignore
```

## 设计说明

- **概念**：把学术主页做成一份“研究简报 / 档案”（research broadsheet），而不是常见的 sidebar 简历模板。核心口号是 **“以数理，问法理。/ Law, measured.”**
- **色彩**：宣纸 `#F3EEE4`、墨 `#171512`、朱砂 `#C9482F`、松绿 `#153B33`、灰绿 `#D8DFCC`。
- **字体**：英文标题 Fraunces（可变衬线，斜体用于强调），英文正文 Manrope，标签与数字 IBM Plex Mono；中文标题使用系统宋体（Songti SC / 思源宋体 / SimSun），正文使用系统黑体（PingFang SC / 微软雅黑）。
- **首屏**：大字标题 + 肖像 + 示意性“阈值识别”图（图中已标注 *Schematic — not empirical data / 示意，非实证数据*，不冒充真实数据）。
- **研究版图**：四张不同底色的方向卡片，各配一幅手绘式 SVG 图示（阈值跳跃、最优专利期限、ARMA 预测、量定断点）。
- **论文**：15 篇全部静态列出，可按 全部 / English / 中文 筛选；中文论文在英文模式下切换为英文题名并保留中文原题，英文论文在中英文模式下均保持英文。
- **可访问性**：语义化标题层级、跳转主内容链接、键盘可见焦点、`aria-pressed` / `aria-expanded` / `aria-live`、支持 `prefers-reduced-motion` 与打印样式。

## 如何更新内容

### 新增一篇论文

在 `index.html` 的 `<div class="pub-list" id="pubList">` 内复制一条 `<article class="pub ...">`：

1. 递增 `P.xx` 编号，并更新顶部 `pubCount` 与筛选按钮上的计数、首屏统计数字；
2. 英文论文设 `data-kind="en"`，中文论文设 `data-kind="zh"`；
3. 中文论文的标题与英文题名分别放在 `<span data-lang="zh">` 与 `<span data-lang="en">` 中（`h3` 内为当前语言主标题，`.pub-alt` 内为另一种语言）；
4. 如有 DOI，将 `doi-link` 的 `href` 改为 `https://doi.org/...`。

### 修改个人信息

- 简介、研究版图、服务与联系方式：全部在 `index.html` 对应 section 中直接修改；
- 浏览器标题与分享描述：`index.html` 头部 `<title>`、`meta name="description"` 以及 `assets/js/main.js` 顶部的 `COPY` 对象；
- 照片：替换 `assets/img/kevin-hao.webp` 与 `kevin-hao.jpg`（同时保持 `width="864" height="1152"` 或同步修改属性）；
- 配色与字号：`assets/css/style.css` 顶部 `:root` 变量。

## 部署与更新

当前通过 **GitHub Pages** 发布：仓库 `HaoShiming/HaoShiming.github.io` 的 `main` 分支根目录，已开启 HTTPS 强制跳转。

更新网站只需提交并推送：

```bash
git add -A
git commit -m "Update publications"
git push
```

GitHub Pages 通常会在 1–3 分钟内自动重新构建；也可以在仓库的 **Actions → pages build and deployment** 中查看进度。

其他可选托管（无需改动站点代码）：

- **Cloudflare Pages / Netlify / Vercel**：构建命令留空，输出目录填 `/`。
- **国内服务器 / 对象存储**：上传整个目录；使用中国内地主机绑定独立域名时需先完成 ICP 备案。

## 搜索引擎收录

站内 SEO 配置已就位：

- `<link rel="canonical">`、`og:*`、`twitter:*` 与 `Person` 结构化数据均指向 `https://haoshiming.github.io/`；
- `robots.txt` 允许抓取并声明 sitemap；`sitemap.xml` 已提交至 IndexNow（2026-12-29 返回 HTTP 202，覆盖 Bing 等）；
- 页面为纯静态 HTML，15 篇论文与全部简介均在源码中，不依赖 JavaScript 才能被读取。

建议后续用您的账号在 **Google Search Console、Bing Webmaster Tools、百度搜索资源平台**完成站点验证并再次提交 sitemap，可加快收录；搜索引擎通常需要数天至数周完成抓取与索引。

> 未来若绑定独立域名（如 `haoshiming.org`）：需在仓库 Settings → Pages 填写 Custom domain 并添加 DNS 记录，同时把 `index.html`、`robots.txt`、`sitemap.xml` 中的 `https://haoshiming.github.io` 全部替换为新域名，再重新向 IndexNow 提交。

## 字体许可

见 `assets/fonts/LICENSE.md`。三款字体均为 SIL Open Font License 1.1，可随站点免费分发与自托管。
