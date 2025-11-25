"""测试反检测措施是否生效"""

import sys
from src.browser_manager import BrowserManager


def test_webdriver_detection():
    """测试webdriver是否被隐藏"""
    print("=== 测试反检测措施 ===\n")
    
    try:
        # 连接到Chrome
        print("1. 连接到Chrome...")
        manager = BrowserManager(use_stealth=True)
        driver = manager.connect()
        print("✓ 已连接\n")
        
        # 测试webdriver属性
        print("2. 检查 navigator.webdriver...")
        webdriver_value = driver.execute_script("return navigator.webdriver")
        if webdriver_value is None or webdriver_value is False:
            print(f"✓ navigator.webdriver = {webdriver_value} (已隐藏)")
        else:
            print(f"✗ navigator.webdriver = {webdriver_value} (未隐藏)")
        print()
        
        # 测试chrome对象
        print("3. 检查 window.chrome...")
        has_chrome = driver.execute_script("return typeof window.chrome !== 'undefined'")
        if has_chrome:
            print("✓ window.chrome 存在")
        else:
            print("✗ window.chrome 不存在")
        print()
        
        # 测试plugins
        print("4. 检查 navigator.plugins...")
        plugins_length = driver.execute_script("return navigator.plugins.length")
        print(f"✓ navigator.plugins.length = {plugins_length}")
        print()
        
        # 测试languages
        print("5. 检查 navigator.languages...")
        languages = driver.execute_script("return navigator.languages")
        print(f"✓ navigator.languages = {languages}")
        print()
        
        # 测试userAgent
        print("6. 检查 navigator.userAgent...")
        user_agent = driver.execute_script("return navigator.userAgent")
        print(f"✓ User-Agent: {user_agent[:80]}...")
        print()
        
        # 完整的检测测试
        print("7. 运行完整的自动化检测测试...")
        detection_script = """
        const tests = {
            webdriver: navigator.webdriver,
            chrome: typeof window.chrome !== 'undefined',
            permissions: typeof navigator.permissions !== 'undefined',
            plugins: navigator.plugins.length > 0,
            languages: navigator.languages.length > 0
        };
        return tests;
        """
        results = driver.execute_script(detection_script)
        
        print("检测结果:")
        for key, value in results.items():
            status = "✓" if (key == 'webdriver' and not value) or (key != 'webdriver' and value) else "✗"
            print(f"  {status} {key}: {value}")
        print()
        
        # 总结
        print("=== 总结 ===")
        if results['webdriver'] is None or results['webdriver'] is False:
            print("✓ 反检测措施已生效")
            print("✓ 浏览器看起来像正常用户")
        else:
            print("✗ 仍然可能被检测为自动化")
            print("⚠️  建议检查Chrome启动参数")
        
        manager.close()
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        print("\n请确保:")
        print("1. Chrome已启动并启用远程调试")
        print("2. 运行: ./start_chrome.sh")
        sys.exit(1)


if __name__ == "__main__":
    test_webdriver_detection()
