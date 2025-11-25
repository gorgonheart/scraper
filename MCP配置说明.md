# Kiro MCP 配置说明

## 已配置的MCP服务器

### 1. Fetch Server
用于获取网页内容的基础服务器。

**功能：**
- 获取网页HTML内容
- 支持HTTP/HTTPS请求
- 简单快速的网页抓取

**使用场景：**
- 快速获取静态网页内容
- 检查网页是否可访问
- 获取API响应

### 2. Puppeteer Server ⭐
用于控制Chrome浏览器的高级服务器。

**功能：**
- `puppeteer_navigate` - 导航到URL
- `puppeteer_screenshot` - 截图
- `puppeteer_click` - 点击元素
- `puppeteer_fill` - 填写表单
- `puppeteer_select` - 选择下拉菜单
- `puppeteer_hover` - 鼠标悬停
- `puppeteer_evaluate` - 执行JavaScript

**使用场景：**
- 分析动态网页（JavaScript渲染）
- 检测反爬虫措施
- 测试网页交互
- 获取完整渲染后的内容

## 如何使用

### 在Kiro中使用

现在你可以在Kiro中直接请求分析网页：

```
请使用Puppeteer分析这个网页：https://xiaobot.net/post/xxx
检查它是否有反爬虫措施
```

或者：

```
使用fetch获取这个网页的内容：https://example.com
```

### 示例请求

#### 1. 分析网页结构
```
使用Puppeteer访问 https://xiaobot.net/post/0c067106-0f98-4e58-aa24-0b8ff4f8267d
然后：
1. 截图
2. 检查页面标题
3. 查找所有链接
4. 检查是否有登录要求
```

#### 2. 检测反爬虫
```
使用Puppeteer分析网页的反爬虫措施：
1. 检查是否有验证码
2. 检查JavaScript检测
3. 查看网络请求
4. 分析页面加载方式
```

#### 3. 测试登录状态
```
使用Puppeteer访问需要登录的页面
检查：
1. 是否重定向到登录页
2. 页面内容是否完整
3. 有多少个链接
```

## 配置文件位置

```
~/.kiro/settings/mcp.json
```

## 重新加载配置

配置更新后，Kiro会自动重新连接MCP服务器。如果需要手动重新加载：

1. 在Kiro中打开命令面板
2. 搜索 "MCP"
3. 选择 "Reconnect MCP Servers"

或者重启Kiro。

## 验证配置

### 检查MCP服务器状态

在Kiro中：
1. 打开侧边栏的 "MCP Servers" 视图
2. 查看服务器状态
3. 应该看到 "fetch" 和 "puppeteer" 都是连接状态

### 测试连接

```
# 测试fetch
请使用fetch获取 https://example.com

# 测试puppeteer
请使用puppeteer访问 https://example.com 并截图
```

## 故障排除

### Puppeteer无法启动

如果Puppeteer无法启动，可能需要安装依赖：

```bash
# 确保有Node.js
node --version

# 如果没有，安装Node.js
brew install node

# 测试npx
npx --version
```

### Fetch无法工作

如果fetch无法工作，确保uv已安装：

```bash
# 检查uv
uv --version

# 如果没有，安装uv
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## 高级配置

### 添加代理

如果需要通过代理访问网页：

```json
{
  "mcpServers": {
    "puppeteer": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-puppeteer"],
      "env": {
        "HTTP_PROXY": "http://127.0.0.1:7897",
        "HTTPS_PROXY": "http://127.0.0.1:7897"
      },
      "disabled": false,
      "autoApprove": ["puppeteer_navigate", "puppeteer_screenshot"]
    }
  }
}
```

### 禁用自动批准

如果你想手动批准每个操作：

```json
{
  "mcpServers": {
    "puppeteer": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-puppeteer"],
      "env": {},
      "disabled": false,
      "autoApprove": []  // 清空自动批准列表
    }
  }
}
```

## 使用技巧

### 1. 组合使用

```
先用fetch快速检查网页是否可访问
如果可访问，再用puppeteer获取完整内容
```

### 2. 分析反爬虫

```
使用puppeteer访问网页
执行JavaScript检查：
- navigator.webdriver
- window.chrome
- 页面加载时间
- 网络请求
```

### 3. 对比测试

```
1. 用fetch获取内容（无JavaScript）
2. 用puppeteer获取内容（有JavaScript）
3. 对比两者差异
```

## 实际应用示例

### 示例1: 分析xiaobot.net

```
请使用Puppeteer分析 https://xiaobot.net/post/0c067106-0f98-4e58-aa24-0b8ff4f8267d

检查：
1. 页面是否需要登录
2. 有多少个链接
3. 是否有JavaScript检测
4. 页面加载速度
5. 是否有动态内容
```

### 示例2: 测试爬虫效果

```
使用Puppeteer模拟我们的爬虫：
1. 访问页面
2. 等待加载完成
3. 滚动页面
4. 提取所有链接
5. 截图保存
```

### 示例3: 检测反爬虫措施

```
使用Puppeteer检测反爬虫：
1. 检查navigator.webdriver
2. 检查是否有验证码
3. 检查请求头要求
4. 分析JavaScript混淆
5. 查看Cookie要求
```

## 与爬虫项目的集成

现在你可以：

1. **在开发前分析网页**
   ```
   使用Puppeteer分析目标网页
   了解其结构和反爬虫措施
   ```

2. **测试爬虫效果**
   ```
   对比手动访问和爬虫获取的内容
   验证反检测措施是否有效
   ```

3. **调试问题**
   ```
   当爬虫遇到问题时
   使用Puppeteer重现问题
   分析原因
   ```

## 总结

✅ **已配置：**
- Fetch Server - 快速获取网页
- Puppeteer Server - 完整浏览器控制

✅ **可以做：**
- 分析网页结构
- 检测反爬虫措施
- 测试JavaScript渲染
- 截图和交互
- 执行自定义JavaScript

✅ **自动批准：**
- 所有常用操作已自动批准
- 无需手动确认每个操作

现在你可以直接在Kiro中请求分析任何网页了！
