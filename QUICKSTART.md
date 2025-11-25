# Quick Start Guide

## 1. 安装依赖

```bash
# 安装系统库 (macOS)
brew install pango cairo glib

# 激活conda环境
conda activate python311

# 安装Python依赖
pip install -r requirements.txt
```

## 2. 启动Chrome浏览器

### 方法1: 使用启动脚本（推荐）

```bash
./start_chrome.sh
```

这个脚本会：
- 自动关闭现有Chrome
- 启动带远程调试的Chrome
- 验证连接是否成功

### 方法2: 手动启动

**重要：必须先完全关闭所有Chrome窗口！**

```bash
# 1. 关闭所有Chrome
killall "Google Chrome"

# 2. 启动Chrome（保留登录状态）
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=9222
```

**注意：** 不要使用 `--user-data-dir` 参数，这样可以保留你的登录状态！

### 验证连接

运行诊断脚本检查Chrome是否正确启动：

```bash
./check_chrome.sh
```

你应该看到"✓ 端口9222正在被监听"

**常见问题：**
- ❌ 如果只是打开新窗口，远程调试不会启用
- ✅ 必须完全退出Chrome后重新启动
- ✅ 使用 `--user-data-dir` 参数避免与正常Chrome冲突

## 3. 准备URL列表

创建一个CSV文件（或使用提供的 `example_urls.csv`）：

```csv
url
https://xiaobot.net/post/123456
https://xiaobot.net/post/789012
```

## 4. 运行爬虫

### 🚀 最简单的方法（推荐）

一键启动（自动处理Chrome和环境）：
```bash
./scrape.sh example_urls.csv
```

这个脚本会：
- 自动检查并启动Chrome
- 激活Python环境
- 运行爬虫
- 显示结果位置

### 其他方法

```bash
# 方式1: 直接使用Python
python main.py example_urls.csv

# 方式2: 使用便捷脚本（需要先手动启动Chrome）
./run.sh example_urls.csv
```

## 5. 查看结果

爬取的内容会保存在 `output/` 目录下：

```
output/
├── html/      # HTML文件
├── pdf/       # PDF文件
├── word/      # Word文档
└── links/     # 提取的链接CSV
```

## 常见问题

### Q: Chrome连接失败？
A: 确保Chrome已经用 `--remote-debugging-port=9222` 参数启动

### Q: WeasyPrint库错误？
A: 确保已安装系统库：`brew install pango cairo glib`

### Q: 想要调整爬取速度？
A: 使用 `--delay` 参数：`python main.py urls.csv --delay 3.0`

### Q: 需要更多重试次数？
A: 使用 `--retries` 参数：`python main.py urls.csv --retries 5`

## 完整选项

查看所有可用选项：
```bash
python main.py --help
```
