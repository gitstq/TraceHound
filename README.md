# 🐕 TraceHound

> **轻量级跨平台数字足迹智能追踪引擎 CLI**
> Lightweight Cross-Platform Digital Footprint Intelligent Tracking Engine CLI

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platforms: 50+](https://img.shields.io/badge/Platforms-50%2B-orange.svg)](#supported-platforms)
[![Tests: 39/39](https://img.shields.io/badge/Tests-39%2F39-brightgreen.svg)](tests/)

[**简体中文**](#-项目介绍) | [**繁體中文**](#-項目介紹) | [**English**](#-introduction)

---

<a id="-项目介绍"></a>

## 🎉 项目介绍

TraceHound 是一款轻量级、跨平台的数字足迹智能追踪引擎，专为安全研究人员、OSINT 从业者和开发者设计。通过用户名在 **50+ 个主流平台**上自动搜索目标人物的数字足迹，支持异步并发扫描、递归关联发现、多格式报告导出。

### 💡 灵感来源

参考了 Maigret、Sherlock 等 OSINT 工具的产品逻辑，但进行了**完全独立自研**，核心差异化亮点：

- ⚡ **异步并发引擎** — 基于 aiohttp 的高性能异步扫描，10 路并发，速度远超同步方案
- 🎨 **精美 Rich TUI** — 终端彩色输出、进度面板、表格展示，告别枯燥的纯文本
- 📊 **多格式报告** — 支持 JSON / HTML / CSV / Markdown 四种报告格式，HTML 报告带暗色主题
- 🔍 **递归关联发现** — 从已发现的资料中提取关联账号，自动扩展搜索范围
- 🏷️ **智能分类过滤** — 按平台类别（社交/开发/游戏/音乐等）和标签灵活筛选
- 🛡️ **零核心依赖** — 仅需 aiohttp + rich，无臃肿框架依赖

---

<a id="-核心特性"></a>

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🌐 **50+ 平台支持** | 覆盖社交媒体、开发者、游戏、音乐、视频、博客、专业网络等 11 大类平台 |
| ⚡ **异步并发扫描** | 基于 asyncio + aiohttp，支持自定义并发数和超时时间 |
| 🎨 **Rich TUI 界面** | 彩色表格、进度面板、状态图标，终端体验极佳 |
| 📊 **多格式报告** | JSON / HTML（暗色主题）/ CSV / Markdown，一键导出 |
| 🔍 **递归关联发现** | 从 Bio、网站链接中提取关联用户名，自动扩展搜索 |
| 🏷️ **智能分类过滤** | 按类别、标签灵活筛选目标平台，支持自定义平台列表 |
| 🌐 **代理支持** | 支持 HTTP/HTTPS 代理，适应各种网络环境 |
| 📈 **响应时间追踪** | 记录每个平台的响应时间，辅助分析平台可用性 |
| 🧪 **完整测试覆盖** | 39 个单元测试，覆盖核心模型、平台定义、报告生成 |

---

<a id="-快速开始"></a>

## 🚀 快速开始

### 环境要求

- **Python** >= 3.8
- **pip**（Python 包管理器）

### 安装

```bash
# 从 PyPI 安装（推荐）
pip install tracehound

# 从源码安装
git clone https://github.com/gitstq/TraceHound.git
cd TraceHound
pip install -e .
```

### 基本使用

```bash
# 扫描所有平台
tracehound scan johndoe

# 仅扫描热门平台
tracehound scan johndoe --popular

# 按标签过滤（仅开发者平台）
tracehound scan johndoe --tags developer

# 按类别过滤
tracehound scan johndoe --categories social_media,developer

# 指定平台
tracehound scan johndoe --platforms "GitHub,Twitter/X,Reddit"

# 导出 HTML 报告
tracehound scan johndoe -o report.html -f html

# 导出 JSON 报告
tracehound scan johndoe -o report.json -f json

# 启用递归关联发现
tracehound scan johndoe --recursive

# 使用代理
tracehound scan johndoe --proxy http://127.0.0.1:7890

# 自定义并发数和超时
tracehound scan johndoe -c 20 -t 30
```

### 其他命令

```bash
# 查看所有支持的平台
tracehound list

# 查看平台分类
tracehound categories

# 查看版本
tracehound --version
```

---

<a id="-详细使用指南"></a>

## 📖 详细使用指南

### 高级扫描选项

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-c, --concurrency` | 最大并发请求数 | 10 |
| `-t, --timeout` | 请求超时时间（秒） | 15 |
| `--proxy` | 代理 URL | 无 |
| `--no-ssl-verify` | 禁用 SSL 验证 | False |
| `--recursive` | 启用递归关联发现 | False |
| `-q, --quiet` | 静默模式，不显示错误详情 | False |

### 报告格式说明

- **JSON** — 结构化数据，适合程序处理和 API 集成
- **HTML** — 精美暗色主题网页报告，适合分享和存档
- **CSV** — 表格数据，适合 Excel 分析
- **Markdown** — 文本格式，适合文档和 Wiki

### 平台分类

| 分类 | 平台示例 |
|------|----------|
| 📱 社交媒体 | Twitter/X, Instagram, Reddit, TikTok, Facebook, Mastodon, Threads, Bluesky |
| 💻 开发者 | GitHub, GitLab, Stack Overflow, Dev.to, CodePen, npm, PyPI, Docker Hub |
| 🎮 游戏 | Steam, Twitch, YouTube, Chess.com, Lichess |
| 🎵 音乐 | Spotify, SoundCloud, Last.fm |
| 🖼️ 图片 | Flickr, Unsplash, DeviantArt, Behance, Dribbble |
| 💼 专业网络 | LinkedIn, XING, About.me, Keybase, SlideShare |
| 📝 博客 | Medium, WordPress, Blogger, Substack, Hashnode |
| 💬 论坛 | Hacker News, Quora, Discourse |
| 🎬 视频 | YouTube, Vimeo, Dailymotion, Crunchyroll |
| 🛒 电商 | Etsy |
| 📦 其他 | Archive.org, Patreon, BuyMeACoffee, Ko-fi, Meetup |

---

<a id="-设计思路与迭代规划"></a>

## 💡 设计思路与迭代规划

### 设计理念

1. **轻量优先** — 核心依赖仅 aiohttp + rich，避免臃肿框架
2. **异步驱动** — 充分利用 Python asyncio 实现高性能并发
3. **用户友好** — Rich TUI 提供直观的终端体验
4. **可扩展** — 平台定义基于数据结构，易于添加新平台

### 技术选型

| 组件 | 选型 | 原因 |
|------|------|------|
| HTTP 客户端 | aiohttp | 异步高性能，成熟稳定 |
| 终端 UI | Rich | Python 生态最佳终端美化库 |
| 项目构建 | setuptools + pyproject.toml | 现代 Python 项目标准 |
| 测试框架 | pytest + pytest-asyncio | 异步测试支持好 |

### 后续迭代计划

- [ ] **v1.1** — 增加 TUI 交互式界面（基于 Textual）
- [ ] **v1.2** — 增加社交关系图谱可视化
- [ ] **v1.3** — 支持自定义平台定义文件（YAML/JSON）
- [ ] **v1.4** — 增加 Web UI 界面
- [ ] **v2.0** — 分布式扫描支持，Redis 队列

---

<a id="-打包与部署指南"></a>

## 📦 打包与部署指南

### 作为库安装

```bash
pip install tracehound
```

### 从源码安装

```bash
git clone https://github.com/gitstq/TraceHound.git
cd TraceHound
pip install -e .
```

### 开发环境

```bash
git clone https://github.com/gitstq/TraceHound.git
cd TraceHound
pip install -e ".[dev]"
pytest tests/ -v
```

### 兼容环境

| 环境 | 最低版本 |
|------|----------|
| Python | 3.8+ |
| 操作系统 | Windows / macOS / Linux |
| 架构 | x86_64 / ARM64 |

---

<a id="-贡献指南"></a>

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

### 提交规范

使用 [Angular 提交规范](https://github.com/angular/angular/blob/master/CONTRIBUTING.md)：

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

### Issue 反馈

请使用 [GitHub Issues](https://github.com/gitstq/TraceHound/issues) 提交 Bug 报告或功能建议。

---

<a id="-开源协议说明"></a>

## 📄 开源协议说明

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2026 TraceHound Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

**⚠️ 免责声明**：本工具仅供安全研究和授权测试使用。请遵守当地法律法规，尊重他人隐私。使用者需自行承担使用本工具的一切法律责任。

---

<p align="center">
  Made with ❤️ by TraceHound Team
</p>

---

<a id="-項目介紹"></a>

## 🎉 項目介紹

TraceHound 是一款輕量級、跨平台的數字足跡智能追蹤引擎，專為安全研究人員、OSINT 從業者和開發者設計。通過用戶名在 **50+ 個主流平台**上自動搜索目標人物的數字足跡，支持異步並發掃描、遞迴關聯發現、多格式報告匯出。

### 💡 靈感來源

參考了 Maigret、Sherlock 等 OSINT 工具的產品邏輯，但進行了**完全獨立自研**，核心差異化亮點：

- ⚡ **異步並發引擎** — 基於 aiohttp 的高性能異步掃描，10 路並發，速度遠超同步方案
- 🎨 **精美 Rich TUI** — 終端彩色輸出、進度面板、表格展示，告別枯燥的純文本
- 📊 **多格式報告** — 支持 JSON / HTML / CSV / Markdown 四種報告格式，HTML 報告帶暗色主題
- 🔍 **遞迴關聯發現** — 從已發現的資料中提取關聯帳號，自動擴展搜索範圍
- 🏷️ **智能分類過濾** — 按平台類別（社交/開發/遊戲/音樂等）和標籤靈活篩選
- 🛡️ **零核心依賴** — 僅需 aiohttp + rich，無臃腫框架依賴

---

<a id="-核心特性-1"></a>

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🌐 **50+ 平台支持** | 覆蓋社交媒體、開發者、遊戲、音樂、影片、部落格、專業網絡等 11 大類平台 |
| ⚡ **異步並發掃描** | 基於 asyncio + aiohttp，支持自定義並發數和逾時時間 |
| 🎨 **Rich TUI 介面** | 彩色表格、進度面板、狀態圖標，終端體驗極佳 |
| 📊 **多格式報告** | JSON / HTML（暗色主題）/ CSV / Markdown，一鍵匯出 |
| 🔍 **遞迴關聯發現** | 從 Bio、網站連結中提取關聯用戶名，自動擴展搜索 |
| 🏷️ **智能分類過濾** | 按類別、標籤靈活篩選目標平台，支持自定義平台列表 |
| 🌐 **代理支持** | 支持 HTTP/HTTPS 代理，適應各種網路環境 |
| 📈 **回應時間追蹤** | 記錄每個平台的回應時間，輔助分析平台可用性 |
| 🧪 **完整測試覆蓋** | 39 個單元測試，覆蓋核心模型、平台定義、報告生成 |

---

<a id="-快速開始-1"></a>

## 🚀 快速開始

### 環境要求

- **Python** >= 3.8
- **pip**（Python 套件管理器）

### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install tracehound

# 從原始碼安裝
git clone https://github.com/gitstq/TraceHound.git
cd TraceHound
pip install -e .
```

### 基本使用

```bash
# 掃描所有平台
tracehound scan johndoe

# 僅掃描熱門平台
tracehound scan johndoe --popular

# 按標籤過濾（僅開發者平台）
tracehound scan johndoe --tags developer

# 匯出 HTML 報告
tracehound scan johndoe -o report.html -f html

# 啟用遞迴關聯發現
tracehound scan johndoe --recursive

# 使用代理
tracehound scan johndoe --proxy http://127.0.0.1:7890
```

---

<a id="-設計思路與迭代規劃-1"></a>

## 💡 設計思路與迭代規劃

### 後續迭代計劃

- [ ] **v1.1** — 增加 TUI 互動式介面（基於 Textual）
- [ ] **v1.2** — 增加社交關係圖譜視覺化
- [ ] **v1.3** — 支持自定義平台定義檔案（YAML/JSON）
- [ ] **v1.4** — 增加 Web UI 介面
- [ ] **v2.0** — 分散式掃描支持，Redis 佇列

---

<a id="-貢獻指南-1"></a>

## 🤝 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/amazing-feature`
3. 提交變更：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 提交 **Pull Request**

---

<a id="-開源協議說明-1"></a>

## 📄 開源協議說明

本項目基於 [MIT License](LICENSE) 開源。

**⚠️ 免責聲明**：本工具僅供安全研究和授權測試使用。請遵守當地法律法規，尊重他人隱私。

---

<a id="-introduction"></a>

## 🎉 Introduction

TraceHound is a lightweight, cross-platform digital footprint intelligent tracking engine designed for security researchers, OSINT practitioners, and developers. It automatically searches for a target's digital presence across **50+ major platforms** using just a username, featuring async concurrent scanning, recursive association discovery, and multi-format report export.

### 💡 Inspiration

Inspired by the product logic of OSINT tools like Maigret and Sherlock, but **completely independently developed** with key differentiating features:

- ⚡ **Async Concurrent Engine** — High-performance async scanning based on aiohttp, 10 concurrent connections, far faster than synchronous approaches
- 🎨 **Beautiful Rich TUI** — Colorful terminal output with progress panels and table displays
- 📊 **Multi-Format Reports** — JSON / HTML (dark theme) / CSV / Markdown export
- 🔍 **Recursive Association Discovery** — Extracts associated usernames from bios and website links
- 🏷️ **Smart Category Filtering** — Filter by platform category (social/developer/gaming/music, etc.) and tags
- 🛡️ **Minimal Dependencies** — Only requires aiohttp + rich, no bloated frameworks

---

<a id="-core-features"></a>

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🌐 **50+ Platforms** | Covers 11 categories: social media, developer, gaming, music, video, blog, professional networks, etc. |
| ⚡ **Async Concurrent Scanning** | Based on asyncio + aiohttp with customizable concurrency and timeout |
| 🎨 **Rich TUI Interface** | Colorful tables, progress panels, status icons for excellent terminal experience |
| 📊 **Multi-Format Reports** | JSON / HTML (dark theme) / CSV / Markdown, one-click export |
| 🔍 **Recursive Discovery** | Extracts associated usernames from bios and website links |
| 🏷️ **Smart Filtering** | Filter by category, tags, or custom platform list |
| 🌐 **Proxy Support** | HTTP/HTTPS proxy support for various network environments |
| 📈 **Response Time Tracking** | Records response time for each platform |
| 🧪 **Full Test Coverage** | 39 unit tests covering core models, platform definitions, report generation |

---

<a id="-quick-start"></a>

## 🚀 Quick Start

### Requirements

- **Python** >= 3.8
- **pip** (Python package manager)

### Installation

```bash
# Install from PyPI (recommended)
pip install tracehound

# Install from source
git clone https://github.com/gitstq/TraceHound.git
cd TraceHound
pip install -e .
```

### Basic Usage

```bash
# Scan all platforms
tracehound scan johndoe

# Scan popular platforms only
tracehound scan johndoe --popular

# Filter by tags (developer platforms only)
tracehound scan johndoe --tags developer

# Filter by categories
tracehound scan johndoe --categories social_media,developer

# Specify platforms
tracehound scan johndoe --platforms "GitHub,Twitter/X,Reddit"

# Export HTML report
tracehound scan johndoe -o report.html -f html

# Export JSON report
tracehound scan johndoe -o report.json -f json

# Enable recursive association discovery
tracehound scan johndoe --recursive

# Use proxy
tracehound scan johndoe --proxy http://127.0.0.1:7890

# Custom concurrency and timeout
tracehound scan johndoe -c 20 -t 30
```

### Other Commands

```bash
# List all supported platforms
tracehound list

# List platform categories
tracehound categories

# Show version
tracehound --version
```

---

<a id="-detailed-usage-guide"></a>

## 📖 Detailed Usage Guide

### Advanced Scan Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-c, --concurrency` | Max concurrent requests | 10 |
| `-t, --timeout` | Request timeout (seconds) | 15 |
| `--proxy` | Proxy URL | None |
| `--no-ssl-verify` | Disable SSL verification | False |
| `--recursive` | Enable recursive discovery | False |
| `-q, --quiet` | Quiet mode | False |

### Report Formats

- **JSON** — Structured data for programmatic processing and API integration
- **HTML** — Beautiful dark-themed web report for sharing and archiving
- **CSV** — Tabular data for Excel analysis
- **Markdown** — Text format for documentation and wikis

### Platform Categories

| Category | Example Platforms |
|----------|-------------------|
| 📱 Social Media | Twitter/X, Instagram, Reddit, TikTok, Facebook, Mastodon, Threads, Bluesky |
| 💻 Developer | GitHub, GitLab, Stack Overflow, Dev.to, CodePen, npm, PyPI, Docker Hub |
| 🎮 Gaming | Steam, Twitch, YouTube, Chess.com, Lichess |
| 🎵 Music | Spotify, SoundCloud, Last.fm |
| 🖼️ Image | Flickr, Unsplash, DeviantArt, Behance, Dribbble |
| 💼 Professional | LinkedIn, XING, About.me, Keybase, SlideShare |
| 📝 Blog | Medium, WordPress, Blogger, Substack, Hashnode |
| 💬 Forum | Hacker News, Quora, Discourse |
| 🎬 Video | YouTube, Vimeo, Dailymotion, Crunchyroll |
| 🛒 E-Commerce | Etsy |
| 📦 Other | Archive.org, Patreon, BuyMeACoffee, Ko-fi, Meetup |

---

<a id="-design-philosophy--roadmap"></a>

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Lightweight First** — Core dependencies only aiohttp + rich, no bloated frameworks
2. **Async-Driven** — Fully leveraging Python asyncio for high-performance concurrency
3. **User-Friendly** — Rich TUI provides intuitive terminal experience
4. **Extensible** — Platform definitions are data-driven, easy to add new platforms

### Tech Stack

| Component | Choice | Reason |
|-----------|--------|--------|
| HTTP Client | aiohttp | Async, high-performance, mature |
| Terminal UI | Rich | Best terminal beautification library in Python ecosystem |
| Build System | setuptools + pyproject.toml | Modern Python project standard |
| Testing | pytest + pytest-asyncio | Great async test support |

### Roadmap

- [ ] **v1.1** — Interactive TUI dashboard (based on Textual)
- [ ] **v1.2** — Social relationship graph visualization
- [ ] **v1.3** — Custom platform definition files (YAML/JSON)
- [ ] **v1.4** — Web UI interface
- [ ] **v2.0** — Distributed scanning with Redis queue

---

<a id="-build--deploy"></a>

## 📦 Build & Deploy Guide

### Install as Library

```bash
pip install tracehound
```

### Install from Source

```bash
git clone https://github.com/gitstq/TraceHound.git
cd TraceHound
pip install -e .
```

### Development Setup

```bash
git clone https://github.com/gitstq/TraceHound.git
cd TraceHound
pip install -e ".[dev]"
pytest tests/ -v
```

### Compatible Environments

| Environment | Minimum Version |
|-------------|-----------------|
| Python | 3.8+ |
| OS | Windows / macOS / Linux |
| Architecture | x86_64 / ARM64 |

---

<a id="-contributing"></a>

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Submit a **Pull Request**

### Commit Convention

Follow the [Angular Commit Convention](https://github.com/angular/angular/blob/master/CONTRIBUTING.md):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related
- `chore:` Build/tooling related

### Issue Reporting

Please use [GitHub Issues](https://github.com/gitstq/TraceHound/issues) to submit bug reports or feature requests.

---

<a id="-license"></a>

## 📄 License

This project is licensed under the [MIT License](LICENSE).

**⚠️ Disclaimer**: This tool is intended for security research and authorized testing only. Please comply with local laws and regulations and respect others' privacy. Users are solely responsible for any legal consequences of using this tool.

---

<p align="center">
  Made with ❤️ by TraceHound Team
</p>
