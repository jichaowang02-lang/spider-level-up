"""
==========================================================
  Level 5: 浏览器自动化 —— Selenium / Playwright
==========================================================

  问题来了：
    有些网站的 API 接口加密太复杂，根本破解不了。
    或者需要点击按钮、拖动滑块、输入文字等复杂操作。

  怎么办？
    既然 requests 是"迷你浏览器"不够用了，
    那就请出真正的浏览器！

    Playwright / Selenium 就是"遥控器"，
    用代码遥控一个真正的 Chrome 浏览器帮你干活。
    浏览器能做的事情，它们都能做。

  安装：
    Playwright:  pip install playwright && playwright install chromium
    Selenium:    pip install selenium webdriver-manager
"""


def example_playwright():
    """示例 1: 用 Playwright 遥控浏览器"""
    print("=" * 60)
    print("  示例 1: Playwright 爬取动态页面")
    print("=" * 60)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  ⚠️ 请先安装:")
        print("     pip install playwright")
        print("     playwright install chromium")
        return

    # ─────────────────────────────────────────────
    # sync_playwright()
    #
    # 做了什么：启动 Playwright 引擎
    # 必须用 with 语句包裹，用完自动清理资源
    # （就像用完遥控器要关掉电源）
    # ─────────────────────────────────────────────
    with sync_playwright() as p:

        # ─────────────────────────────────────────────
        # p.chromium.launch(headless=True/False)
        #
        # 做了什么：打开一个 Chrome 浏览器
        #
        # 要填什么：
        #   headless=True  → 隐身模式：浏览器在后台运行，你看不到窗口（默认）
        #   headless=False → 可视模式：弹出浏览器窗口，你能看到它在操作（调试用）
        #   slow_mo=1000   → 每个操作间隔 1000 毫秒，方便你看清动作（调试用）
        #
        # 拿回什么：一个浏览器对象
        #
        # 也能用其他浏览器引擎：
        #   p.firefox.launch()  → 打开 Firefox
        #   p.webkit.launch()   → 打开 Safari 内核
        # ─────────────────────────────────────────────
        browser = p.chromium.launch(headless=True)

        # ─────────────────────────────────────────────
        # browser.new_page()
        #
        # 做了什么：在浏览器里新开一个标签页
        # 拿回什么：一个 Page 对象，之后所有操作都在这个标签页上做
        # ─────────────────────────────────────────────
        page = browser.new_page()

        # ─────────────────────────────────────────────
        # page.goto(网址)
        #
        # 做了什么：让浏览器访问这个网址
        #          等于你在地址栏输入网址按回车
        #
        # 可选参数：
        #   wait_until="networkidle" → 等到所有网络请求都完成再继续
        #   （确保页面完全加载好）
        # ─────────────────────────────────────────────
        page.goto("https://quotes.toscrape.com/js/")

        # ─────────────────────────────────────────────
        # page.wait_for_selector("CSS 选择器")
        #
        # 做了什么：等，一直等，等到这个元素出现在页面上
        #          因为 JS 加载数据需要时间，不等的话可能还没加载出来
        #          就像你等外卖，外卖没到你就不开始吃
        #
        # 要填什么："CSS 选择器"（和 BeautifulSoup 的 select 一样）
        # 拿回什么：找到的那个元素
        # ⚠️ 默认等 30 秒，超时会报错
        # ─────────────────────────────────────────────
        page.wait_for_selector(".quote")

        # ─────────────────────────────────────────────
        # page.query_selector_all("CSS 选择器")
        #
        # 做了什么：找到页面上所有匹配的元素
        #          就像 BeautifulSoup 的 soup.select()
        #
        # 拿回什么：列表，装着所有找到的元素
        #
        # 还有：
        #   page.query_selector("选择器") → 只找第一个（可能返回 None）
        # ─────────────────────────────────────────────
        quotes = page.query_selector_all(".quote")
        print(f"\n  找到 {len(quotes)} 条名言:\n")

        for i, quote in enumerate(quotes[:5], 1):
            # ─────────────────────────────────────────────
            # element.inner_text()
            #
            # 做了什么：拿到这个元素里面的文字
            #          就像 BeautifulSoup 的 .text
            #
            # 还有：
            #   element.get_attribute("属性名") → 拿属性值（像 href、src 等）
            #   element.inner_html()           → 拿内部的 HTML 代码
            # ─────────────────────────────────────────────
            text = quote.query_selector(".text").inner_text()
            author = quote.query_selector(".author").inner_text()
            print(f"  {i}. 💬 {text}")
            print(f"     —— {author}\n")

        # ─────────────────────────────────────────────
        # browser.close()
        #
        # 做了什么：关闭浏览器，释放内存
        # ⚠️ 一定要关！不关的话浏览器进程会一直占着你的电脑内存
        # ─────────────────────────────────────────────
        browser.close()
        print("  ✅ 完成")


