"""反检测措施 - 帮助绕过常见的反爬虫检测"""

from selenium.webdriver.chrome.options import Options


def get_stealth_options() -> Options:
    """
    获取隐蔽模式的Chrome选项，减少被检测为自动化的可能性。
    
    Returns:
        配置好的Chrome Options
    """
    options = Options()
    
    # 基本的反检测设置
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # 设置真实的User-Agent
    options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # 禁用webdriver标志
    options.add_argument('--disable-dev-shm-usage')
    
    # 设置窗口大小（避免headless检测）
    options.add_argument('--window-size=1920,1080')
    
    return options


def inject_stealth_js(driver):
    """
    注入JavaScript来隐藏自动化特征。
    
    Args:
        driver: Selenium WebDriver实例
    """
    # 覆盖navigator.webdriver属性
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        '''
    })
    
    # 覆盖Chrome对象
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            window.chrome = {
                runtime: {}
            };
        '''
    })
    
    # 覆盖permissions
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );
        '''
    })
    
    # 覆盖plugins
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
        '''
    })
    
    # 覆盖languages
    driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
        'source': '''
            Object.defineProperty(navigator, 'languages', {
                get: () => ['zh-CN', 'zh', 'en-US', 'en']
            });
        '''
    })


def add_random_delays():
    """
    返回随机延迟时间（秒），模拟人类行为。
    
    Returns:
        随机延迟时间（1-3秒之间）
    """
    import random
    return random.uniform(1.0, 3.0)


def simulate_human_behavior(driver):
    """
    模拟人类浏览行为。
    
    Args:
        driver: Selenium WebDriver实例
    """
    import time
    import random
    
    # 随机滚动页面
    scroll_height = driver.execute_script("return document.body.scrollHeight")
    current_position = 0
    
    # 分段滚动
    while current_position < scroll_height:
        # 随机滚动距离
        scroll_distance = random.randint(100, 500)
        current_position += scroll_distance
        
        driver.execute_script(f"window.scrollTo(0, {current_position});")
        
        # 随机停顿
        time.sleep(random.uniform(0.1, 0.5))
    
    # 滚回顶部
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(random.uniform(0.5, 1.0))
