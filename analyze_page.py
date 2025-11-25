"""分析网页并统计正文字数"""

import sys
import time
from bs4 import BeautifulSoup
from src.browser_manager import BrowserManager


def count_text_content(html_content: str) -> dict:
    """
    统计网页正文字数
    
    Args:
        html_content: HTML内容
        
    Returns:
        包含统计信息的字典
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 移除script和style标签
    for script in soup(["script", "style", "nav", "header", "footer"]):
        script.decompose()
    
    # 尝试找到主要内容区域
    main_content = (
        soup.find('main') or
        soup.find('article') or
        soup.find('div', class_=lambda x: x and any(
            keyword in x.lower() for keyword in ['content', 'article', 'post', 'main', 'body']
        )) or
        soup.find('body') or
        soup
    )
    
    # 获取文本
    text = main_content.get_text(separator=' ', strip=True)
    
    # 统计
    # 中文字符（包括中文标点）
    chinese_chars = len([c for c in text if '\u4e00' <= c <= '\u9fff'])
    
    # 英文单词（简单统计，按空格分割）
    words = text.split()
    english_words = len([w for w in words if any(c.isalpha() and ord(c) < 128 for c in w)])
    
    # 总字符数（不包括空格）
    total_chars = len(text.replace(' ', '').replace('\n', '').replace('\t', ''))
    
    # 段落数
    paragraphs = len([p for p in main_content.find_all(['p', 'div']) if p.get_text(strip=True)])
    
    # 链接数
    links = len(main_content.find_all('a', href=True))
    
    return {
        'chinese_chars': chinese_chars,
        'english_words': english_words,
        'total_chars': total_chars,
        'paragraphs': paragraphs,
        'links': links,
        'text_preview': text[:200] + '...' if len(text) > 200 else text
    }


def analyze_page(url: str):
    """
    分析网页
    
    Args:
        url: 要分析的URL
    """
    print(f"正在分析网页: {url}\n")
    
    try:
        # 连接到Chrome
        print("1. 连接到Chrome...")
        manager = BrowserManager(use_stealth=True)
        driver = manager.connect()
        print("✓ 已连接\n")
        
        # 导航到URL（自动等待动态内容）
        print("2. 正在访问页面并等待动态内容加载...")
        manager.navigate_to(url, wait_for_dynamic=True)
        print("✓ 页面已加载（包括动态内容）\n")
        
        # 获取页面信息
        print("4. 获取页面信息...")
        title = manager.get_page_title()
        html_content = manager.get_page_source()
        print(f"✓ 页面标题: {title}\n")
        
        # 统计内容
        print("5. 统计正文内容...")
        stats = count_text_content(html_content)
        
        # 显示结果
        print("\n" + "=" * 60)
        print("📊 页面分析结果")
        print("=" * 60)
        print(f"页面标题: {title}")
        print(f"URL: {url}")
        print()
        print("📝 内容统计:")
        print(f"  中文字符数: {stats['chinese_chars']:,}")
        print(f"  英文单词数: {stats['english_words']:,}")
        print(f"  总字符数: {stats['total_chars']:,}")
        print(f"  段落数: {stats['paragraphs']}")
        print(f"  链接数: {stats['links']}")
        print()
        print("📄 内容预览:")
        print(f"  {stats['text_preview']}")
        print("=" * 60)
        
        # 检查是否需要登录
        if '登录' in html_content or 'login' in html_content.lower():
            print("\n⚠️  注意: 页面可能需要登录才能查看完整内容")
            print("   请确保在Chrome中已登录 xiaobot.net")
        
        # 关闭连接
        manager.close()
        
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        print("\n请确保:")
        print("1. Chrome已启动并启用远程调试")
        print("2. 运行: ./start_chrome.sh")
        print("3. 在Chrome中登录 xiaobot.net")
        sys.exit(1)


if __name__ == "__main__":
    # 默认URL
    url = "https://xiaobot.net/post/0c067106-0f98-4e58-aa24-0b8ff4f8267d"
    
    # 如果提供了命令行参数，使用它
    if len(sys.argv) > 1:
        url = sys.argv[1]
    
    analyze_page(url)