def example_playwright_pagination():
    """示例 2: 自动翻页（遥控浏览器点击"下一页"）"""
    print("\n" + "=" * 60)
    print("  示例 2: 自动翻页")
    print("=" * 60)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  ⚠️ 请先安装 Playwright")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        all_quotes = []
        page_num = 1

        page.goto("https://quotes.toscrape.com/js/")

        while True:
            page.wait_for_selector(".quote")
            quotes = page.query_selector_all(".quote")

            for quote in quotes:
                text = quote.query_selector(".text").inner_text()
                author = quote.query_selector(".author").inner_text()
                all_quotes.append({"text": text, "author": author})

            print(f"  ✅ 第 {page_num} 页完成，累计 {len(all_quotes)} 条")

            # 找"Next"按钮
            next_btn = page.query_selector("li.next a")
            if not next_btn:
                break   # 没有了 → 全部爬完

            # ─────────────────────────────────────────────
            # element.click()
            #
            # 做了什么：模拟鼠标点击这个元素
            #          Playwright 会自动帮你：
            #          1. 把页面滚到元素可见的位置
            #          2. 等元素变成可以点击的状态
            #          3. 执行点击
            # ─────────────────────────────────────────────
            next_btn.click()

            # ─────────────────────────────────────────────
            # page.wait_for_load_state("networkidle")
            #
            # 做了什么：等到页面的网络请求全部结束
            #          确保新一页的数据已经加载完
            #
            # 可选值：
            #   "load"         → 等页面基本加载完
            #   "networkidle"  → 等所有网络请求都结束（最保险）
            # ─────────────────────────────────────────────
            page.wait_for_load_state("networkidle")
            page_num += 1

        browser.close()
        print(f"\n  🎉 共爬取 {len(all_quotes)} 条名言")


def example_selenium():
    """示例 3: 用 Selenium 遥控浏览器"""
    print("\n" + "=" * 60)
    print("  示例 3: Selenium 版本")
    print("=" * 60)

    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        from webdriver_manager.chrome import ChromeDriverManager
    except ImportError:
        print("  ⚠️ 请先安装: pip install selenium webdriver-manager")
        return

    # ─────────────────────────────────────────────
    # Options() + add_argument()
    #
    # 做了什么：配置浏览器的启动选项
    #          就像出门前决定穿什么衣服
    #
    # 常用选项：
    #   "--headless"  → 隐身模式，不弹出窗口
    #   "--disable-blink-features=AutomationControlled"
    #       → 隐藏"我是自动化程序"的标记，降低被识别的风险
    # ─────────────────────────────────────────────
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-blink-features=AutomationControlled")

    # ─────────────────────────────────────────────
    # ChromeDriverManager().install()
    #
    # 做了什么：自动下载和你电脑上 Chrome 版本匹配的驱动程序
    #          （Selenium 需要一个"翻译"才能和 Chrome 对话）
    # 拿回什么：驱动程序的文件路径（字符串）
    #
    # webdriver.Chrome(service=..., options=...)
    #   做了什么：启动 Chrome 浏览器
    #   拿回什么：driver 对象，用它控制浏览器的一切
    # ─────────────────────────────────────────────
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    try:
        # driver.get(网址) → 访问网页（和 page.goto 一样）
        driver.get("https://quotes.toscrape.com/js/")

        # ─────────────────────────────────────────────
        # WebDriverWait(driver, 超时秒数).until(条件)
        #
        # 做了什么：等，等到某个条件满足，或者超时报错
        #          就像 Playwright 的 wait_for_selector，但写法不同
        #
        # 条件怎么写？用 EC (Expected Conditions)：
        #   EC.presence_of_element_located(定位器) → 等元素出现
        #   EC.element_to_be_clickable(定位器)     → 等元素可以点击
        #
        # 定位器是一个元组 (找法, 值)：
        #   (By.CLASS_NAME, "quote")     → 按 class 名找
        #   (By.CSS_SELECTOR, ".quote")  → 按 CSS 选择器找
        #   (By.ID, "main")             → 按 id 找
        # ─────────────────────────────────────────────
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "quote"))
        )

        # ─────────────────────────────────────────────
        # driver.find_elements(By.XXX, 值)
        #
        # 做了什么：找到所有匹配的元素
        #          就像 Playwright 的 query_selector_all
        #
        # driver.find_element(By.XXX, 值) → 只找第一个
        #
        # element.text → 元素的文字内容
        #   注意：Selenium 用 .text 属性，不需要加括号
        #         Playwright 用 .inner_text() 方法，需要加括号
        # ─────────────────────────────────────────────
        quotes = driver.find_elements(By.CLASS_NAME, "quote")
        print(f"\n  找到 {len(quotes)} 条名言:\n")

        for i, quote in enumerate(quotes[:5], 1):
            text = quote.find_element(By.CLASS_NAME, "text").text
            author = quote.find_element(By.CLASS_NAME, "author").text
            print(f"  {i}. 💬 {text}")
            print(f"     —— {author}\n")

        print("  ✅ 完成")

    finally:
        # ─────────────────────────────────────────────
        # driver.quit()
        #
        # 做了什么：关闭浏览器 + 结束驱动进程
        # ⚠️ 放在 finally 里确保即使代码出错也能关闭
        #
        # 对比 driver.close()：只关当前标签页，浏览器还在
        # ─────────────────────────────────────────────
        driver.quit()


def main():
    print("本程序包含 3 个示例:\n")
    example_playwright()
    example_playwright_pagination()
    example_selenium()


if __name__ == "__main__":
    main()
