"""
==========================================================
  Level 9: JS 混淆与加密参数
==========================================================

  问题来了：
    你找到了 API 接口，但请求时需要一个加密参数（如 sign=xxx）。
    不带这个参数，服务器直接拒绝你。

  类比：
    你去一家会员制餐厅吃饭，服务员说：
    "请出示你的会员暗号。"
    这个暗号是用特定算法算出来的，你得破解算法才能进去。

  破解流程：
    F12 抓包 → 找到加密参数 → Ctrl+Shift+F 搜索参数名
    → 找到生成它的 JS 代码 → 打断点调试 → 用 Python 复现

  本节介绍常见的加密算法和 Python 实现。
"""

import hashlib
import hmac
import base64
import time
import json
import subprocess


def example1_common_encryptions():
    """示例 1: 常见加密方式"""
    print("=" * 60)
    print("  示例 1: 常见加密方式")
    print("=" * 60)

    data = "Hello World"

    # ─────────────────────────────────────────────
    # hashlib.md5(数据.encode()).hexdigest()
    #
    # 做了什么：把任意数据变成一串固定长度的"指纹"（32个字符）
    #          就像人的指纹一样，不同数据产生不同指纹
    #          而且不可逆——你没法从指纹反推出原始数据
    #
    # 步骤拆解：
    #   data.encode()    → 先把文字转成二进制（bytes），这是必须的
    #   hashlib.md5(...) → 用 MD5 算法计算指纹
    #   .hexdigest()     → 把指纹转成 32 位十六进制字符串
    #
    # 特点：同样的输入永远产生同样的输出
    #       "Hello World" 的 MD5 永远是 b10a8db1...
    # ─────────────────────────────────────────────
    md5_hash = hashlib.md5(data.encode()).hexdigest()
    print(f"  原始数据: '{data}'")
    print(f"  MD5 指纹:    {md5_hash}")

    # ─────────────────────────────────────────────
    # hashlib.sha256(数据.encode()).hexdigest()
    #
    # 做了什么：和 MD5 一样是"指纹算法"，但更安全、更长（64个字符）
    # 用法完全一样，只是换了个更强的算法
    # ─────────────────────────────────────────────
    sha256_hash = hashlib.sha256(data.encode()).hexdigest()
    print(f"  SHA256 指纹: {sha256_hash}")

    # ─────────────────────────────────────────────
    # hmac.new(密钥, 数据, 算法).hexdigest()
    #
    # 做了什么：带密钥的指纹算法
    #
    # 和普通 MD5/SHA256 的区别：
    #   普通    → 任何人都能算出 "Hello" 的指纹
    #   HMAC   → 只有知道密钥的人才能算出正确的指纹
    #            就像"暗号" = 数据 + 密钥 合在一起算出来的
    #
    # 要填什么：
    #   第 1 个参数: 密钥 (bytes 类型，要加 b 前缀)
    #   第 2 个参数: 要签名的数据 (bytes)
    #   第 3 个参数: 用什么算法（hashlib.sha256 等）
    # ─────────────────────────────────────────────
    key = b"secret_key"
    hmac_hash = hmac.new(key, data.encode(), hashlib.sha256).hexdigest()
    print(f"  HMAC 签名:   {hmac_hash}")

    # ─────────────────────────────────────────────
    # base64.b64encode(数据) / base64.b64decode(数据)
    #
    # 做了什么：一种"编码"方式（⚠️ 不是加密！可以反向还原！）
    #
    # 类比：
    #   加密 = 把信装进保险箱（没有钥匙打不开）
    #   Base64 = 把中文翻译成拼音（谁都能翻译回来）
    #
    #   encode → 编码（"你好" → "5L2g5aW9"）
    #   decode → 解码（"5L2g5aW9" → "你好"）
    #
    # 用途：在只允许传文字的地方传输二进制数据（如图片、文件）
    # ─────────────────────────────────────────────
    encoded = base64.b64encode(data.encode()).decode()
    decoded = base64.b64decode(encoded).decode()
    print(f"  Base64 编码: {encoded}")
    print(f"  Base64 解码: {decoded}")


