"""
==========================================================
  Level 10: 高性能爬虫 —— 多线程、异步、Scrapy
==========================================================

  问题来了：
    一个一个请求太慢了！爬 1000 页要等半天！

  类比：
    你一个人搬砖，一次搬一块，搬完一块才搬下一块 → 串行（很慢）
    你叫了 10 个人一起搬砖，每人同时搬一块 → 并行（快 10 倍！）

  本节介绍三种加速方法：
    1. 多线程 —— 叫几个帮手一起干
    2. 异步   —— 一个人同时安排多个任务，谁好了就处理谁
    3. Scrapy —— 请一个专业的搬砖团队

  安装：
    pip install aiohttp
"""

import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
}

URLS = [f"https://books.toscrape.com/catalogue/page-{i}.html" for i in range(1, 11)]


def fetch_page(url):
    """
    爬取单个页面。

    要填什么：url (字符串) — 要爬的网址
    拿回什么：元组 (网址, 状态码, 页面大小)
    """
    resp = requests.get(url, headers=HEADERS, timeout=10)
    return url, resp.status_code, len(resp.text)


def example1_serial():
    """示例 1: 串行爬取（一个一个来）"""
    print("=" * 60)
    print("  示例 1: 串行爬取（一个人搬砖）")
    print("=" * 60)

    start = time.time()
    for url in URLS:
        _, status, length = fetch_page(url)
        print(f"  ✅ {url.split('/')[-1]} | {status} | {length} bytes")
    elapsed = time.time() - start
    print(f"  🕐 耗时: {elapsed:.2f} 秒\n")
    return elapsed


def example2_threading():
    """示例 2: 多线程爬取（叫帮手一起干）"""
    print("=" * 60)
    print("  示例 2: 多线程爬取（5 个人一起搬砖）")
    print("=" * 60)

    start = time.time()

    # ─────────────────────────────────────────────
    # ThreadPoolExecutor(max_workers=线程数)
    #
    # 做了什么：创建一个"工人团队"
    #          就像工地上同时雇了 N 个工人，可以同时干活
    #
    # 要填什么：
    #   max_workers = 同时最多几个工人在干活
    #     太多 → 网站受不了可能封你
    #     太少 → 速度提升不够
    #     建议: 5~20
    #
    # 必须用 with 语句，用完自动解散团队
    # ─────────────────────────────────────────────
    with ThreadPoolExecutor(max_workers=5) as executor:

        # ─────────────────────────────────────────────
        # executor.submit(要做的事, 参数)
        #
        # 做了什么：把一个任务交给工人去做
        #          不会等工人做完，立即返回一个"取货凭证"(Future)
        #
        # 要填什么：
        #   第 1 个参数: 要执行的函数（不要加括号！）
        #   后面的参数: 传给那个函数的参数
        #
        # 拿回什么：Future 对象（"取货凭证"）
        #          工人做完后，用 future.result() 取结果
        # ─────────────────────────────────────────────
        futures = {executor.submit(fetch_page, url): url for url in URLS}

        # ─────────────────────────────────────────────
        # as_completed(所有凭证)
        #
        # 做了什么：等工人干活，谁先干完就先处理谁的结果
        #          就像快递站：谁的包裹先到就先拿谁的
        #          （不是按你下单顺序，而是按到达顺序）
        #
        # 要填什么：一堆 Future 对象（取货凭证的集合）
        # 拿回什么：一个迭代器，按完成顺序逐个返回 Future
        #
        # future.result()
        #   做了什么：拿到这个任务的执行结果
        #   就是 fetch_page 函数的返回值
        #   ⚠️ 如果任务执行中出了错，这里会抛出同样的异常
        # ─────────────────────────────────────────────
        for future in as_completed(futures):
            url, status, length = future.result()
            print(f"  ✅ {url.split('/')[-1]} | {status} | {length} bytes")

    elapsed = time.time() - start
    print(f"  🕐 耗时: {elapsed:.2f} 秒\n")
    return elapsed


