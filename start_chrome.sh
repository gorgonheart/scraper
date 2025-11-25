#!/bin/bash
# 启动Chrome并启用远程调试（保留登录状态）

echo "=== 启动Chrome远程调试模式 ==="
echo ""

# 检查Chrome是否已经在运行
if pgrep -x "Google Chrome" > /dev/null; then
    echo "⚠️  检测到Chrome正在运行"
    echo ""
    echo "重要提示："
    echo "为了保留你的登录状态，需要关闭Chrome并使用你的正常配置文件重新启动。"
    echo ""
    read -p "是否继续？(y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "正在关闭Chrome..."
        killall "Google Chrome" 2>/dev/null
        sleep 2
    else
        echo "取消操作"
        exit 1
    fi
fi

# 启动Chrome
echo "正在启动Chrome（远程调试模式，使用你的正常配置）..."
echo ""

# 使用默认用户数据目录，保留登录状态
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=9222 \
    > /dev/null 2>&1 &

# 等待Chrome启动
sleep 3

# 验证
echo "验证连接..."
if curl -s http://127.0.0.1:9222/json/version > /dev/null 2>&1; then
    echo "✓ Chrome已成功启动并启用远程调试"
    echo ""
    echo "调试信息:"
    curl -s http://127.0.0.1:9222/json/version | python3 -m json.tool 2>/dev/null || curl -s http://127.0.0.1:9222/json/version
    echo ""
    echo "✓ 使用你的正常Chrome配置（保留登录状态）"
    echo ""
    echo "下一步："
    echo "1. 在Chrome中访问 xiaobot.net 并登录（如果还没登录）"
    echo "2. 运行爬虫: python main.py example_urls.csv"
else
    echo "✗ Chrome启动失败或调试端口未开启"
    echo ""
    echo "请手动运行以下命令："
    echo "/Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222"
fi
