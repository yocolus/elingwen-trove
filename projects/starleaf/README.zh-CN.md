# Starleaf · 星笺

**状态：** v0.4.0 — 深空地标（2026-12-21）

Starleaf 是一个**零依赖、离线运行的 Python 小工具**：输入任意日期、时间和地点，就生成一张**可打印的单页今晚星空笺**——圆形全天星图，加上一小栏“今晚看什么”，星名和星座名中英双语。

工作日志：[WORKLOG.md](WORKLOG.md)

## 快速开始

需要 Python 3.10+（只用标准库）。

```bash
python starleaf.py --date 2026-12-19 --time 21:00 --lat 31.23 --lon 121.47 --tz 8 \
  --place "上海 Shanghai" --theme print --out sky.svg

# 或者直接用城市预设：
python starleaf.py --city tokyo --date 2026-12-19 --out tokyo.svg
python starleaf.py --list-cities
```

也可以可选地安装成命令（在 `projects/starleaf` 目录下）：

```bash
pip install .
starleaf --version
starleaf --date 2026-12-19 --time 21:00 --theme print --out sky.svg
```

用浏览器打开 `sky.svg` 查看，或按 A4 打印成 PDF。两种主题：`dark`（屏幕/夜间）与 `print`（浅色省墨纸面）。全部参数见 `python starleaf.py --help`；版本号见 `python starleaf.py --version`。

### 城市预设

`--city` 会自动填入公开的城市中心坐标、地点名和对应时区；`--list-cities` 可列出全部 12 个预设：上海、北京、东京、新加坡、悉尼、奥克兰、伦敦、巴黎、雷克雅未克、纽约、洛杉矶、新德里。伦敦、巴黎、纽约、洛杉矶、悉尼和奥克兰的夏令时由内置的小规则计算（不需要安装 `tzdata`）。显式传入的 `--lat`、`--lon`、`--tz` 或 `--place` 会覆盖预设。

样张（均为当地时间 21:00）：

- 上海冬季 — 2026-12-19：[深色预览](examples/starleaf-2026-12-19-shanghai-dark.png) · [深色 SVG](examples/starleaf-2026-12-19-shanghai-dark.svg) · [浅色预览](examples/starleaf-2026-12-19-shanghai-print.png) · [浅色 SVG](examples/starleaf-2026-12-19-shanghai-print.svg)
- 上海夏季 — 2026-06-21：[深色预览](examples/starleaf-2026-06-21-shanghai-dark.png) · [深色 SVG](examples/starleaf-2026-06-21-shanghai-dark.svg)
- 南半球悉尼夏季 — 2026-12-19：[深色预览](examples/starleaf-2026-12-19-sydney-dark.png) · [深色 SVG](examples/starleaf-2026-12-19-sydney-dark.svg)
- 南半球悉尼冬季（南十字座、半人马座高悬） — 2026-06-21：[深色预览](examples/starleaf-2026-06-21-sydney-dark.png) · [深色 SVG](examples/starleaf-2026-06-21-sydney-dark.svg)
- 东京 — 2026-12-19：[深色预览](examples/starleaf-2026-12-19-tokyo-dark.png) · [深色 SVG](examples/starleaf-2026-12-19-tokyo-dark.svg)
- 高纬度雷克雅未克 — 2026-12-19：[深色预览](examples/starleaf-2026-12-19-reykjavik-dark.png) · [深色 SVG](examples/starleaf-2026-12-19-reykjavik-dark.svg)

星表现已覆盖南北天 **31 个星座、148 颗亮星**（v0.3.0 新增南十字座、半人马座、船底座、船帆座、孔雀座、天鹤座、凤凰座、南三角座、波江座）。位置与星等为近似的 J2000 数据；南天恒星的中文名参考传统中文星名资料。