def example3_async():
    """示例 3: 异步爬取（一个人同时安排多件事）"""
    print("=" * 60)
    print("  示例 3: 异步爬取")
    print("=" * 60)

    try:
        import asyncio
        import aiohttp
    except ImportError:
        print("  ⚠️ 请先安装: pip install aiohttp")
        return 0

    # ─────────────────────────────────────────────
    # async def —— 定义一个"异步函数"
    #
    # 普通函数调用后会一直占着 CPU 直到做完。
    # 异步函数在"等待"的时候（如等网络回复）会自动让出 CPU，
    # 让其他异步函数先跑，等回复来了再继续。
    #
    # 类比：
    #   普通函数 = 你在食堂窗口排队，一直站着等到饭好
    #   异步函数 = 你用手机点单，等通知取餐，等的时候去做别的事
    #
    # await：
    #   放在异步操作前面，意思是"等这个操作完成"
    #   但等的时候 CPU 不是干等，而是去处理别的任务
    # ─────────────────────────────────────────────

    async def async_fetch(session, url, sem):
        # ─────────────────────────────────────────────
        # asyncio.Semaphore(数量)
        #
        # 做了什么：限制同时进行的任务数量
        #          就像餐厅只有 5 把椅子，坐满了就要等
        #
        # async with sem: → 占一把椅子，做完了自动让出来
        # ─────────────────────────────────────────────
        async with sem:
            # ─────────────────────────────────────────────
            # session.get(url) —— aiohttp 的异步版 requests.get
            #
            # 和 requests.get 的区别：
            #   requests.get → 同步：发请求 → 干等 → 拿到结果
            #   session.get  → 异步：发请求 → 去做别的 → 结果来了回来处理
            #
            # 必须用 async with 包裹（确保连接正确关闭）
            # ─────────────────────────────────────────────
            async with session.get(url) as resp:
                text = await resp.text()  # await = 等回复，但不干等
                return url, resp.status, len(text)

    async def main_async():
        sem = asyncio.Semaphore(5)  # 最多同时 5 个请求

        # ─────────────────────────────────────────────
        # aiohttp.ClientSession() —— 异步版的 requests.Session
        #
        # 做了什么：创建一个异步的 HTTP 会话
        # 必须用 async with 管理（自动关闭连接池）
        # ─────────────────────────────────────────────
        async with aiohttp.ClientSession(headers=HEADERS) as session:
            tasks = [async_fetch(session, url, sem) for url in URLS]

            # ─────────────────────────────────────────────
            # asyncio.gather(*任务列表)
            #
            # 做了什么：同时启动所有任务，等所有任务都完成
            #          就像同时下了 10 个外卖订单，等全部送到
            #
            # 要填什么：多个协程对象（用 * 解包列表）
            # 拿回什么：所有任务的返回值列表（按传入顺序）
            # ─────────────────────────────────────────────
            results = await asyncio.gather(*tasks)

        for url, status, length in results:
            print(f"  ✅ {url.split('/')[-1]} | {status} | {length} bytes")

    start = time.time()

    # ─────────────────────────────────────────────
    # asyncio.run(异步主函数())
    #
    # 做了什么：启动异步事件循环，运行你的异步程序
    #          就像按下"开始"按钮
    #          整个程序通常只调用一次
    # ─────────────────────────────────────────────
    asyncio.run(main_async())

    elapsed = time.time() - start
    print(f"  🕐 耗时: {elapsed:.2f} 秒\n")
    return elapsed


def example4_scrapy_intro():
    """示例 4: Scrapy 框架介绍"""
    print("=" * 60)
    print("  示例 4: Scrapy 框架（专业搬砖团队）")
    print("=" * 60)
    print("""
  Scrapy 是一个完整的爬虫框架，帮你处理好了一切：
    调度、去重、重试、数据保存、日志...
  你只需要写"爬什么"和"怎么提取"就行。

  安装和使用:
    pip install scrapy
    scrapy startproject myproject     # 创建项目
    scrapy genspider books books.toscrape.com  # 创建爬虫

  然后编辑 spiders/books.py:

    import scrapy

    class BooksSpider(scrapy.Spider):
        name = "books"
        start_urls = ["https://books.toscrape.com/"]

        def parse(self, response):
            for book in response.css("article.product_pod"):
                yield {
                    "title": book.css("h3 a::attr(title)").get(),
                    "price": book.css(".price_color::text").get(),
                }

            # 自动翻页
            next_page = response.css("li.next a::attr(href)").get()
            if next_page:
                yield response.follow(next_page, self.parse)

  运行: scrapy crawl books -o books.json
    """)


def main():
    t_serial = example1_serial()
    t_thread = example2_threading()
    t_async = example3_async()
    example4_scrapy_intro()

    print("=" * 60)
    print("  📊 性能对比（同样爬 10 个页面）")
    print("=" * 60)
    print(f"  🐌 串行:   {t_serial:.2f} 秒")
    print(f"  🚗 多线程: {t_thread:.2f} 秒 (快了 {t_serial / max(t_thread, 0.01):.1f} 倍)")
    if t_async:
        print(f"  🚀 异步:   {t_async:.2f} 秒 (快了 {t_serial / max(t_async, 0.01):.1f} 倍)")


if __name__ == "__main__":
    main()
