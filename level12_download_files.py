"""
==========================================================
  Level 12: 下载文件 —— 图片、视频、PDF
==========================================================

  之前我们一直在爬"文字"，但很多时候你需要下载文件：
    - 批量下载商品图片
    - 收集网站上的 PDF 文档
    - 保存视频缩略图

  核心知识：
    文字 → 用 response.text
    文件 → 用 response.content（原始二进制数据）

  准备工作：
    pip install requests beautifulsoup4 lxml
"""

import requests
from bs4 import BeautifulSoup
import os
import time


def example1_download_image():
    """示例 1: 下载单张图片"""
    print("=" * 60)
    print("  示例 1: 下载单张图片")
    print("=" * 60)

    # books.toscrape.com 上每本书都有封面图
    img_url = "https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7c0cc7571e1407d6c.jpg"

    # ─────────────────────────────────────────────
    # 下载文件的核心：response.content
    #
    # .text    → 给人看的文字（str 类型）
    # .content → 给电脑用的原始数据（bytes 类型）
    #
    # 文件（图片、视频、PDF）都是二进制数据，
    # 所以下载文件时一定要用 .content，而不是 .text
    #
    # 保存时用 "wb" 模式打开文件：
    #   w = write（写入）
    #   b = binary（二进制模式）
    # ─────────────────────────────────────────────
    response = requests.get(img_url, timeout=10)

    if response.status_code == 200:
        filename = "downloaded_book.jpg"
        with open(filename, "wb") as f:
            f.write(response.content)
        print(f"  ✅ 图片已保存: {filename} ({len(response.content)} 字节)")
    else:
        print(f"  ❌ 下载失败，状态码: {response.status_code}")


def example2_download_large_file():
    """示例 2: 下载大文件（流式下载，不吃内存）"""
    print("\n" + "=" * 60)
    print("  示例 2: 流式下载大文件")
    print("=" * 60)

    url = "https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7c0cc7571e1407d6c.jpg"

    # ─────────────────────────────────────────────
    # requests.get(url, stream=True)
    #
    # 普通下载 (stream=False，默认)：
    #   先把整个文件下载到内存 → 然后写入硬盘
    #   问题：如果文件很大（比如 1GB 的视频），内存就爆了
    #
    # 流式下载 (stream=True)：
    #   一边下载一边写入硬盘，只占用一小块内存
    #   就像用水管接水，不需要先用一个超大桶装满
    # ─────────────────────────────────────────────
    response = requests.get(url, stream=True, timeout=30)

    if response.status_code == 200:
        filename = "downloaded_stream.jpg"
        with open(filename, "wb") as f:
            # ─────────────────────────────────────────────
            # response.iter_content(chunk_size=大小)
            #
            # 做了什么：把响应内容分成小块，一块一块地给你
            #          就像吃西瓜一口一口吃，不是整个吞下去
            #
            # 要填什么：
            #   chunk_size (整数): 每小块多大（字节）
            #     8192 = 8KB，常用值
            #
            # 拿回什么：一个迭代器，每次返回一小块数据 (bytes)
            # ─────────────────────────────────────────────
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        file_size = os.path.getsize(filename)
        print(f"  ✅ 文件已保存: {filename} ({file_size} 字节)")


def example3_batch_download():
    """示例 3: 批量下载网页上的所有图片"""
    print("\n" + "=" * 60)
    print("  示例 3: 批量下载图片")
    print("=" * 60)

    # 创建保存图片的文件夹
    # ─────────────────────────────────────────────
    # os.makedirs(路径, exist_ok=True)
    #
    # 做了什么：创建文件夹（包括所有中间层的文件夹）
    #          就像  mkdir -p 命令
    #
    # exist_ok=True → 如果文件夹已经存在，不报错
    #                 不加这个参数，文件夹已存在时会崩溃
    # ─────────────────────────────────────────────
    save_dir = "book_covers"
    os.makedirs(save_dir, exist_ok=True)

    # 先爬取网页，找到所有图片的地址
    base_url = "https://books.toscrape.com/"
    response = requests.get(base_url)
    soup = BeautifulSoup(response.text, "lxml")

    # 找到所有 <img> 标签的 src 属性
    images = soup.select("article.product_pod img")

    print(f"  找到 {len(images)} 张图片，开始下载前 5 张...\n")

    for i, img in enumerate(images[:5], 1):
        # ─────────────────────────────────────────────
        # 处理图片 URL
        # 网页里的图片链接可能是相对路径（如 "media/cache/xxx.jpg"）
        # 需要拼接成完整的 URL
        # ─────────────────────────────────────────────
        img_src = img.get("src", "")
        if not img_src.startswith("http"):
            img_url = base_url + img_src  # 拼接基础 URL
        else:
            img_url = img_src

        # ─────────────────────────────────────────────
        # os.path.basename(路径)
        #
        # 做了什么：从完整路径中提取文件名
        #   比如 "media/cache/abc.jpg" → "abc.jpg"
        #   就像从快递单上只看收件人名字，不看详细地址
        # ─────────────────────────────────────────────
        filename = os.path.basename(img_src)

        # ─────────────────────────────────────────────
        # os.path.join(文件夹, 文件名)
        #
        # 做了什么：把文件夹路径和文件名拼在一起
        #   比如 join("book_covers", "abc.jpg") → "book_covers/abc.jpg"
        #   它会自动处理不同系统的路径分隔符（/ 或 \）
        # ─────────────────────────────────────────────
        save_path = os.path.join(save_dir, filename)

        try:
            img_data = requests.get(img_url, timeout=10).content
            with open(save_path, "wb") as f:
                f.write(img_data)
            print(f"  ✅ {i}. {filename} ({len(img_data)} 字节)")
        except Exception as e:
            print(f"  ❌ {i}. {filename} 下载失败: {e}")

        time.sleep(0.5)  # 礼貌等待

    print(f"\n  📁 图片保存在 {save_dir}/ 文件夹中")


def main():
    example1_download_image()
    example2_download_large_file()
    example3_batch_download()


if __name__ == "__main__":
    main()