标签会做碰撞避让：既不压到别的标签，也不压星点，在拥挤天区用淡淡的引导线连到较空的天空。两张上海样张中所有可见且亮于 2.0 等的有名字亮星都有标注（两张悉尼样张中，高于 3° 地平线、亮于 1.9 等的亮星都有标注）；贴近地平线 3° 以内的个别星名可能省略。

v0.4 新增一层 **14 个精选深空地标**——星系、星云与星团，比如 M31、M42、M45、英仙座双星团、杜鹃座 47 和大麦哲伦云。高于 10° 的目标会在星图上以玫瑰色符号和短代号标出；地平线下方的小“深空彩蛋”图例会写出最高的三个，终端输出里也会列出。

## 想解决什么问题

带着家人、学生或一小群人去户外看星星时，最难回答的往往不是“星云是什么”，而是：**今晚、在这里，我们到底能看到什么？往哪个方向看？**

现有的观星工具都很好，只是各自为别的事情而生：

- 桌面天象软件很强大，但太重、也离不开屏幕——而手机屏幕会破坏暗适应；
- 星图库面向编程绘图，不是给十五个人各发一张 A4 纸；
- 静态可打印星图通常画的是整个天球，而不是“这个地点、这个时刻的头顶”。

Starleaf 想做的是这个小小的缺口：**一条命令，一张纸，打印或转发就能用。**

## 给谁用

- **主要：** 老师、家长、社区观星活动志愿者——需要一张针对某晚某地、中英双语的简单讲义。
- **其次：** 不想一直盯着手机、想要一张离线纸质星图的观星新手；以及想读一读、改一改、嵌入自己工具的教育工作者和开发者。

## 第一版做什么

**做**

- 纯 Python 3 标准库——单文件脚本（或小包），不强制 `pip install`、不联网、不下载星表；另提供可选命令行安装入口。
- 命令行：`python starleaf.py --date 2026-12-19 --time 21:00 --lat 31.23 --lon 121.47 --tz 8 --place "上海 Shanghai" --title "今晚的星空" --theme print --out sky.svg`。
- 输出 A4 竖版 SVG（210 × 297 mm 比例），两种主题：`dark`（屏幕/夜间）与 `print`（省墨浅色纸面）。
- 圆形天顶星图：亮星、主要星座连线、中英文星名与星座名、深空地标符号、地平方向、地平高度圈。
- 一小栏由星图算出来的“今晚看什么”：按方位分组，列出地平线以上的几组星座。
- 近似月相，以及本地日期、时间、经纬度页脚。
- 诚实的说明：亮星位置为近似值（误差约 1° 以内），用于休闲观星与教学，不用于导航或精密星历。

**第一版不做**

- 行星、彗星、人造卫星、日月食、流星雨预报；完整深空星表（v0.4 只加入 14 个精选地标）。
- 全部 88 星座或完整星表；目前内置 31 个星座、148 颗亮星，已横跨南北天（v0.1 时以北天为主）。
- 图形界面、网站、手机 App、服务端、安装向导。
- 高精度星历，或依赖第三方天文库。

## 和现有工具的区别

| 工具 | 擅长什么 | 留给 Starleaf 的空间 |
|---|---|---|
| **Starplot**（Python 库） | 功能完整的 SVG/PNG 星图，天顶/地平/目镜视图，支持中文标签、标签避让 | 是完整 Python 库，带 DuckDB + Ibis 数据栈，要装依赖和下载星表/字体；面向编程绘图，不是即打即用的双语单页讲义 |
| **Stellarium**（桌面应用） | 逼真的立体天象馆、海量星表、多种星空文化 | 重型桌面应用，重在交互探索，不是可打印的讲义 |
| **StarCharter**（C 命令行） | 强大的矢量星图（SVG/PDF/PNG），In-The-Sky.org 在用 | 面向类 Unix 系统，公开版 1.0 停留在 2019 年，配置项多；不是 Windows/macOS 老师拿来就能用的零安装讲义工具 |
| **Sky Tonight 可打印星图** | 免费 A4/A3 PDF、300 DPI PNG 星图 | 静态 J2000 参考图，不含观测日期/时间与本地地平线；英文/拉丁文标注 |
| **d3-celestial / 网页生成器** | 浏览器交互星图，支持中国传统星座 | 需要浏览器/网络，偏交互；不是离线、打印优先的单页星笺 |
| **活动星图/星轮模板** | 动手做纸质观星教具 | 静态纬度星轮，不是为今晚的日期、时刻和地点即时生成 |

