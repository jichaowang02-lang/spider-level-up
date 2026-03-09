"""
==========================================================
  Level 3: 登录与 Cookie / Session
==========================================================

  问题来了：
    有些网站的内容只有登录后才能看到。

  什么是 Cookie？
    你去游乐园，买了门票后手上会被盖个章。
    之后你每次进出，只要给工作人员看一下手上的章就行了。
    Cookie 就是服务器给你盖的"章" —— 证明你已经登录过了。

  什么是 Session？
    requests.Session() 就像一个"智能助手"：
    - 它自动记住服务器给你盖的"章"（Cookie）
    - 后续每次请求都自动出示这个"章"
    - 你不需要手动管理任何东西

  准备工作：
    pip install requests beautifulsoup4 lxml
"""

import requests
from bs4 import BeautifulSoup


def example1_cookie_basics():
    """示例 1: 理解 Cookie 的工作原理"""
    print("=" * 60)
    print("  示例 1: Cookie 基础")
    print("=" * 60)

    # ─────────────────────────────────────────────
    # requests.Session()
    #
    # 做了什么：创建一个"智能助手"
    #
    # 有什么用：
    #   - 服务器给你设了 Cookie → 它自动记住
    #   - 下次请求 → 它自动把 Cookie 带上
    #   - 还会复用网络连接，速度更快
    #
    # 对比普通的 requests.get()：
    #   requests.get()  → 每次都是陌生人，不记任何东西
    #   session.get()   → 同一个人，记住你所有的登录状态
    #
    # 拿回什么：一个 Session 对象
    #          用法和 requests 几乎一样（session.get、session.post）
    # ─────────────────────────────────────────────
    session = requests.Session()

    # ─────────────────────────────────────────────
    # session.headers.update(字典)
    #
    # 做了什么：给这个"智能助手"设置一张默认名片
    #          之后它发的每个请求都会自动带上这张名片
    #          不用每次都手动写 headers=xxx
    # ─────────────────────────────────────────────
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
    })

    # httpbin 帮我们模拟"盖章"的过程
    session.get("https://httpbin.org/cookies/set/my_cookie/hello_world")

    # 看看现在手上有什么"章"
    response = session.get("https://httpbin.org/cookies")
    print(f"  服务器看到的 Cookie: {response.json()}")

    # ─────────────────────────────────────────────
    # session.cookies —— 查看助手记住了哪些"章"
    #
    # 可以遍历，每个 Cookie 有这些信息：
    #   .name   → 章的名字（比如 "session_id"）
    #   .value  → 章的内容（比如 "abc123"）
    #   .domain → 这个章是哪个网站盖的
    # ─────────────────────────────────────────────
    print(f"\n  助手记住的 Cookie:")
    for cookie in session.cookies:
        print(f"    名字={cookie.name}, 值={cookie.value}")


def example2_login():
    """示例 2: 模拟登录"""
    print("\n" + "=" * 60)
    print("  示例 2: 模拟登录")
    print("=" * 60)

    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
    })

    #
    # === 步骤 1: 打开登录页面，拿到一个"入场券" ===
    #
    # 很多网站的登录表单里藏了一个隐藏字段叫 csrf_token
    # 它就像一个"入场券"：你必须先拿到它，提交登录时一并交上去
    # 不带这个入场券，服务器会拒绝你的登录请求
    #
    login_page_url = "https://quotes.toscrape.com/login"
    response = session.get(login_page_url)
    soup = BeautifulSoup(response.text, "lxml")

    # 在 HTML 里找到那个隐藏的 csrf_token 字段
    # HTML 长这样: <input type="hidden" name="csrf_token" value="一串随机字符">
    csrf_input = soup.select_one('input[name="csrf_token"]')
    csrf_value = csrf_input["value"] if csrf_input else ""
    print(f"  拿到入场券(CSRF Token): {csrf_value[:30]}...")

    #
    # === 步骤 2: 提交登录表单 ===
    #
    login_data = {
        "csrf_token": csrf_value,      # 入场券
        "username": "test_user",       # 用户名（该网站随便填都能登录）
        "password": "test_password",   # 密码
    }

    # ─────────────────────────────────────────────
    # session.post(网址, data=表单数据)
    #
    # 做了什么：向服务器提交数据（就像你在网页上填完表单点"提交"）
    #
    # 要填什么：
    #   第 1 个参数 (字符串): 提交到哪个网址
    #   data (字典): 表单里的数据，格式：{"字段名": "值"}
    #     → 会编码成 username=test_user&password=test_password
    #     → 就像你在网页上填了用户名和密码，然后点了登录按钮
    #
    #   还有一个类似的参数 json (字典):
    #     → 用于提交 JSON 格式的数据（API 接口常用）
    #     → data 和 json 二选一，不要同时用
    #
    # 拿回什么：Response 对象（和 get 返回的一样）
    # ─────────────────────────────────────────────
    response = session.post(login_page_url, data=login_data)
    print(f"  登录后状态码: {response.status_code}")

    #
    # === 步骤 3: 验证登录是否成功 ===
    #
    soup = BeautifulSoup(response.text, "lxml")
    # 如果登录成功，页面上会出现"Logout"链接
    logout_link = soup.select_one('a[href="/logout"]')

    if logout_link:
        print("  ✅ 登录成功！页面中找到了 Logout 链接")
    else:
        print("  ❌ 登录可能失败")

    #
    # === 步骤 4: 登录后访问其他页面 ===
    #
    # Session 的好处在这里体现了：
    # 它已经自动记住了登录后的 Cookie，不需要你手动传递
    # 直接访问就行，服务器会认出你
    #
    response = session.get("https://quotes.toscrape.com/")
    soup = BeautifulSoup(response.text, "lxml")

    quotes = soup.select(".quote")[:3]
    print(f"\n  登录后爬取到的名言:")
    for q in quotes:
        text = q.select_one(".text").text
        author = q.select_one(".author").text
        print(f"    💬 {text[:50]}...")
        print(f"       —— {author}")


def main():
    example1_cookie_basics()
    example2_login()


if __name__ == "__main__":
    main()
