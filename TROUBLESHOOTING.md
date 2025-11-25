# 故障排除指南

## 问题1: "cannot connect to chrome at 127.0.0.1:9222"

### 症状
```
Browser Connection Error: Failed to connect to Chrome on port 9222.
```

### 原因
Chrome没有正确启用远程调试端口。

### 解决方案

#### 步骤1: 完全关闭Chrome
```bash
# 方法1: 使用killall
killall "Google Chrome"

# 方法2: 在Dock中右键Chrome图标，选择"退出"
```

#### 步骤2: 验证Chrome已关闭
```bash
ps aux | grep "Google Chrome" | grep -v grep
```
应该没有输出。

#### 步骤3: 使用正确的命令启动Chrome

**保留登录状态（推荐）：**
```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=9222
```

**或使用独立配置（需要重新登录）：**
```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=9222 \
    --user-data-dir=/tmp/chrome-debug-profile
```

**关键参数说明：**
- `--remote-debugging-port=9222`: 启用远程调试
- 不使用 `--user-data-dir`: 使用你的正常Chrome配置，**保留所有登录状态**
- 使用 `--user-data-dir`: 使用独立配置，需要重新登录

#### 步骤4: 验证端口
```bash
# 检查端口是否监听
lsof -i :9222

# 测试连接
curl http://127.0.0.1:9222/json/version
```

#### 步骤5: 运行诊断脚本
```bash
./check_chrome.sh
```

---

## 问题2: WeasyPrint库错误

### 症状
```
OSError: cannot load library 'libgobject-2.0-0'
```

### 解决方案
```bash
# 安装系统库
brew install pango cairo glib

# 验证安装
brew list | grep -E "(pango|cairo|glib)"
```

程序会自动设置库路径，如果仍有问题，手动设置：
```bash
export DYLD_LIBRARY_PATH=/opt/homebrew/lib:$DYLD_LIBRARY_PATH
```

---

## 问题3: Chrome启动但无法连接

### 症状
Chrome窗口打开了，但爬虫仍然报错无法连接。

### 原因
可能是：
1. Chrome启动时没有使用正确的参数
2. 端口被其他程序占用
3. 防火墙阻止了连接

### 解决方案

#### 检查端口占用
```bash
lsof -i :9222
```

如果端口被占用，更换端口：
```bash
# 使用9223端口
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=9223 \
    --user-data-dir=/tmp/chrome-debug-profile

# 运行爬虫时指定端口
python main.py example_urls.csv --port 9223
```

#### 检查防火墙
```bash
# macOS防火墙设置
# 系统偏好设置 > 安全性与隐私 > 防火墙
# 确保允许Chrome的入站连接
```

---

## 问题4: CSV解析错误

### 症状
```
CSV Parse Error: ...
```

### 解决方案

确保CSV格式正确：
```csv
url
https://xiaobot.net/post/123456
https://xiaobot.net/post/789012
```

要求：
- 第一行必须是 `url` 作为列名
- 每行一个URL
- URL必须以 `http://` 或 `https://` 开头
- 文件编码为UTF-8

---

## 问题5: 页面保存失败

### 症状
某些格式保存失败，但其他格式成功。

### 解决方案

这是正常的！爬虫设计为：
- 如果一种格式失败，继续尝试其他格式
- 至少一种格式成功即视为成功

检查错误日志了解具体原因：
- PDF失败：可能是页面CSS太复杂
- Word失败：可能是HTML结构特殊
- HTML失败：可能是磁盘空间不足

---

## 问题6: 权限错误

### 症状
```
Permission denied: './output/...'
```

### 解决方案
```bash
# 检查output目录权限
ls -la output/

# 修复权限
chmod -R 755 output/

# 或删除并重新创建
rm -rf output/
mkdir -p output/{html,pdf,word,links}
```

---

## 调试技巧

### 1. 启用详细日志
```bash
# 运行时查看详细输出
python main.py example_urls.csv 2>&1 | tee scraper.log
```

### 2. 测试单个URL
创建只包含一个URL的CSV文件：
```csv
url
https://xiaobot.net/post/123456
```

### 3. 检查Chrome版本兼容性
```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version
```

确保使用较新版本的Chrome（建议120+）。

### 4. 使用诊断脚本
```bash
# 检查Chrome
./check_chrome.sh

# 测试Python环境
python -c "import selenium; print(selenium.__version__)"
```

---

## 获取帮助

如果以上方法都无法解决问题：

1. 运行完整诊断：
```bash
./check_chrome.sh > diagnosis.txt
python main.py --help >> diagnosis.txt
python -c "import sys; print(sys.version)" >> diagnosis.txt
```

2. 查看诊断信息
3. 检查是否有特定错误模式

---

## 快速参考

### 完整启动流程
```bash
# 1. 关闭Chrome
killall "Google Chrome"

# 2. 启动Chrome（调试模式）
./start_chrome.sh

# 3. 验证
./check_chrome.sh

# 4. 运行爬虫
python main.py example_urls.csv
```

### 常用命令
```bash
# 查看帮助
python main.py --help

# 检查端口
lsof -i :9222

# 测试连接
curl http://127.0.0.1:9222/json/version

# 查看Chrome进程
ps aux | grep "Google Chrome"
```
