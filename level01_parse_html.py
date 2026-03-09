"""
==========================================================
  Level 1: 解析 HTML —— 从网页里挑出你要的东西
==========================================================

  上一节我们拿到了整个网页的 HTML 代码，但那是一大坨文字。
  就像你去超市，不是把整个超市搬回家，而是只挑你要的商品。

  BeautifulSoup 就是帮你从 HTML 这个"大超市"里找到你要的"商品"的工具。

  准备工作：
    pip install requests beautifulsoup4 lxml
"""

import requests
from bs4 import BeautifulSoup
import csv


def example1_single_page():
    """示例 1: 从一个页面里提取书名和价格"""
    print("=" * 60)
    print("  示例 1: 提取书名和价格")
    print("=" * 60)

    url = "https://books.toscrape.com/"
    response = requests.get(url)

    # ─────────────────────────────────────────────
    # BeautifulSoup(HTML内容, 解析器)
    #
    # 做了什么：把一大坨 HTML 文字变成一棵"树"
    #          变成树之后，就可以用各种方法快速找到你要的东西
    #          就像把一堆零散的乐高按说明书搭好，你就能轻松找到某个零件
    #
    # 要填什么：
    #   第 1 个参数 (字符串): 要解析的 HTML 内容
    #   第 2 个参数 (字符串): 用哪个解析器来解析
    #     "lxml"        → 又快又好（推荐！需要 pip install lxml）
    #     "html.parser" → Python 自带的，不用额外安装
    #
    # 拿回什么：一个 BeautifulSoup 对象，你可以在上面搜索任何元素
    # ─────────────────────────────────────────────
    soup = BeautifulSoup(response.text, "lxml")

    # ─────────────────────────────────────────────
    # soup.select("CSS 选择器")
    #
    # 做了什么：在整个网页里搜索符合条件的所有元素
    #          就像在图书馆里搜索"所有计算机类的书"
    #
    # 要填什么：一个 CSS 选择器字符串，常用写法：
    #   "div"            → 找所有 <div> 标签
    #   ".price"         → 找所有 class="price" 的元素（注意前面有个点 .）
    #   "#main"          → 找 id="main" 的元素（注意前面有个 #）
    #   "div.price"      → 找 class="price" 的 <div>
    #   "h3 a"           → 找 <h3> 里面的 <a>（中间有空格 = 后代）
    #   "div > p"        → 找 <div> 的直接子元素 <p>（> = 直接孩子）
    #
    # 拿回什么：一个列表，装着所有找到的元素
    #          找不到就返回空列表 []
    # ─────────────────────────────────────────────
    books = soup.select("article.product_pod")
    # ↑ 意思是：找到所有 class 包含 "product_pod" 的 <article> 标签
    # 网页上每本书都装在这样的标签里

    for i, book in enumerate(books, 1):
        # ─────────────────────────────────────────────
        # soup.select_one("CSS 选择器")
        #
        # 和 select() 一模一样，但只找第一个
        # 就像你说"帮我找一本计算机的书"——只要一本就够了
        #
        # 拿回什么：找到 → 那个元素；找不到 → None
        # ─────────────────────────────────────────────

        # ─────────────────────────────────────────────
        # 元素["属性名"]
        #
        # 做了什么：获取 HTML 标签上的某个属性
        # 比如 <a href="https://..." title="书名"> 中：
        #   元素["href"]  → "https://..."
        #   元素["title"] → "书名"
        #
        # ⚠️ 如果属性不存在会报错！
        #    安全写法：元素.get("属性名", "默认值")
        # ─────────────────────────────────────────────
        title = book.select_one("h3 a")["title"]
        # ↑ 意思是：在这本书的区域里，找到 <h3> 里的 <a> 标签，取它的 title 属性

        # ─────────────────────────────────────────────
        # 元素.text
        #
        # 做了什么：拿到标签里面的纯文字，去掉所有 HTML 标记
        # 比如 <span class="price">£51.77</span> → "£51.77"
        # ─────────────────────────────────────────────
        price = book.select_one(".price_color").text

        print(f"  {i:2d}. 📖 {title}  |  💰 {price}")

    print(f"\n共找到 {len(books)} 本书")


def example2_multi_page():
    """示例 2: 翻页爬取 + 保存成 CSV 文件"""
    print("\n" + "=" * 60)
    print("  示例 2: 翻页爬取（前 3 页）+ 保存 CSV")
    print("=" * 60)

    all_books = []

    for page in range(1, 4):  # range(1, 4) → 生成 1, 2, 3
        # 观察网址规律：page-1.html, page-2.html, page-3.html
        # 用 f-string 把页码拼进去
        url = f"https://books.toscrape.com/catalogue/page-{page}.html"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "lxml")

        for book in soup.select("article.product_pod"):
            title = book.select_one("h3 a")["title"]
            price = book.select_one(".price_color").text
            # ─────────────────────────────────────────────
            # list.append(东西)
            #
            # 做了什么：往列表末尾加一个元素
            # 就像排队时又来了一个人站在队尾
            # ─────────────────────────────────────────────
            all_books.append({"title": title, "price": price})

        print(f"  ✅ 第 {page} 页完成，累计 {len(all_books)} 本书")

    # ─────────────────────────────────────────────
    # csv.DictWriter(文件, 列名列表)
    #
    # 做了什么：创建一个 CSV 写入工具
    #          CSV 就是 Excel 能打开的表格文件
    #
    # 要填什么：
    #   第 1 个参数: 已打开的文件
    #   fieldnames: 表头（列名），比如 ["title", "price"]
    #
    # 然后调用：
    #   .writeheader()       → 写第一行表头
    #   .writerows(数据列表) → 把所有数据写进去
    # ─────────────────────────────────────────────

    # ─────────────────────────────────────────────
    # open() 参数说明：
    #   "w"               → 写入模式（会覆盖旧文件）
    #   newline=""         → 防止 Windows 上出现多余空行
    #   encoding="utf-8-sig" → 让 Excel 打开时中文不乱码
    #     （普通的 utf-8 Excel 可能乱码，加了 sig 就不会）
    # ─────────────────────────────────────────────
    output_file = "books.csv"
    with open(output_file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price"])
        writer.writeheader()       # 写表头
        writer.writerows(all_books)  # 写数据

    print(f"\n📁 已保存 {len(all_books)} 本书到 {output_file}")


def main():
    example1_single_page()
    example2_multi_page()


if __name__ == "__main__":
    main()
