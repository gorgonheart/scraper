# 测试MCP配置

## 快速测试命令

在Kiro中尝试以下命令来测试MCP服务器：

### 1. 测试Fetch Server

```
请使用fetch获取 https://example.com 的内容
```

**预期结果：**
- 返回HTML内容
- 显示页面标题
- 显示内容长度

### 2. 测试Puppeteer Server

```
请使用puppeteer访问 https://example.com 并截图
```

**预期结果：**
- 成功访问页面
- 返回截图
- 显示页面信息

### 3. 分析xiaobot.net（实际应用）

```
请使用Puppeteer分析这个网页：
https://xiaobot.net/post/0c067106-0f98-4e58-aa24-0b8ff4f8267d

检查以下内容：
1. 页面标题
2. 是否需要登录才能查看完整内容
3. 页面中有多少个链接
4. 是否有JavaScript检测（检查navigator.webdriver）
5. 页面加载时间
6. 是否有动态加载的内容

请提供详细的分析报告。
```

**预期结果：**
- 页面标题
- 登录状态检测
- 链接数量统计
- 反爬虫措施分析
- 性能数据

### 4. 对比测试

```
请分别使用fetch和puppeteer获取同一个网页：
https://xiaobot.net/post/0c067106-0f98-4e58-aa24-0b8ff4f8267d

对比：
1. 内容长度差异
2. 链接数量差异
3. 是否有JavaScript渲染的内容
4. 哪种方式获取的内容更完整
```

**预期结果：**
- 两种方式的对比
- JavaScript渲染内容的识别
- 推荐使用哪种方式

### 5. 反爬虫检测

```
使用Puppeteer执行以下JavaScript代码来检测反爬虫措施：

访问 https://xiaobot.net/post/0c067106-0f98-4e58-aa24-0b8ff4f8267d

然后执行：
```javascript
{
  webdriver: navigator.webdriver,
  chrome: typeof window.chrome !== 'undefined',
  permissions: typeof navigator.permissions !== 'undefined',
  plugins: navigator.plugins.length,
  languages: navigator.languages
}
```

分析结果并说明是否容易被检测为机器人。
```

**预期结果：**
- 各项检测结果
- 是否容易被识别
- 改进建议

## 验证步骤

### 步骤1: 检查MCP服务器状态

1. 在Kiro中打开侧边栏
2. 找到 "MCP Servers" 部分
3. 确认看到：
   - ✅ fetch (connected)
   - ✅ puppeteer (connected)

### 步骤2: 测试基础功能

```
请列出所有可用的MCP工具
```

应该看到：
- fetch相关工具
- puppeteer相关工具

### 步骤3: 运行实际测试

使用上面的测试命令，逐个测试功能。

## 常见问题

### Q: Puppeteer连接失败

**A:** 检查Node.js是否安装：
```bash
node --version
npm --version
```

如果没有：
```bash
brew install node
```

### Q: Fetch连接失败

**A:** 检查uv是否安装：
```bash
uv --version
```

如果没有：
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Q: 工具列表为空

**A:** 重新连接MCP服务器：
1. 命令面板 -> "MCP: Reconnect Servers"
2. 或重启Kiro

### Q: 需要代理

**A:** 编辑 `~/.kiro/settings/mcp.json`，添加代理配置：
```json
{
  "mcpServers": {
    "puppeteer": {
      "env": {
        "HTTP_PROXY": "http://127.0.0.1:7897",
        "HTTPS_PROXY": "http://127.0.0.1:7897"
      }
    }
  }
}
```

## 成功标志

如果看到以下结果，说明配置成功：

✅ MCP服务器显示为已连接
✅ 可以使用fetch获取网页
✅ 可以使用puppeteer控制浏览器
✅ 可以执行JavaScript代码
✅ 可以获取截图

## 下一步

配置成功后，你可以：

1. **分析目标网站**
   - 了解网页结构
   - 检测反爬虫措施
   - 规划爬虫策略

2. **测试爬虫**
   - 对比爬虫和真实浏览器的结果
   - 验证反检测措施
   - 优化爬虫配置

3. **调试问题**
   - 重现爬虫遇到的问题
   - 分析失败原因
   - 找到解决方案

## 实用技巧

### 技巧1: 保存分析结果

```
请分析网页并将结果保存为Markdown文件
```

### 技巧2: 批量分析

```
请依次分析以下网页：
1. URL1
2. URL2
3. URL3

对比它们的反爬虫措施
```

### 技巧3: 定期检查

```
每周检查一次目标网站
看是否有新的反爬虫措施
```

## 总结

现在你有了强大的网页分析工具：
- ✅ Fetch - 快速获取静态内容
- ✅ Puppeteer - 完整浏览器控制
- ✅ 自动批准 - 无需手动确认
- ✅ 代理支持 - 可配置网络代理

开始使用吧！