def example2_sign_generation():
    """示例 2: 签名算法（API 最常用的鉴权方式）"""
    print("\n" + "=" * 60)
    print("  示例 2: 签名算法")
    print("=" * 60)

    print("  很多 API 的鉴权套路是这样的:")
    print("  ① 把所有参数按字母排序")
    print("  ② 拼成 key1=val1&key2=val2 格式")
    print("  ③ 末尾加上密钥")
    print("  ④ 对整个字符串做 MD5 → 得到签名\n")

    def generate_sign(params: dict, secret: str) -> str:
        """
        模拟常见的签名算法。

        要填什么：
          params: API 参数字典，如 {"page": 1, "size": 20}
          secret: 签名密钥（从 JS 逆向中找到的）

        拿回什么：32 位 MD5 签名字符串
        """
        # sorted(dict.items()) → 把字典的键值对按键名字母排序
        sorted_params = sorted(params.items())
        param_str = "&".join([f"{k}={v}" for k, v in sorted_params])
        sign_str = param_str + secret
        return hashlib.md5(sign_str.encode()).hexdigest()

    # ─────────────────────────────────────────────
    # time.time()
    #
    # 做了什么：获取当前时间的"时间戳"
    #          时间戳就是从 1970 年 1 月 1 日到现在过了多少秒
    #          比如 1709923456.789
    #
    # 拿回什么：一个小数（float）
    #
    # 为什么 API 需要时间戳？
    #   防止别人把旧的请求录下来重复使用（重放攻击）
    #   服务器会检查：这个时间戳是不是最近几分钟内的？
    # ─────────────────────────────────────────────
    params = {
        "page": 1,
        "size": 20,
        "timestamp": int(time.time()),
    }

    print(f"  原始参数: {params}")
    sign = generate_sign(params, secret="my_secret_key")
    params["sign"] = sign
    print(f"  签名: {sign}")
    print(f"  完整参数: {params}")


def example3_nodejs():
    """示例 3: 用 Node.js 直接执行 JS 加密代码"""
    print("\n" + "=" * 60)
    print("  示例 3: 用 Node.js 执行原始 JS 代码")
    print("=" * 60)

    print("  当 JS 加密逻辑太复杂，用 Python 很难复现时，")
    print("  可以直接把 JS 代码提取出来，用 Node.js 运行\n")

    js_code = """
    const crypto = require('crypto');
    const data = 'test_data_' + Date.now();
    const sign = crypto.createHash('md5').update(data).digest('hex');
    console.log(JSON.stringify({data: data, sign: sign}));
    """

    # ─────────────────────────────────────────────
    # subprocess.run(命令列表, capture_output, text, timeout)
    #
    # 做了什么：让 Python 去执行一个外部程序
    #          就像你在命令行里输入命令一样
    #
    # 要填什么：
    #   第 1 个参数 (列表): 命令和参数，拆成列表
    #     ["node", "-e", "js代码"]
    #     等于在命令行输入: node -e "js代码"
    #
    #   capture_output=True → 把程序的输出捕获回来（不然你看不到）
    #   text=True           → 把输出当文字处理（不然是二进制）
    #   timeout=10          → 最多等 10 秒，超时就kill掉
    #
    # 拿回什么：一个结果对象
    #   .returncode → 0 表示成功，非 0 表示出错
    #   .stdout     → 程序打印的内容
    #   .stderr     → 程序的错误信息
    # ─────────────────────────────────────────────
    try:
        result = subprocess.run(
            ["node", "-e", js_code],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            output = json.loads(result.stdout.strip())
            print(f"  Node.js 计算结果:")
            print(f"    数据: {output['data']}")
            print(f"    签名: {output['sign']}")
        else:
            print(f"  ❌ 出错: {result.stderr}")
    except FileNotFoundError:
        print("  ⚠️ 没装 Node.js，下载: https://nodejs.org/")
    except Exception as e:
        print(f"  ❌ 执行失败: {e}")


def main():
    example1_common_encryptions()
    example2_sign_generation()
    example3_nodejs()


if __name__ == "__main__":
    main()
