"""
==========================================================
  Level 4: 动态页面 —— JS 渲染与 API 逆向
==========================================================

  问题来了：
    你用 requests 去爬一个网页，明明浏览器能看到数据，
    但你拿到的 HTML 里什么数据都没有！

  为什么？
    很多现代网站的数据不是直接写在 HTML 里的，
    而是网页加载后，JavaScript 代码再去服务器请求数据填进去。
    requests 只能拿到最初的空壳 HTML，它不会执行 JavaScript。

    类比：
    你买了一本填空练习册（HTML），但答案（数据）是另外一张纸（JS 请求回来的）。
    requests 只拿到了练习册，没拿到答案。

  怎么办？
    最聪明的做法：找到那张"答案纸"的来源 —— 直接请求 API 接口！
"""

import requests
import json


def example1_static_vs_dynamic():
    """示例 1: 对比静态页面和动态页面"""
    print("=" * 60)
    print("  示例 1: 静态页面 vs 动态页面")
    print("=" * 60)

    # 静态页面：数据直接写在 HTML 里，requests 拿到就有
    print("\n  【静态页面】books.toscrape.com:")
    response = requests.get("https://books.toscrape.com/")
    has_data = "product_pod" in response.text
    print(f"    HTML 里有数据吗？{'✅ 有！直接在 HTML 里' if has_data else '❌ 没有'}")

    # 动态页面：HTML 是空壳，数据靠 JS 后加载
    print("\n  【动态页面】quotes.toscrape.com/js/:")
    response = requests.get("https://quotes.toscrape.com/js/")
    has_data = "Albert Einstein" in response.text
    print(f"    HTML 里有数据吗？{'✅ 有' if has_data else '❌ 没有！数据是 JS 后加载的'}")
    print("    → requests 拿不到！因为它不执行 JavaScript")


def example2_find_api():
    """示例 2: 用 F12 找到真实 API，直接请求"""
    print("\n" + "=" * 60)
    print("  示例 2: 直接请求 API（最聪明的方法）")
    print("=" * 60)

    print("""
  ╔═══════════════════════════════════════════════╗
  ║  如何用 F12 找到隐藏的 API 接口：              ║
  ║                                               ║
  ║  1. 打开浏览器，进入目标网页                     ║
  ║  2. 按 F12 打开开发者工具                       ║
  ║  3. 点击上方的 "Network"（网络）选项卡           ║
  ║  4. 点击 "Fetch/XHR" 过滤器                    ║
  ║     （只看数据请求，过滤掉图片、CSS等）           ║
  ║  5. 刷新网页，观察出现了哪些请求                  ║
  ║  6. 逐个点击，看 Response 里哪个有你要的数据      ║
  ║  7. 找到后，复制它的 URL → 用 requests 请求      ║
  ╚═══════════════════════════════════════════════╝
    """)

    # 这个 API 地址就是通过上面的方法找到的
    api_url = "https://quotes.toscrape.com/api/quotes?page=1"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    }

    response = requests.get(api_url, headers=headers)

    # API 直接返回 JSON 数据，比解析 HTML 简单 10 倍！
    data = response.json()

    # ─────────────────────────────────────────────
    # dict.get(键名, 默认值)
    #
    # 做了什么：从字典里取值，但比 dict["键名"] 更安全
    #
    # 对比：
    #   data["不存在的键"]       → 程序崩溃（抛出 KeyError）
    #   data.get("不存在的键")   → 不崩溃，返回 None
    #   data.get("不存在的键", 0) → 不崩溃，返回你指定的默认值 0
    #
    # 要填什么：
    #   第 1 个参数: 键名
    #   第 2 个参数: 找不到时返回什么（可选，不填就是 None）
    # ─────────────────────────────────────────────
    print(f"  是否还有下一页: {data.get('has_next', '不知道')}")
    print(f"  当前第几页: {data.get('page', '不知道')}")
    print(f"  本页有多少条: {len(data.get('quotes', []))}")

    print(f"\n  前 3 条名言:")
    for i, quote in enumerate(data.get("quotes", [])[:3], 1):
        text = quote.get("text", "")
        author = quote.get("author", {})
        author_name = author.get("name", "") if isinstance(author, dict) else author
        print(f"    {i}. 💬 {text[:60]}...")
        print(f"       —— {author_name}")


def example3_api_pagination():
    """示例 3: API 翻页爬取所有数据"""
    print("\n" + "=" * 60)
    print("  示例 3: API 翻页爬取")
    print("=" * 60)

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    }

    all_quotes = []
    page = 1

    while True:   # 一直循环，直到没有下一页
        api_url = f"https://quotes.toscrape.com/api/quotes?page={page}"
        response = requests.get(api_url, headers=headers)
        data = response.json()

        quotes = data.get("quotes", [])

        # ─────────────────────────────────────────────
        # list.extend(另一个列表)
        #
        # 做了什么：把另一个列表里的元素一个一个加到当前列表后面
        #
        # 和 append 的区别：
        #   菜篮子.append([苹果, 香蕉])  → 菜篮子里多了一个袋子：[苹果, 香蕉]
        #   菜篮子.extend([苹果, 香蕉])  → 菜篮子里直接多了苹果和香蕉
        # ─────────────────────────────────────────────
        all_quotes.extend(quotes)

        print(f"  ✅ 第 {page} 页: 本页 {len(quotes)} 条，累计 {len(all_quotes)} 条")

        # has_next 为 False 时说明没有下一页了
        if not data.get("has_next", False):
            break
        page += 1

    print(f"\n  🎉 全部爬完！共 {len(all_quotes)} 条名言")

    # ─────────────────────────────────────────────
    # json.dump(数据, 文件, ensure_ascii=False, indent=2)
    #
    # 做了什么：把 Python 数据保存成 JSON 文件
    #          就像把内存里的东西"存档"到硬盘
    #
    # 要填什么：
    #   第 1 个参数: 要保存的数据（字典、列表等）
    #   第 2 个参数: 打开的文件对象
    #   ensure_ascii=False → 中文直接保存（不然中文会变成 \u4e2d 这样的乱码）
    #   indent=2 → 缩进 2 格，让文件看起来整齐
    #
    # 相关函数（一起记住）：
    #   json.dump(数据, 文件)     → 数据 → 写入文件
    #   json.dumps(数据)         → 数据 → 变成 JSON 字符串
    #   json.load(文件)          → 从文件 → 读出数据
    #   json.loads(字符串)       → 从 JSON 字符串 → 变成数据
    # ─────────────────────────────────────────────
    output_file = "quotes_api.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_quotes, f, ensure_ascii=False, indent=2)
    print(f"  📁 已保存到 {output_file}")


def main():
    example1_static_vs_dynamic()
    example2_find_api()
    example3_api_pagination()


if __name__ == "__main__":
    main()
