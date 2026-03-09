"""
==========================================================
  Level 6: IP 封禁与代理池
==========================================================

  问题来了：
    你爬得太快太多，网站把你的 IP 地址拉黑了！
    所有请求都返回 403 或者跳转到验证码页面。

  类比：
    你天天去同一家店白嫖试吃，店员认出你脸了，不让你进了。

  怎么办？
    1. 换张脸（代理 IP）：每次请求用不同的 IP 地址
    2. 别太贪心（控制频率）：慢一点，每次之间停一停
"""

import requests
import random
import time


def example1_proxy():
    """示例 1: 什么是代理，怎么用"""
    print("=" * 60)
    print("  示例 1: 代理 IP（换张脸）")
    print("=" * 60)

    # 先看看你现在的真实 IP
    print("\n  不用代理时:")
    try:
        response = requests.get("https://httpbin.org/ip", timeout=5)
        print(f"    你的真实 IP: {response.json()['origin']}")
    except Exception as e:
        print(f"    请求失败: {e}")

    # ─────────────────────────────────────────────
    # proxies 参数 —— 告诉 requests"走这条暗道出去"
    #
    # 代理就像一个中间人：
    #   你 → 告诉中间人"帮我去这个网站拿数据" → 中间人去拿 → 把数据给你
    #   网站看到的是中间人的 IP，不是你的 IP
    #
    # 怎么用：传一个字典给 proxies 参数
    #   {
    #     "http":  "http://代理IP:端口号",   ← 访问 http 网站时走这个代理
    #     "https": "http://代理IP:端口号",   ← 访问 https 网站时走这个代理
    #   }
    #
    # 如果代理需要用户名密码：
    #   "http://用户名:密码@代理IP:端口号"
    # ─────────────────────────────────────────────
    print("\n  代理的用法（把下面的 IP 换成真实可用的代理）:")
    print('    proxies = {"http": "http://代理IP:端口", "https": "http://代理IP:端口"}')
    print('    response = requests.get(url, proxies=proxies)')


def example2_proxy_pool():
    """示例 2: 代理池（准备多张脸轮换）"""
    print("\n" + "=" * 60)
    print("  示例 2: 代理池轮换")
    print("=" * 60)

    proxy_list = [
        "http://proxy1:8080",
        "http://proxy2:8080",
        "http://proxy3:8080",
    ]

    # ─────────────────────────────────────────────
    # random.choice(列表)
    #
    # 做了什么：从列表里随机挑一个元素出来
    #          就像抽签一样，每次可能抽到不同的
    #
    # 要填什么：一个非空的列表（或元组）
    # 拿回什么：列表中的随机一个元素
    # ─────────────────────────────────────────────
    def get_random_proxy():
        proxy = random.choice(proxy_list)
        return {"http": proxy, "https": proxy}

    print("  模拟轮换（每次请求换一个代理）:")
    for i in range(5):
        proxy = get_random_proxy()
        print(f"    请求 {i + 1}: 使用 {proxy['http']}")


def example3_rate_limiting():
    """示例 3: 控制速度 + 失败重试"""
    print("\n" + "=" * 60)
    print("  示例 3: 控制速度 + 失败重试")
    print("=" * 60)

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    }

    urls = [f"https://books.toscrape.com/catalogue/page-{i}.html" for i in range(1, 4)]
    max_retries = 3  # 最多重试 3 次

    for url in urls:
        success = False

        for attempt in range(1, max_retries + 1):
            try:
                # ─────────────────────────────────────────────
                # timeout 参数（数字，单位是秒）
                #
                # 做了什么：设置一个"耐心上限"
                #   如果超过这个时间服务器还没回应，就放弃，抛出超时异常
                #
                # ⚠️ 不设 timeout 的风险：
                #   如果服务器不响应，你的程序会永远卡住！
                #
                # 还可以写成元组 (连接超时, 读取超时)：
                #   timeout=(3, 10) → 3 秒内必须连上，10 秒内必须读完
                # ─────────────────────────────────────────────
                response = requests.get(url, headers=headers, timeout=10)

                if response.status_code == 200:
                    print(f"  ✅ {url.split('/')[-1]} | 成功")
                    success = True
                    break
                elif response.status_code == 403:
                    print(f"  🚫 被拒绝，第 {attempt} 次重试...")

            # ─────────────────────────────────────────────
            # 异常处理 (try...except)
            #
            # requests 可能抛出的异常：
            #   Timeout         → 等太久了，服务器没回应
            #   ConnectionError → 网都连不上（断网了？）
            #   RequestException → 以上所有异常的"老大"
            # ─────────────────────────────────────────────
            except requests.exceptions.Timeout:
                print(f"  ⏰ 超时了，第 {attempt} 次重试...")
            except requests.exceptions.RequestException as e:
                print(f"  ❌ 出错了: {e}")
                break

            # ─────────────────────────────────────────────
            # time.sleep(秒数)
            #
            # 做了什么：让程序暂停一会儿
            #   就像你在路上走累了坐下来歇一歇
            #
            # 要填什么：暂停多少秒（支持小数，如 0.5 = 半秒）
            #
            # 为什么要暂停？
            #   1. 不暂停 → 请求太快 → 被网站封 IP
            #   2. 失败后暂停更久 → 给服务器喘气的时间
            # ─────────────────────────────────────────────
            time.sleep(attempt * 2)  # 第1次等2秒，第2次等4秒，第3次等6秒

        if not success:
            print(f"  💀 {url.split('/')[-1]} | 重试 {max_retries} 次都失败了")

        # ─────────────────────────────────────────────
        # random.uniform(最小值, 最大值)
        #
        # 做了什么：生成一个指定范围内的随机小数
        #   比如 random.uniform(1, 3) 可能返回 1.735482...
        #   每次请求之间等待随机时间，模拟真人操作的不规律性
        #
        # 类似的函数：
        #   random.randint(1, 10) → 随机整数（1到10之间）
        #   random.random()       → 随机小数（0到1之间）
        # ─────────────────────────────────────────────
        delay = random.uniform(1, 3)
        print(f"     ⏳ 等待 {delay:.1f} 秒...")
        time.sleep(delay)


def main():
    example1_proxy()
    example2_proxy_pool()
    example3_rate_limiting()


if __name__ == "__main__":
    main()
