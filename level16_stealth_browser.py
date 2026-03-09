"""
==========================================================
  Level 16: 浏览器指纹反检测 —— 让自动化浏览器更像人
==========================================================

  问题来了：
    你用了 Selenium / Playwright，但网站还是识别出你是爬虫！
    因为自动化浏览器有很多"指纹"暴露了身份。

  什么是浏览器指纹？
    网站会检查你浏览器的很多细节来判断你是不是机器人：
    - navigator.webdriver 属性（自动化浏览器这个值是 true）
    - 屏幕分辨率、时区、语言
    - WebGL 渲染器信息
    - Canvas 画布指纹
    - 字体列表
    - ...

  类比：
    你穿了人类的衣服，但是走路姿势像机器人。
    网站就是通过这些"走路姿势"来识别你的。

  安装：
    pip install playwright
    playwright install chromium
"""


def example1_detection():
    """示例 1: 检测你的浏览器是否暴露"""
    print("=" * 60)
    print("  示例 1: 自动化浏览器的暴露点")
    print("=" * 60)

    print("""
  网站常用的检测手段：

  ┌─────────────────────────────┬───────────────────────────────┐
  │  检测项                     │  正常浏览器 vs 自动化浏览器     │
  ├─────────────────────────────┼───────────────────────────────┤
  │  navigator.webdriver        │  undefined  vs  true          │
  │  Chrome DevTools Protocol   │  不存在    vs  存在            │
  │  window.chrome              │  存在      vs  可能不存在      │
  │  User-Agent 中的 "HeadlessChrome" │  没有 vs 有             │
  │  屏幕大小                    │  正常      vs  奇怪的值       │
  │  插件列表                    │  有插件    vs  空的            │
  │  WebGL 渲染器               │  显卡名    vs  "SwiftShader"  │
  └─────────────────────────────┴───────────────────────────────┘

  你可以访问以下网站测试你的浏览器是否暴露：
    https://bot.sannysoft.com/
    https://abrahamjuliot.github.io/creepjs/
    """)


def example2_stealth_playwright():
    """示例 2: 用 Playwright 隐藏自动化特征"""
    print("\n" + "=" * 60)
    print("  示例 2: Playwright Stealth 模式")
    print("=" * 60)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  ⚠️ 请先安装 Playwright")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ─────────────────────────────────────────────
        # browser.new_context(**设置)
        #
        # 做了什么：创建一个浏览器环境（比 new_page 更高级）
        #          可以设置各种"伪装"参数
        #
        # 常用伪装参数：
        #   viewport    → 窗口大小（别用太奇怪的尺寸）
        #   user_agent  → 自定义 UA
        #   locale      → 语言设置
        #   timezone_id → 时区
        #   geolocation → GPS 位置
        # ─────────────────────────────────────────────
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},  # 常见的显示器分辨率
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
        )

        page = context.new_page()

        # ─────────────────────────────────────────────
        # page.add_init_script(JS代码)
        #
        # 做了什么：在页面加载前注入 JavaScript 代码
        #          在页面的 JS 运行之前先把"指纹"改掉
        #          就像进门之前先把机器人走路姿势改成人类的
        #
        # 要填什么：一段 JS 代码字符串
        # ─────────────────────────────────────────────
        stealth_js = """
        // 1. 隐藏 webdriver 标记（最重要的一个）
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });

        // 2. 伪造 chrome 对象
        window.chrome = {
            runtime: {},
            loadTimes: function() {},
            csi: function() {},
            app: {}
        };

        // 3. 伪造插件列表（正常浏览器至少有几个插件）
        Object.defineProperty(navigator, 'plugins', {
            get: () => [
                { name: 'Chrome PDF Plugin' },
                { name: 'Chrome PDF Viewer' },
                { name: 'Native Client' },
            ]
        });

        // 4. 伪造语言列表
        Object.defineProperty(navigator, 'languages', {
            get: () => ['zh-CN', 'zh', 'en']
        });

        // 5. 修改 permissions query（有些检测会查这个）
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) =>
            parameters.name === 'notifications'
                ? Promise.resolve({ state: Notification.permission })
                : originalQuery(parameters);
        """

        page.add_init_script(stealth_js)

        # 测试
        page.goto("https://bot.sannysoft.com/")
        page.wait_for_timeout(3000)

        # 检查 webdriver 属性
        is_webdriver = page.evaluate("() => navigator.webdriver")
        print(f"  navigator.webdriver = {is_webdriver}")
        print(f"  {'❌ 暴露了' if is_webdriver else '✅ 隐藏成功！'}")

        # 截图保存测试结果
        page.screenshot(path="stealth_test.png")
        print(f"  📸 测试页面截图已保存: stealth_test.png")

        browser.close()


def example3_tips():
    """示例 3: 更多反检测技巧"""
    print("\n" + "=" * 60)
    print("  示例 3: 实用反检测技巧")
    print("=" * 60)

    print("""
  1️⃣  使用 playwright-stealth 库（自动注入所有反检测脚本）
     pip install playwright-stealth
     ┌──────────────────────────────────────────────┐
     │ from playwright.sync_api import sync_playwright│
     │ from playwright_stealth import stealth_sync   │
     │                                              │
     │ with sync_playwright() as p:                 │
     │     browser = p.chromium.launch()             │
     │     page = browser.new_page()                │
     │     stealth_sync(page)  # 一行搞定！          │
     │     page.goto("https://目标网站")              │
     └──────────────────────────────────────────────┘

  2️⃣  使用非 headless 模式 + xvfb（Linux 服务器上）
     在服务器上模拟一个虚拟显示器，让浏览器以为有屏幕

  3️⃣  模拟人类行为
     - 随机等待时间（不要固定间隔）
     - 随机鼠标移动
     - 随机滚动页面
     - 模拟打字速度（一个一个字输入，不要一次粘贴）

  4️⃣  使用指纹浏览器（更高级的方案）
     如 AdsPower、Multilogin —— 每个窗口都有不同的指纹
    """)


def main():
    example1_detection()
    example2_stealth_playwright()
    example3_tips()


if __name__ == "__main__":
    main()
