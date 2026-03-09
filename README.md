<div align="center">

# 🕷️ Spider Level Up

### Python 爬虫从零到进阶 · 18 级完整教程

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-Apache_2.0-green?style=for-the-badge)](LICENSE)
[![Levels](https://img.shields.io/badge/Levels-18-orange?style=for-the-badge)](#-课程目录)

> 🎮 像游戏升级一样学爬虫——每当「简单方法」被网站拦截，就进入下一关学习更高级的技术。

![学习路线图](images/learning_roadmap.png)

</div>

---

## ✨ 项目特色

- 🎯 **循序渐进** — 从 `requests.get()` 到分布式爬虫，18 个等级逐步进阶
- 🛡️ **攻防对抗** — 每一关都是一种反爬机制 + 对应的破解方案
- 📖 **注释丰富** — 每个脚本都有详细的中文注释，看代码就能懂
- 🏋️ **实战导向** — 每关都有练习任务，学完就能动手
- 📚 **配套指南** — 附带完整的 [爬虫学习指南](爬虫学习指南.md)，理论 + 实践一体化

---

## 📋 课程目录

| Level | 主题 | 文件 | 核心技术 |
|:-----:|------|------|----------|
| 🟢 00 | **Hello 爬虫：第一个请求** | [level00](level00_hello_spider.py) | `requests`、HTTP 基础 |
| 🟢 01 | **解析 HTML：提取数据** | [level01](level01_parse_html.py) | `BeautifulSoup`、CSS 选择器 |
| 🟢 02 | **反爬初遇：请求头伪装** | [level02](level02_headers.py) | Headers、User-Agent |
| 🟡 03 | **登录与 Cookie / Session** | [level03](level03_cookie_session.py) | Cookie、Session、POST 请求 |
| 🟡 04 | **动态页面：API 逆向** | [level04](level04_api_reverse.py) | F12 抓包、XHR 分析 |
| 🟡 05 | **浏览器自动化** | [level05](level05_browser_automation.py) | Selenium、Playwright |
| 🟠 06 | **IP 封禁与代理池** | [level06](level06_proxy.py) | 代理 IP、请求频率控制 |
| 🟠 07 | **验证码识别** | [level07](level07_captcha.py) | ddddocr、滑块验证码 |
| 🟠 08 | **字体反爬 / CSS 反爬** | [level08](level08_font_css_anti.py) | fonttools、CSS 还原 |
| 🔴 09 | **JS 混淆与加密参数** | [level09](level09_js_reverse.py) | JS 逆向、加密算法 |
| 🔴 10 | **高性能爬虫** | [level10](level10_high_performance.py) | asyncio、aiohttp、多线程 |
| 🟡 11 | **正则表达式** | [level11](level11_regex.py) | re 模块、文本提取 |
| 🟡 12 | **下载文件** | [level12](level12_download_files.py) | 图片/视频/PDF 下载 |
| 🟠 13 | **数据存储与去重** | [level13](level13_data_storage.py) | MySQL、MongoDB、Redis |
| 🟡 14 | **XPath 定位** | [level14](level14_xpath.py) | lxml、XPath 表达式 |
| 🔴 15 | **手机 APP 抓包** | [level15](level15_app_capture.py) | mitmproxy、Charles |
| 🔴 16 | **浏览器指纹反检测** | [level16](level16_stealth_browser.py) | stealth.js、指纹伪装 |
| 🔴 17 | **综合实战项目** | [level17](level17_complete_project.py) | 全技能综合运用 |

> 🟢 入门 → 🟡 基础 → 🟠 进阶 → 🔴 高级

---

## 🚀 快速开始

### 环境准备

```bash
# 确保 Python 3.10+
python --version

# 安装基础依赖
pip install requests beautifulsoup4 lxml fake-useragent

# 浏览器自动化（Level 5+）
pip install playwright
playwright install chromium

# 验证码识别（Level 7）
pip install ddddocr

# 高性能爬虫（Level 10）
pip install aiohttp
```

### 开始学习

```bash
# 从第一关开始
python level00_hello_spider.py

# 阅读完整学习指南
# 打开 爬虫学习指南.md
```

---

## 📁 项目结构

```
spider-level-up/
├── 📖 爬虫学习指南.md          # 完整教程文档（理论 + 代码 + 练习）
├── 🐍 level00 ~ level17.py   # 18 个等级的示例代码
├── 🖼️ images/                 # 教程配图
│   ├── learning_roadmap.png       # 学习路线图
│   ├── http_request_flow.png      # HTTP 请求流程图
│   ├── beautifulsoup_parsing.png  # BeautifulSoup 解析示意图
│   ├── anti_scraping_shield.png   # 反爬虫防线图
│   ├── browser_automation.png     # 浏览器自动化示意图
│   ├── proxy_pool_concept.png     # 代理池概念图
│   └── async_performance.png      # 异步性能对比图
└── 📜 LICENSE
```

---

## 🗺️ 学习路线

```
                    ┌─────────────────────────────────────┐
                    │     🕷️ Python 爬虫学习路线            │
                    └─────────────────┬───────────────────┘
                                      │
              ┌───────────────────────┼───────────────────────┐
              ▼                       ▼                       ▼
     ┌────────────────┐    ┌────────────────┐    ┌────────────────┐
     │  🟢 入门阶段    │    │  🟡 基础阶段    │    │  🟠 进阶阶段    │
     │  Level 0-2     │───▶│  Level 3-5     │───▶│  Level 6-8     │
     │                │    │                │    │                │
     │  HTTP 请求      │    │  Cookie/API    │    │  代理/验证码    │
     │  HTML 解析      │    │  浏览器自动化   │    │  字体/CSS反爬   │
     │  请求头伪装     │    │  正则/XPath    │    │  数据存储       │
     └────────────────┘    └────────────────┘    └───────┬────────┘
                                                         │
                                                         ▼
                                                ┌────────────────┐
                                                │  🔴 高级阶段    │
                                                │  Level 9-17    │
                                                │                │
                                                │  JS 逆向        │
                                                │  高性能爬虫      │
                                                │  APP 抓包       │
                                                │  指纹反检测      │
                                                │  综合实战        │
                                                └────────────────┘
```

---

## ⚖️ 免责声明

本项目仅供 **学习和研究** 使用。使用爬虫技术时请：

- ✅ 遵守目标网站的 `robots.txt` 协议
- ✅ 控制请求频率，避免对服务器造成负担
- ✅ 不要爬取个人隐私数据
- ✅ 遵守相关法律法规
- ❌ 不要将爬取的数据用于商业用途（除非获得授权）

---

<div align="center">

**如果觉得有帮助，请给个 ⭐ Star 支持一下！**

Made with ❤️ for Python learners

</div>
