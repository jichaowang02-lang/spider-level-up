"""
==========================================================
  Level 2: 反爬初遇 —— 请求头伪装
==========================================================

  问题来了：
    你用 requests 去访问某些网站，结果被拒绝了（返回 403）。

  为什么？
    你每次用 requests 发请求，就像你不化妆不换衣服去参加化装舞会。
    服务器一看你的 User-Agent 写着 "python-requests/2.28.0"，
    立马知道你不是真人用浏览器，而是爬虫程序 → 直接把你赶出去。

  怎么办？
    化个妆！在请求里加上 Headers（请求头），装成 Chrome 浏览器。

  准备工作：
    pip install requests fake-useragent
"""

import requests


def example1_no_headers():
    """示例 1: 不伪装，暴露爬虫身份"""
    print("=" * 60)
    print("  示例 1: 不伪装 → 暴露身份")
    print("=" * 60)

    # httpbin.org/headers 是个回声网站：
    # 你发什么请求头过去，它就原样告诉你
    response = requests.get("https://httpbin.org/headers")
    data = response.json()

    print("服务器看到你是这样的：")
    for key, value in data["headers"].items():
        print(f"  {key}: {value}")

    print("\n  ⚠️ 注意 User-Agent 那一行！")
    print("  写着 python-requests —— 网站一看就知道你是爬虫")


def example2_with_headers():
    """示例 2: 化妆伪装成浏览器"""
    print("\n" + "=" * 60)
    print("  示例 2: 加上 Headers 伪装成浏览器")
    print("=" * 60)

    # ─────────────────────────────────────────────
    # Headers（请求头）是什么？
    #
    # 就是你发请求时附带的一张"名片"，告诉服务器你是谁。
    # 浏览器每次访问网站都会自动带上一堆 Headers，
    # 我们只需要把自己的 Headers 模仿成浏览器的就行。
    #
    # 用一个字典来表示，每个键值对就是名片上的一条信息：
    # ─────────────────────────────────────────────
    headers = {
        # ─── User-Agent（最重要！必须加！）───
        # 告诉服务器"我用的是什么浏览器"
        # 不加 → 默认显示 python-requests → 被识别为爬虫
        # 加了 → 假装自己是 Chrome 浏览器
        #
        # 怎么获取一个真实的 UA？
        #   在浏览器按 F12 → 控制台 → 输入 navigator.userAgent → 回车
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),

        # ─── Accept ───
        # 告诉服务器"我能接受什么格式的内容"
        # text/html = 网页，application/json = JSON 数据
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",

        # ─── Accept-Language ───
        # 告诉服务器"我偏好什么语言"
        # zh-CN = 中文优先
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",

        # ─── Referer（注意拼写，不是 Referrer）───
        # 告诉服务器"我从哪个页面跳转过来的"
        # 有些网站会检查这个，不对就拒绝你
        # "Referer": "https://www.google.com/",

        # ─── Connection ───
        # keep-alive = 保持连接不断开，下次请求更快
        "Connection": "keep-alive",
    }

    # ─────────────────────────────────────────────
    # requests.get(网址, headers=请求头字典)
    #
    # 加了 headers 参数后，服务器看到的就是你伪装的身份了
    # ─────────────────────────────────────────────
    response = requests.get("https://httpbin.org/headers", headers=headers)
    data = response.json()

    print("现在服务器看到你是这样的：")
    for key, value in data["headers"].items():
        print(f"  {key}: {value}")

    print("\n  ✅ User-Agent 变成 Chrome 浏览器了！伪装成功")


def example3_random_ua():
    """示例 3: 每次用不同的伪装"""
    print("\n" + "=" * 60)
    print("  示例 3: 随机 User-Agent（每次换一个马甲）")
    print("=" * 60)

    try:
        # ─────────────────────────────────────────────
        # fake_useragent.UserAgent()
        #
        # 做了什么：创建一个"马甲生成器"
        # 安装：pip install fake-useragent
        #
        # ua.random → 每次调用都会随机生成一个不同的 User-Agent
        #            就像每次出门换一套不同的衣服，不容易被认出来
        #
        # 也可以指定浏览器类型：
        #   ua.chrome  → 随机一个 Chrome 的 UA
        #   ua.firefox → 随机一个 Firefox 的 UA
        # ─────────────────────────────────────────────
        from fake_useragent import UserAgent
        ua = UserAgent()

        for i in range(5):
            random_ua = ua.random  # 每次都是不同的
            headers = {"User-Agent": random_ua}
            response = requests.get("https://httpbin.org/user-agent", headers=headers)
            print(f"  第 {i + 1} 次: {response.json()['user-agent'][:70]}...")

    except ImportError:
        print("  ⚠️ 请先安装: pip install fake-useragent")


def main():
    example1_no_headers()
    example2_with_headers()
    example3_random_ua()


if __name__ == "__main__":
    main()
