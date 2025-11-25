#!/bin/bash
# Chrome远程调试诊断脚本

echo "=== Chrome远程调试诊断 ==="
echo ""

# 检查Chrome进程
echo "1. 检查Chrome进程..."
ps aux | grep -i "Google Chrome" | grep -v grep | head -5
echo ""

# 检查9222端口
echo "2. 检查9222端口是否被监听..."
lsof -i :9222 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ 端口9222正在被监听"
else
    echo "✗ 端口9222未被监听"
fi
echo ""

# 尝试连接到调试端口
echo "3. 尝试连接到Chrome调试端口..."
curl -s http://127.0.0.1:9222/json/version 2>/dev/null
if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Chrome调试端口可访问"
else
    echo "✗ 无法连接到Chrome调试端口"
fi
echo ""

echo "=== 解决方案 ==="
echo ""
echo "如果端口未被监听，请按以下步骤操作："
echo ""
echo "1. 完全关闭所有Chrome窗口"
echo "   - 在Dock中右键Chrome图标，选择'退出'"
echo "   - 或者运行: killall 'Google Chrome'"
echo ""
echo "2. 使用以下命令启动Chrome："
echo "   /Applications/Google\\ Chrome.app/Contents/MacOS/Google\\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-debug"
echo ""
echo "3. 再次运行此脚本验证"
echo ""
