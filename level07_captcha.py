"""
==========================================================
  Level 7: 验证码识别
==========================================================

  问题来了：
    网站弹出了验证码！图片里的歪歪扭扭的字、拼图滑块、选消防栓...

  类比：
    网站在门口放了个保安，问你"你是人还是机器？"
    你得证明自己是人（或者...让程序冒充人类过关）

  安装：
    pip install ddddocr opencv-python
"""
import random


def example1_image_captcha():
    """示例 1: 识别图片验证码"""
    print("=" * 60)
    print("  示例 1: 图片验证码识别")
    print("=" * 60)

    try:
        # ─────────────────────────────────────────────
        # ddddocr.DdddOcr(show_ad=False)
        #
        # 做了什么：创建一个"验证码识别专家"
        #          它内置了 AI 模型，能认出图片里的文字和数字
        #
        # 安装：pip install ddddocr
        #
        # 要填什么：
        #   show_ad=False → 不显示广告（它默认会打印一条广告）
        #
        # 拿回什么：一个识别器对象，后面用它来识别验证码
        # ─────────────────────────────────────────────
        import ddddocr
        ocr = ddddocr.DdddOcr(show_ad=False)
        print("  ✅ 识别器已就绪\n")

        # ─────────────────────────────────────────────
        # ocr.classification(图片二进制数据)
        #
        # 做了什么：看图认字！把验证码图片里的文字识别出来
        #
        # 要填什么：
        #   图片的二进制数据 (bytes)，获取方式：
        #     从网上下载：requests.get("验证码URL").content
        #     从本地文件：open("captcha.png", "rb").read()
        #
        # 拿回什么：识别出的文字（字符串），比如 "a3Kd" 或 "8462"
        #
        # ⚠️ 不是 100% 准确，复杂验证码可能认错
        # ─────────────────────────────────────────────
        print("  使用方法:")
        print("    # 方法 1: 识别网上的验证码")
        print('    img = requests.get("https://xxx.com/captcha.png").content')
        print('    result = ocr.classification(img)  # 返回 "a3Kd" 之类的')
        print()
        print("    # 方法 2: 识别本地图片")
        print('    with open("captcha.png", "rb") as f:')
        print("        result = ocr.classification(f.read())")

    except ImportError:
        print("  ⚠️ 请先安装: pip install ddddocr")


def example2_slider_track():
    """示例 2: 滑块验证码——模拟人类拖动"""
    print("\n" + "=" * 60)
    print("  示例 2: 滑块验证码")
    print("=" * 60)

    print("""
  滑块验证码就是让你拖动一个拼图块，拼到缺口位置。

  破解思路（4 步）：
    1. 拿到背景图和滑块图
    2. 用 OpenCV 找到缺口在哪里（距离多少像素）
    3. 生成一条"像人类一样"的拖动轨迹（先快后慢）
    4. 用 Playwright/Selenium 模拟鼠标拖动

  为什么要模拟人类轨迹？
    如果匀速拖过去，网站一看就知道是机器，
    人类拖动的特点是：开始快 → 接近目标时慢下来
    """)

    def generate_track(distance):
        """
        生成一条模拟人类拖动的轨迹。

        要填什么：
          distance (整数): 需要拖动多少像素

        拿回什么：
          列表，每个数字是一步移动了几个像素
          比如 [2, 4, 6, 8, 7, 5, 3, 1]
               ↑ 开始：慢慢加速    ↑ 快到了：慢慢减速

        原理：模拟物理中的"先加速后减速"运动
        """
        track, current, v = [], 0, 0
        mid = distance * 3 / 4  # 前 3/4 路程加速，后 1/4 减速

        while current < distance:
            if current < mid:
                a = random.uniform(2, 4)   # 前段：踩油门（加速）
            else:
                a = -random.uniform(1, 3)  # 后段：踩刹车（减速）

            v = max(v + a * 0.2, 1)  # 速度不能低于 1
            move = max(v * 0.2 + 0.5 * a * 0.04, 1)
            current += move
            track.append(round(move))

        return track

    track = generate_track(200)
    print(f"  假设缺口距离: 200 像素")
    print(f"  生成的轨迹: {track}")
    print(f"  共 {len(track)} 步，总距离 {sum(track)} 像素")

    # ─────────────────────────────────────────────
    # OpenCV 的 cv2.matchTemplate(大图, 小图, 算法)
    #
    # 做了什么：在大图里找小图的位置
    #          就像在一幅拼图里找到缺失的那一块在哪
    #
    # 安装：pip install opencv-python
    #
    # 要填什么：
    #   大图 (numpy数组): 背景图，灰度读取 → cv2.imread("bg.png", 0)
    #   小图 (numpy数组): 滑块图，灰度读取
    #   算法: cv2.TM_CCOEFF_NORMED（推荐，越接近 1 越匹配）
    #
    # 拿回什么：一个匹配结果矩阵
    #   再用 cv2.minMaxLoc(结果) 找到最匹配的位置
    #   返回 (最小值, 最大值, 最小值位置, 最大值位置)
    #   最大值位置的 x 坐标就是缺口的横向位置
    # ─────────────────────────────────────────────
    print("\n  用 OpenCV 找缺口的代码:")
    print("    bg = cv2.imread('background.png', 0)")
    print("    slide = cv2.imread('slider.png', 0)")
    print("    result = cv2.matchTemplate(bg, slide, cv2.TM_CCOEFF_NORMED)")
    print("    _, _, _, max_loc = cv2.minMaxLoc(result)")
    print("    缺口x坐标 = max_loc[0]")


def main():
    example1_image_captcha()
    example2_slider_track()


if __name__ == "__main__":
    main()
