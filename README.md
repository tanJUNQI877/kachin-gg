# Leonida QuickRef - GTA 6 速查站

只做查询、不做资讯的 GTA 6 静态速查工具：作弊码表格 + 载具数据表。
纯静态 HTML，无后端、无数据库、无前端框架，部署在 GitHub Pages，域名 `kachin-gg.tech`。

## 目录结构

```
kachin-gg/
├── data/
│   ├── cheats.json        # 作弊码唯一真源（61 条）
│   └── vehicles.json      # 载具唯一真源（44 辆精选）
├── templates/
│   ├── base.html          # 页面骨架：head、导航、广告位、页脚
│   ├── index.html         # 首页：全局搜索 + 两个入口卡片
│   ├── cheats.html        # 作弊码页：可搜索/筛选的表格
│   └── vehicles.html      # 载具页：可按类别筛选的表格
├── assets/
│   └── style.css          # 唯一的手写样式表（构建时内联进页面）
├── scripts/
│   └── build.py           # 读 data/ + templates/ -> 输出 docs/
├── docs/                  # GitHub Pages 从这里提供服务（已预生成，可直接部署）
│   ├── index.html
│   ├── cheats/index.html
│   ├── vehicles/index.html
│   ├── search-index.json
│   ├── sitemap.xml
│   ├── robots.txt
│   ├── CNAME              # kachin-gg.tech
│   └── .nojekyll
└── README.md
```

## 构建

只依赖 Python 3 标准库：

```bash
python scripts/build.py
```

修改 `data/*.json` 或 `templates/` 后重新运行即可，输出覆盖 `docs/` 中对应的 HTML。

本地预览（不要直接双击 HTML，站点使用绝对路径 `/cheats/`，需要起一个本地服务器）：

```bash
python -m http.server 8000 -d docs
# 打开 http://localhost:8000
```

## 部署到 GitHub Pages

1. 在 GitHub 新建公开仓库 `kachin-gg`，把整个项目推到 `main` 分支。
2. 仓库 Settings -> Pages -> Source 选 `main` 分支的 `/docs` 文件夹。
3. 自定义域名填 `kachin-gg.tech`（`docs/CNAME` 已经写好），在域名商处按 GitHub 文档配置 A / AAAA 记录（或 CNAME 到 `<用户名>.github.io`）。
4. 开启 HTTPS。
5. 在 Google Search Console 验证域名，提交 `https://kachin-gg.tech/sitemap.xml`。

## 广告（Adsterra）

广告代码集中在 `scripts/build.py` 顶部的 `ADS` 字典（Popunder、728x90、320x50 已经配置好）。要更换代码就改对应字符串，然后重新运行 `python scripts/build.py`。

| 广告位 | 放在哪里 | 说明 |
| --- | --- | --- |
| Popunder | 每个页面 `</head>` 前，只放一次 | 全站，收入主力。用户首次点击筛选器/搜索框时触发 |
| 728x90 | 桌面端，导航下方、正文上方 | `min-width: 768px` 才显示 |
| 320x50 | 手机端底部固定条 | `max-width: 767px` 才显示 |

只使用以上三种格式。Native Banner 和 Social Bar 的代码不取、不贴。

原则：

- **不要点自己的广告**，Adsterra 反作弊会永久封号。
- 不要把 Popunder 放进 iframe，也不要在同一页同时放 Popunder 和 AdSense。
- Banner 不要堆到 4-5 个，速查站的生命线是加载快、查得快。
- Social Bar / Native Banner 先不上，等站点有稳定流量后再评估。

## 数据

- 作弊码：改编自 [awesome-gta-6](https://github.com/teekamsuthar/awesome-gta-6) 的 CC0 数据集，字段包括名称、分类、解锁条件、D-pad 序列、可信度状态和备注。
- 载具：从公开攻略中的游戏内数值手工精选 44 辆，覆盖 Super / Sports / Muscle / Coupes / Sedans / Motorcycles / SUVs / Pickups / Off-Road。数值是游戏面板的 0-10 分制，不是实测极速。

数据会随游戏更新和社区验证变化，定期更新 `data/*.json` 并重建即可。

## 上线验收清单

- [ ] `https://kachin-gg.tech` 可以通过 HTTPS 访问
- [ ] 作弊码表格可以搜索/筛选，方向键箭头正确渲染
- [ ] 载具列表可以按类别筛选
- [ ] Adsterra Popunder 在真实设备上触发至少一次
- [ ] 桌面 728x90 和移动 320x50 Banner 正常展示
- [ ] `sitemap.xml` 已提交到 Search Console

不要用“三天赚多少钱”当验收标准。先让上面六项通过，收入是流量增长的结果。
