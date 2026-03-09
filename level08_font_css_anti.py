"""
==========================================================
  Level 8: 字体反爬 / CSS 反爬
==========================================================

  问题来了：
    你爬到的数据全是乱码！或者数字对不上！
    浏览器里看着完全正常，但源代码里的字符不是你看到的那个。

  类比——字体反爬：
    想象一本用密码本写的日记。日记里写着"苹果"，
    但用了特殊字体显示后变成了"香蕉"。
    你看到的是"香蕉"，但源码里写的是"苹果"。

  类比——CSS 反爬：
    电话号码 138-0012-3456 被打散了，像这样：
    [3] [1] [8] [0] [0] [1] [2] [3] [4] [5] [6]
    然后用 CSS 把它们重新排列成正确顺序显示。
    你爬到的是乱序，需要自己还原。

  安装：
    pip install fonttools beautifulsoup4 lxml
"""
from bs4 import BeautifulSoup


def example1_font_anti():
    """示例 1: 字体反爬"""
    print("=" * 60)
    print("  示例 1: 字体反爬")
    print("=" * 60)

    print("""
  原理：
    网站用自定义字体(.woff文件)，把字符的"样子"换了。
    比如源码里的字符编码是"A"，但字体让它显示成数字"5"。
    你抓到的源码是"A"，浏览器显示的却是"5"。
    """)

    try:
        # ─────────────────────────────────────────────
        # fontTools.ttLib.TTFont(字体文件路径)
        #
        # 做了什么：打开并解析一个字体文件
        #          就像用放大镜研究密码本的编码规则
        #
        # 安装：pip install fonttools
        #
        # 要填什么：字体文件路径，支持 .woff .woff2 .ttf .otf
        #
        # 拿回什么：一个字体对象
        #
        # font.getBestCmap()
        #   做了什么：拿到字体的"密码对照表"（字符映射表）
        #   拿回什么：一个字典 {字符编码: 字形名}
        #     比如 {48: 'glyph_5', 49: 'glyph_3', ...}
        #     意思是：编码 48（字符'0'）对应的图形其实是数字 5
        #   有了这个表，就能把爬到的乱码还原回真实数据
        # ─────────────────────────────────────────────
        from fontTools.ttLib import TTFont
        print("  ✅ fontTools 已安装\n")
    except ImportError:
        print("  ⚠️ 请先安装: pip install fonttools\n")

    print("  破解步骤:")
    print("    1. 在网页 CSS 中找到 @font-face { src: url('xxx.woff') }")
    print("    2. 下载这个字体文件")
    print("    3. 用 TTFont 打开字体，读取密码对照表")
    print("    4. 根据对照表把乱码翻译回真实数据")
    print()
    print("  代码:")
    print("    font = TTFont('custom_font.woff')")
    print("    cmap = font.getBestCmap()  # 拿到密码对照表")
    print("    for 编码, 字形名 in cmap.items():")
    print("        print(f'字符{chr(编码)} 实际显示为 {字形名}')")


def example2_css_position():
    """示例 2: CSS 打乱顺序"""
    print("\n" + "=" * 60)
    print("  示例 2: CSS 打乱显示顺序")
    print("=" * 60)

    # 场景模拟：真实价格是 ¥918
    # 但 HTML 里的字符顺序被 CSS 的 left 属性打乱了
    html = """
    <span class="price">
        <span style="position:absolute;left:20px">1</span>
        <span style="position:absolute;left:0px">9</span>
        <span style="position:absolute;left:40px">8</span>
    </span>
    """

    print("  HTML 源码里的顺序: 1, 9, 8")
    print("  但 CSS 控制了每个字的位置:")
    print("    '1' 在 left:20px 的位置")
    print("    '9' 在 left:0px 的位置（最左边）")
    print("    '8' 在 left:40px 的位置（最右边）")
    print("  → 浏览器显示: 9, 1, 8 → 价格其实是 ¥918")

    soup = BeautifulSoup(html, "lxml")
    spans = soup.select(".price span")

    chars = []
    for span in spans:
        style = span.get("style", "")
        # ─────────────────────────────────────────────
        # str.split(分隔符)
        #
        # 做了什么：用指定的分隔符把字符串切成几段
        #          就像用刀把一根香肠切成几截
        #
        # 例子：
        #   "left:20px".split("left:") → ['', '20px']
        #   "20px".split("px")        → ['20', '']
        #   "a-b-c".split("-")        → ['a', 'b', 'c']
        #
        # 拿回什么：一个列表，每个元素是切出来的一段
        # ─────────────────────────────────────────────
        left = int(style.split("left:")[1].split("px")[0])
        chars.append((left, span.text))

    # ─────────────────────────────────────────────
    # list.sort(key=排序依据)
    #
    # 做了什么：把列表里的元素排个序
    #
    # key 参数：告诉 Python 按什么来排序
    #   lambda x: x[0] 的意思是：
    #   "对于每个元素 x，按 x 的第 0 个值来排"
    #
    #   比如 chars = [(20,'1'), (0,'9'), (40,'8')]
    #   按 x[0]（即 20, 0, 40）排序后：
    #   → [(0,'9'), (20,'1'), (40,'8')]
    # ─────────────────────────────────────────────
    chars.sort(key=lambda x: x[0])

    # ─────────────────────────────────────────────
    # "".join(列表)
    #
    # 做了什么：把列表里的字符串拼接成一个大字符串
    #          引号里的是"胶水"——拼接时用什么连接
    #
    # 例子：
    #   "".join(["a","b","c"])    → "abc"（不用任何胶水，直接拼）
    #   "-".join(["2024","01"])   → "2024-01"（用"-"连接）
    #   " ".join(["hello","world"]) → "hello world"
    # ─────────────────────────────────────────────
    real_price = "".join([c[1] for c in chars])
    print(f"\n  排序后: {chars}")
    print(f"  ✅ 真实价格: ¥{real_price}")


def example3_hidden_elements():
    """示例 3: CSS 隐藏干扰字符"""
    print("\n" + "=" * 60)
    print("  示例 3: CSS 隐藏假字符干扰")
    print("=" * 60)

    # 场景：电话号码里掺入了 display:none 的假字符
    # 浏览器不显示它们，但爬虫会全部抓到
    html = """
    <span class="phone">
        <span>1</span><span>3</span>
        <span style="display:none">9</span>
        <span>8</span>
        <span style="display:none">5</span>
        <span>0</span><span>0</span><span>1</span>
        <span style="display:none">2</span>
        <span>2</span><span>3</span><span>4</span>
        <span style="display:none">7</span>
        <span>5</span>
    </span>
    """

    print("  原理: 在真实字符中混入 display:none 的假字符")
    print("  浏览器会自动隐藏它们，但你爬到的包含所有字符")
    print("  → 需要过滤掉 display:none 的元素\n")

    soup = BeautifulSoup(html, "lxml")
    spans = soup.select(".phone span")

    visible = []  # 真实字符
    hidden = []   # 假字符

    for span in spans:
        style = span.get("style", "")
        if "display:none" in style:
            hidden.append(span.text)   # 假的，丢掉
        else:
            visible.append(span.text)  # 真的，留下

    print(f"  全部字符: {''.join([s.text for s in spans])}")
    print(f"  假字符(display:none): {hidden}")
    print(f"  真字符: {visible}")
    print(f"  ✅ 真实号码: {''.join(visible)}")


def main():
    example1_font_anti()
    example2_css_position()
    example3_hidden_elements()


if __name__ == "__main__":
    main()
