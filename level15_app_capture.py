"""
==========================================================
  Level 15: 手机 APP 抓包 —— 爬 APP 的数据
==========================================================

  不只是网站可以爬！很多数据在手机 APP 里。
  APP 和服务器之间也是用 HTTP 请求通信的，
  我们可以"截获"这些请求，拿到 API 接口和数据。

  类比：
    APP 和服务器在打电话说悄悄话，
    我们在旁边偷偷接了个分机听。

  工具介绍：
    mitmproxy — 一个中间人代理工具，能拦截手机的所有网络请求
    Charles   — 图形界面的抓包工具（收费，但有试用）
    Fiddler   — Windows 上常用的抓包工具

  本节以 mitmproxy 为例（免费、强大、可编程）

  安装：
    pip install mitmproxy
"""


def example1_setup():
    """示例 1: mitmproxy 基本使用步骤"""
    print("=" * 60)
    print("  示例 1: mitmproxy 使用步骤")
    print("=" * 60)

    print("""
  ╔═══════════════════════════════════════════════════════╗
  ║  手机 APP 抓包步骤                                     ║
  ╠═══════════════════════════════════════════════════════╣
  ║                                                       ║
  ║  1. 电脑安装 mitmproxy                                 ║
  ║     pip install mitmproxy                             ║
  ║                                                       ║
  ║  2. 电脑启动代理                                       ║
  ║     在终端运行: mitmweb                                ║
  ║     （会在 8080 端口启动代理，8081 端口打开网页面板）     ║
  ║                                                       ║
  ║  3. 手机连接同一个 WiFi                                ║
  ║     手机设置 WiFi 代理:                                ║
  ║       代理地址: 你电脑的 IP 地址                        ║
  ║       端口: 8080                                      ║
  ║                                                       ║
  ║  4. 手机浏览器访问 mitm.it                             ║
  ║     下载并安装 CA 证书（用于 HTTPS 抓包）               ║
  ║                                                       ║
  ║  5. 在手机上打开 APP，操作你想抓包的页面                 ║
  ║     电脑上的 mitmweb 面板会实时显示所有请求              ║
  ║                                                       ║
  ║  6. 从抓到的请求中找到数据 API                          ║
  ║     复制 URL、Headers、参数 → 用 requests 重放          ║
  ╚═══════════════════════════════════════════════════════╝
    """)

    print("  💡 小贴士:")
    print("    - 查看电脑 IP: Windows 用 ipconfig，Mac/Linux 用 ifconfig")
    print("    - 有些 APP 会做证书绑定(SSL Pinning)，抓不到包")
    print("    - 安卓 7+ 需要 root 或用特殊方法安装系统证书")


def example2_mitm_script():
    """示例 2: 用 mitmproxy 脚本自动处理请求"""
    print("\n" + "=" * 60)
    print("  示例 2: mitmproxy 自动化脚本")
    print("=" * 60)

    # ─────────────────────────────────────────────
    # mitmproxy 脚本是一个 Python 文件
    # 它可以拦截、修改、记录经过代理的每一个请求
    #
    # 运行方式:
    #   mitmdump -s your_script.py
    #
    # 下面是脚本内容（保存为单独的 .py 文件）
    # ─────────────────────────────────────────────

    script_code = '''
# ===== 保存为 mitm_capture.py，用 mitmdump -s mitm_capture.py 运行 =====

import json
from mitmproxy import http

class CaptureAPI:
    """自动捕获并保存 API 请求"""

    def __init__(self):
        self.captured = []

    def response(self, flow: http.HTTPFlow):
        """
        每当一个请求完成（拿到回复），这个函数会被自动调用。

        flow 对象包含:
          flow.request.url         → 请求的 URL
          flow.request.method      → 请求方法（GET/POST）
          flow.request.headers     → 请求头
          flow.request.text        → 请求体（POST 数据）
          flow.response.status_code → 响应状态码
          flow.response.text       → 响应内容
        """
        # 只关心包含 "api" 的 URL
        if "api" in flow.request.url:
            data = {
                "url": flow.request.url,
                "method": flow.request.method,
                "status": flow.response.status_code,
                "response_preview": flow.response.text[:200],
            }
            self.captured.append(data)

            # 打印到终端
            print(f"[API] {flow.request.method} {flow.request.url}")
            print(f"      Status: {flow.response.status_code}")
            print(f"      Preview: {flow.response.text[:100]}...")
            print()

            # 保存到文件
            with open("captured_apis.json", "w", encoding="utf-8") as f:
                json.dump(self.captured, f, ensure_ascii=False, indent=2)

addons = [CaptureAPI()]
'''

    print("  mitmproxy 脚本示例:\n")
    for line in script_code.strip().split("\n"):
        print(f"    {line}")

    print("\n  使用方法:")
    print("    1. 把上面的代码保存为 mitm_capture.py")
    print("    2. 运行: mitmdump -s mitm_capture.py")
    print("    3. 手机配好代理后操作 APP")
    print("    4. 脚本会自动把 API 请求保存到 captured_apis.json")


def example3_replay():
    """示例 3: 把抓到的 API 用 requests 重放"""
    print("\n" + "=" * 60)
    print("  示例 3: 重放抓到的 API")
    print("=" * 60)

    print("""
  从 mitmproxy 抓到 API 后，用 requests 重放的模板:

  ┌──────────────────────────────────────────────────┐
  │ import requests                                  │
  │                                                  │
  │ # 从 mitmproxy 复制过来的信息                      │
  │ url = "https://app.example.com/api/v1/feed"      │
  │                                                  │
  │ headers = {                                      │
  │     "User-Agent": "AppName/2.1.0 (iPhone 15)",   │
  │     "Authorization": "Bearer xxxx...",           │
  │     "X-App-Version": "2.1.0",                   │
  │ }                                                │
  │                                                  │
  │ params = {                                       │
  │     "page": 1,                                   │
  │     "limit": 20,                                 │
  │ }                                                │
  │                                                  │
  │ response = requests.get(                         │
  │     url, headers=headers, params=params          │
  │ )                                                │
  │ data = response.json()                           │
  │ print(data)                                      │
  └──────────────────────────────────────────────────┘

  💡 关键点:
    - Headers 要复制完整，APP 的请求头和浏览器很不同
    - 注意 Authorization 字段，通常是登录后的 Token
    - Token 可能会过期，需要了解刷新机制
    - 有些 APP 会对参数签名，需要逆向签名算法（参考 Level 9）
    """)


def main():
    example1_setup()
    example2_mitm_script()
    example3_replay()


if __name__ == "__main__":
    main()
