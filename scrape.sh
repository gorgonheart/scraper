#!/bin/bash
# 一键启动爬虫的完整脚本

set -e  # 遇到错误立即退出

echo "==================================="
echo "  Xiaobot Web Scraper"
echo "==================================="
echo ""

# 检查参数
if [ $# -eq 0 ]; then
    echo "用法: $0 <csv_file> [其他选项]"
    echo ""
    echo "示例:"
    echo "  $0 example_urls.csv"
    echo "  $0 urls.csv --delay 3.0"
    echo ""
    exit 1
fi

CSV_FILE=$1
shift  # 移除第一个参数，保留其他参数

# 检查CSV文件是否存在
if [ ! -f "$CSV_FILE" ]; then
    echo "❌ 错误: CSV文件不存在: $CSV_FILE"
    exit 1
fi

echo "📄 CSV文件: $CSV_FILE"
echo ""

# 步骤1: 检查Chrome
echo "步骤1: 检查Chrome状态..."
if lsof -i :9222 > /dev/null 2>&1; then
    echo "✓ Chrome调试端口已启用"
else
    echo "⚠️  Chrome调试端口未启用"
    echo ""
    read -p "是否自动启动Chrome？(y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # 关闭现有Chrome
        if pgrep -x "Google Chrome" > /dev/null; then
            echo "正在关闭现有Chrome..."
            killall "Google Chrome" 2>/dev/null || true
            sleep 2
        fi
        
        # 启动Chrome（使用正常配置，保留登录状态）
        echo "正在启动Chrome（调试模式，保留登录状态）..."
        /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
            --remote-debugging-port=9222 \
            > /dev/null 2>&1 &
        
        sleep 3
        
        # 验证
        if curl -s http://127.0.0.1:9222/json/version > /dev/null 2>&1; then
            echo "✓ Chrome已成功启动"
        else
            echo "❌ Chrome启动失败"
            echo ""
            echo "请手动运行:"
            echo "./start_chrome.sh"
            exit 1
        fi
    else
        echo ""
        echo "请先启动Chrome:"
        echo "  ./start_chrome.sh"
        echo ""
        echo "或手动运行:"
        echo "  /Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222"
        echo ""
        echo "然后在Chrome中登录 xiaobot.net"
        exit 1
    fi
fi
echo ""

# 步骤2: 激活conda环境
echo "步骤2: 激活Python环境..."
if [ -f ~/miniconda3/etc/profile.d/conda.sh ]; then
    source ~/miniconda3/etc/profile.d/conda.sh
    conda activate python311
    echo "✓ Python环境已激活"
else
    echo "⚠️  未找到conda，使用系统Python"
fi
echo ""

# 步骤3: 运行爬虫
echo "步骤3: 开始爬取..."
echo "==================================="
echo ""

python main.py "$CSV_FILE" "$@"

echo ""
echo "==================================="
echo "✓ 完成！"
echo ""
echo "输出文件位于: ./output/"
echo "  - HTML: ./output/html/"
echo "  - PDF:  ./output/pdf/"
echo "  - Word: ./output/word/"
echo "  - Links: ./output/links/"
