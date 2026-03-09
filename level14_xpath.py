"""
==========================================================
  Level 14: XPath —— 另一种找元素的方法
==========================================================

  之前我们用 CSS 选择器（BeautifulSoup 的 select）来找元素，
  XPath 是另一种定位网页元素的语言，在某些场景下比 CSS 更强大。

  CSS vs XPath：
    CSS 选择器 → 像告诉出租车司机"去XX路XX号"
    XPath      → 像告诉他"先左转再右转，第三栋楼"（可以描述路径）

  XPath 比 CSS 强在哪里？
    - 可以往"上"找（找父元素）
    - 可以用文本内容来找元素
    - 可以用更复杂的条件筛选
    - Selenium/Playwright/Scrapy 都支持 XPath

  准备工作：
    pip install lxml requests
"""

import requests
from lxml import etree


def example1_basics():
    """示例 1: XPath 基础语法"""
    print("=" * 60)
    print("  示例 1: XPath 基础")
    print("=" * 60)

    # 获取网页
    response = requests.get("https://books.toscrape.com/")

    # ─────────────────────────────────────────────
    # etree.HTML(HTML字符串)
    #
    # 做了什么：把 HTML 文字解析成一棵"树"
    #          和 BeautifulSoup 类似，但用的是 lxml 库
    #
    # 安装：pip install lxml
    #
    # 拿回什么：Element 对象，可以用 XPath 在上面搜索
    # ─────────────────────────────────────────────
    tree = etree.HTML(response.text)

    # ─────────────────────────────────────────────
    # tree.xpath(XPath表达式)
    #
    # 做了什么：用 XPath 语法在 HTML 树中搜索元素
    #
    # 拿回什么：列表，装着所有匹配的元素或文本
    #
    # XPath 语法速查（把 HTML 想象成一棵家族树）：
    #
    #   //div        → 找到页面上所有的 <div>（不管在哪一层）
    #   /html/body   → 从根节点开始，精确找到 <html> 下的 <body>
    #   .//div       → 从当前节点开始，找所有 <div>
    #
    #   //div[@class="price"] → 找 class="price" 的 <div>
    #   //a[@href]            → 找有 href 属性的 <a>
    #   //a/@href             → 直接取 <a> 的 href 属性值
    #
    #   //h3/a/text()         → 取 <h3> 里 <a> 的文字
    #   //div[1]              → 第 1 个 <div>（XPath 从 1 开始数！）
    #   //div[last()]         → 最后一个 <div>
    #
    # 高级用法（CSS 做不到的）：
    #   //a[contains(text(), "Next")]  → 找文字包含 "Next" 的 <a>
    #   //span/..                      → 找 <span> 的父元素
    #   //div[contains(@class, "prod")] → class 包含 "prod" 的 <div>
    # ─────────────────────────────────────────────

    # 提取所有书名
    titles = tree.xpath('//article[@class="product_pod"]//h3/a/@title')
    print(f"  共找到 {len(titles)} 本书:")
    for i, title in enumerate(titles[:5], 1):
        print(f"    {i}. {title}")

    # 提取所有价格
    prices = tree.xpath('//p[@class="price_color"]/text()')
    print(f"\n  前 5 个价格: {prices[:5]}")


def example2_vs_css():
    """示例 2: XPath vs CSS 对比"""
    print("\n" + "=" * 60)
    print("  示例 2: XPath vs CSS 选择器对比")
    print("=" * 60)

    html = """
    <div class="container">
        <div class="product">
            <h3>商品A</h3>
            <span class="price">¥128</span>
            <span class="stock">有货</span>
        </div>
        <div class="product">
            <h3>商品B</h3>
            <span class="price">¥256</span>
            <span class="stock">缺货</span>
        </div>
        <div class="product">
            <h3>商品C</h3>
            <span class="price">¥99</span>
            <span class="stock">有货</span>
        </div>
    </div>
    """
    tree = etree.HTML(html)

    print("  ┌──────────────────────────────────────┐")
    print("  │  同样的任务，CSS vs XPath 怎么写      │")
    print("  ├──────────────────────────────────────┤")

    # 1. 找所有商品名
    names = tree.xpath('//div[@class="product"]/h3/text()')
    print(f"  │  所有商品名:                         │")
    print(f"  │    CSS:   .product h3               │")
    print(f"  │    XPath: //div[@class='product']/h3 │")
    print(f"  │    结果: {names}")

    # 2. 找包含"有货"文字的商品（CSS 做不到！XPath 能！）
    in_stock = tree.xpath('//span[text()="有货"]/../h3/text()')
    print(f"  │                                      │")
    print(f"  │  有货的商品:                          │")
    print(f"  │    CSS:   做不到!                     │")
    print(f"  │    XPath: //span[text()='有货']/../h3 │")
    print(f"  │    结果: {in_stock}")

    # 3. 找父元素（CSS 也做不到！）
    parent = tree.xpath('//span[@class="price"]/..')
    print(f"  │                                      │")
    print(f"  │  从子元素找父元素:                     │")
    print(f"  │    CSS:   做不到!                     │")
    print(f"  │    XPath: //span[@class='price']/..  │")
    print(f"  │    父元素tag: {[p.tag for p in parent]}")
    print(f"  └──────────────────────────────────────┘")


def example3_advanced():
    """示例 3: XPath 高级用法"""
    print("\n" + "=" * 60)
    print("  示例 3: XPath 高级用法")
    print("=" * 60)

    response = requests.get("https://books.toscrape.com/")
    tree = etree.HTML(response.text)

    # contains() — 模糊匹配
    # 找 class 包含 "price" 的所有元素
    prices = tree.xpath('//*[contains(@class, "price")]/text()')
    print(f"  contains 模糊匹配: {prices[:3]}...")

    # position() — 取特定位置
    # 取第 1 到第 3 本书的书名
    first_three = tree.xpath('(//article[@class="product_pod"]//h3/a/@title)[position()<=3]')
    print(f"  取前 3 本: {first_three}")

    # string() — 获取元素所有文本（包括子元素的）
    first_product = tree.xpath('//article[@class="product_pod"][1]')
    if first_product:
        # ─────────────────────────────────────────────
        # etree.tostring(元素, encoding="unicode")
        #
        # 做了什么：把元素转回 HTML 字符串
        # 调试时很有用，可以看看你找到的到底是什么
        # ─────────────────────────────────────────────
        html_str = etree.tostring(first_product[0], encoding="unicode")
        print(f"  第 1 本书的 HTML (前 100 字): {html_str[:100]}...")


def main():
    example1_basics()
    example2_vs_css()
    example3_advanced()


if __name__ == "__main__":
    main()
