# Yonghao Yang — Academic Homepage

杨永豪的双语学术个人主页。网站由 JSON 数据生成静态 HTML，使用原生 CSS 和少量 JavaScript 增强交互；无需框架、后端或线上构建服务，可直接部署到 GitHub Pages。

Live: <https://miracleyang.com>

## 内容与结构

- **About**：当前身份、研究兴趣与个人介绍
- **Research**：研究训练、独立学习、预印本及拟开展的本科毕设
- **Projects**：精选公开代码与共享学习资源
- **Education & Awards**：教育背景与精选荣誉
- **Notes**：独立静态 URL 的双语随笔，支持 Markdown 与数学公式
- **CV**：最新英文简历 PDF

核心正文直接存在于 HTML 中，爬虫和阅读器无需执行 JavaScript 即可读取。JavaScript 仅负责主题、移动导航、当前栏目高亮和旧地址跳转。

## 生成与本地预览

修改 `database/*.json` 后，在项目根目录运行：

```bash
python3 scripts/build_static.py
python3 -m http.server 8000
```

访问 <http://localhost:8000>。生成脚本仅使用 Python 标准库，不需要安装依赖。

**`index.html`、`zh/`、`notes/`、`note.html`、`feed*.xml` 和 `sitemap.xml` 都是生成文件，请勿直接手动修改；应修改 JSON 或生成脚本后重新生成。**

## 目录

```text
.
├─ index.html                  # 生成的英文主页
├─ zh/                         # 生成的中文主页与中文随笔
├─ notes/                      # 生成的英文独立随笔页
├─ note.html                   # 旧文章地址兼容跳转
├─ scripts/build_static.py      # 静态页面、sitemap 与 RSS 生成器
├─ assets/share-cover.png       # 1200 × 630 分享封面
├─ database/
│  ├─ site.json                # 个人信息、教育、奖项与 CV 路径
│  ├─ research.json            # 研究经历与预印本
│  ├─ projects.json            # 精选项目
│  ├─ notes.json               # 双语随笔
│  └─ documents/               # CV PDF
├─ style/
│  ├─ academic.css             # 共享样式、深浅主题与响应式布局
│  └─ academic.js              # 主题、导航与当前栏目交互
├─ feed.xml                    # 英文 RSS
├─ feed.zh.xml                 # 中文 RSS
├─ sitemap.xml                 # 中英文页面及 hreflang
├─ robots.txt
└─ CNAME                       # GitHub Pages 自定义域
```

## 页面地址

| 内容 | 英文 | 中文 |
|---|---|---|
| 主页 | `/` | `/zh/` |
| 随笔 | `/notes/your-note-slug/` | `/zh/notes/your-note-slug/` |

新增随笔时，在 `database/notes.json` 中添加唯一 `slug`，然后重新运行生成脚本。旧的 `note.html?slug=...&lang=...` 地址会跳转到对应的新静态页面。

正文支持常用 Markdown 段落、标题、列表、引用、链接和代码块。数学内容可使用 `$...$`、`\(...\)`、`$$...$$` 和 `\[...\]`；只有检测到公式的文章才加载 MathJax。

## 搜索与分享

生成器会同步完成：

- 静态正文和独立文章 URL
- canonical 与中英文 `hreflang`
- `Person`、`ScholarlyArticle`、`BlogPosting` 结构化数据
- Open Graph、Twitter Card 和绝对地址分享图
- 中英文 sitemap 与 RSS
- 允许通用搜索引擎和 AI 爬虫读取的 `robots.txt`

正式部署后，还需由站点所有者在 Google Search Console 和百度搜索资源平台验证站点并提交 sitemap。代码可以提高可抓取性，但不能保证收录、排名或第三方客户端的卡片展示结果。

## 内容边界

- 总体 GPA 与专业 GPA 分开标注。
- 预印本始终注明未经同行评审。
- 拟开展的毕设和博士研究不作为已完成成果。
- 香港中文大学博士项目仅表述为“已获导师支持，正式录取流程进行中”，正式录取后再更新。
- 不公开含学号的成绩单，不发布申请材料中的数据管理或 AI 使用声明。

## 部署

运行生成脚本后，将全部生成文件推送到 GitHub。仓库 **Settings → Pages** 选择从 `main` 分支根目录部署，`CNAME` 保留 `miracleyang.com` 自定义域配置。

代码采用 [MIT License](LICENSE)。