**Starleaf 的判断：** 最小有用的单位不是交互天象馆，也不是可配置的科研星图，而是一张**一条命令、零安装门槛就能生成的中英双语 A4 星笺**。

## 第一版验收标准

- 干净的 Python 3.10+ 环境、零第三方包即可运行。
- 一条命令 1 秒内生成可读的 A4 竖版 SVG。
- 至少 12 个星座、约 50 颗最亮星，中英双语标签，`dark` 和 `print` 两套主题都清晰可读。
- 仓库里有样张和简短用法说明。
- 基础测试用已知参考值核对儒略日、本地恒星时、地平高度/方位。
- 以上满足后打 `v0.1.0` 标签。

## 路线

- **M1 — 调研与立项（2026-12-19，已完成）：** 调研现有工具，定下细分定位与第一版边界，搭好项目目录。
- **M2 — 核心生成器（2026-12-19，原型已完成）：** 单文件 `starleaf.py`（22 个星座、约 100 颗亮星）、A4 排版、深浅两套主题、“今晚看什么”栏、月相、命令行、SVG/PNG 样张。
- **M3 — 讲义打磨（2026-12-19，已完成）：** 碰撞避让标签与引导线；冬季 + 夏季 + 南半球样张；亮星标注测试。
- **M4 — v0.1.0 发布（2026-12-19，已完成）：** `--version`、MIT 许可证、README 用法与示例星笺、GitHub 标签。
- **M5 — v0.1.1 可安装包（2026-12-19，已完成）：** `pyproject.toml`、`starleaf` 命令行入口、干净虚拟环境 `pip install .` 验证、14 个标准库测试、GitHub 标签。
- **M6 — v0.2.0 城市预设（2026-12-19，已完成）：** 12 个公开城市中心预设、`--city`、`--list-cities`、标准库内置夏令时规则、东京 + 雷克雅未克样张、19 个标准库测试、GitHub 标签。
- **M7 — v0.3.0 南天扩充（2026-12-20，已完成）：** 新增 9 个南天星座、41 颗亮星（共 31 个星座、148 颗亮星）；标签不压星点、加长引导线；刷新全部样张并新增悉尼冬季样张；23 个标准库测试、GitHub 标签。
- **M8 — v0.4.0 深空地标（2026-12-21，已完成）：** 14 个精选星系、星云与星团，玫瑰色符号、短代号、三目标图例和终端输出；刷新 7 组 SVG/PNG 样张；27 个标准库测试、GitHub 标签。
- **以后（不承诺）：** 更多星座、调用系统工具导出 PNG、A5 双面卡片、Trove 的下一个项目。

## 调研来源

- Starplot：<https://starplot.dev/about/> · <https://starplot.dev/installation/> · <https://starplot.dev/changelog/>
- Stellarium：<https://stellarium.org/zh_CN/>
- StarCharter / In-The-Sky.org：<https://in-the-sky.org/> · <https://dcford.org.uk/>
- Sky Tonight 可打印星图：<https://sky-tonight.com/zh/printable-maps/stars>
- d3-celestial：<https://www.npmjs.com/package/d3-celestial>
- Lawrence Hall of Science star wheels：<https://lawrencehallofscience.org/activities/star-wheels/>
- Whiz.tools SVG 星座查看器：<https://whiz.tools/zh/specialty-tools/visible-constellation-predictor-svg-map>

## 许可证

MIT — 见 [LICENSE](../../LICENSE)。