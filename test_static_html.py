"""测试静态HTML保存功能"""

from pathlib import Path
from src.page_saver import HTMLSaver
from src.browser_manager import BrowserManager

print("=== 测试静态HTML保存功能 ===\n")

# 连接浏览器
print("1. 连接到Chrome...")
manager = BrowserManager()
manager.connect()
print("✓ 已连接\n")

# 访问页面
url = 'https://xiaobot.net/post/0c067106-0f98-4e58-aa24-0b8ff4f8267d'
print(f"2. 访问页面: {url}")
manager.navigate_to(url, wait_for_dynamic=True)
print("✓ 页面已加载\n")

# 获取内容
print("3. 获取页面内容...")
title = manager.get_page_title()
html = manager.get_page_source()
print(f"✓ 标题: {title}")
print(f"✓ HTML大小: {len(html):,} 字符\n")

# 保存为静态HTML
print("4. 保存为静态HTML...")
saver = HTMLSaver(Path('output/html_test'))
filepath = saver.save(html, title, url)
print(f"✓ 保存成功: {filepath}")
print(f"✓ 文件大小: {filepath.stat().st_size:,} bytes\n")

# 关闭浏览器连接
manager.close()

print("=== 测试完成 ===")
print(f"\n请打开文件查看: {filepath}")
print("文件应该可以直接在浏览器中打开，不会跳转！")
