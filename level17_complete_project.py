"""
==========================================================
  Level 17: 综合实战 —— 从零爬取一个完整网站
==========================================================

  前面 16 个关卡像打怪升级，每关学一个技能。
  这一关，我们把所有技能组合起来，
  完成一个真正有用的爬虫项目！

  目标：
    爬取 books.toscrape.com 上的所有书本信息
    包括：书名、价格、库存、评分、简介、封面图片

  涉及的技能：
    Level 0  → requests 发请求
    Level 1  → BeautifulSoup 解析
    Level 2  → 伪装请求头
    Level 6  → 控制频率 + 错误重试
    Level 11 → 正则提取数据
    Level 12 → 下载封面图片
    Level 13 → 保存到 SQLite 数据库

  准备工作：
    pip install requests beautifulsoup4 lxml
"""

import requests
from bs4 import BeautifulSoup
import sqlite3
import os
import re
import time
import random


# ============================================
# 第 1 步：配置（把所有设置放在一起，方便修改）
# ============================================

BASE_URL = "https://books.toscrape.com/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
}
DB_FILE = "books_complete.db"
IMG_DIR = "book_images"
MAX_PAGES = 5              # 最多爬几页（设 0 表示全部）
REQUEST_DELAY = (0.5, 1.5)  # 每次请求间隔（秒）


# ============================================
# 第 2 步：封装健壮的请求函数（Level 6 的技能）
# ============================================

def safe_get(url, max_retries=3):
    """
    发送请求，失败自动重试。

    要填什么：url (字符串) — 要访问的网址
    拿回什么：Response 对象（成功）或 None（失败）
    """
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            if response.status_code == 200:
                return response
            print(f"  ⚠️ {response.status_code} (尝试 {attempt}/{max_retries})")
        except requests.exceptions.RequestException as e:
            print(f"  ❌ 请求异常: {e} (尝试 {attempt}/{max_retries})")

        if attempt < max_retries:
            time.sleep(attempt * 2)

    return None


# ============================================
# 第 3 步：创建数据库（Level 13 的技能）
# ============================================

def init_database():
    """创建数据库和表结构"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE,
            price REAL,
            rating INTEGER,
            stock INTEGER,
            description TEXT,
            detail_url TEXT,
            image_path TEXT
        )
    """)
    # REAL    = 浮点数（小数），用来存价格
    # INTEGER = 整数，用来存评分和库存
    # TEXT    = 文字

    conn.commit()
    return conn


# ============================================
# 第 4 步：解析列表页（Level 1 的技能）
# ============================================

def parse_list_page(soup):
    """
    从列表页解析出每本书的基础信息。

    要填什么：soup (BeautifulSoup) — 已解析的列表页
    拿回什么：列表，每个元素是字典 {"title": ..., "price": ..., ...}
    """
    books = []
    products = soup.select("article.product_pod")

    # 评分文字 → 数字的映射
    rating_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

    for product in products:
        title = product.select_one("h3 a")["title"]
        price_text = product.select_one(".price_color").text

        # ─── 用正则提取价格中的数字（Level 11 的技能）───
        # "£51.77" → 提取出 "51.77" → 转为浮点数
        price_match = re.search(r"[\d.]+", price_text)
        price = float(price_match.group()) if price_match else 0.0

        # 提取评分
        star_tag = product.select_one("p.star-rating")
        rating_class = star_tag["class"][1] if star_tag else "Zero"
        rating = rating_map.get(rating_class, 0)

        # 详情页链接
        detail_href = product.select_one("h3 a")["href"]
        if detail_href.startswith("catalogue/"):
            detail_url = BASE_URL + detail_href
        else:
            detail_url = BASE_URL + "catalogue/" + detail_href

        # 封面图链接
        img_src = product.select_one("img")["src"]
        img_url = BASE_URL + img_src if not img_src.startswith("http") else img_src

        books.append({
            "title": title,
            "price": price,
            "rating": rating,
            "detail_url": detail_url,
            "img_url": img_url,
        })

    return books


# ============================================
# 第 5 步：解析详情页（获取更多信息）
# ============================================

def parse_detail_page(url):
    """
    从书的详情页获取库存和简介信息。

    要填什么：url (字符串) — 详情页的网址
    拿回什么：字典 {"stock": 数量, "description": "简介"}
    """
    response = safe_get(url)
    if not response:
        return {"stock": 0, "description": ""}

    soup = BeautifulSoup(response.text, "lxml")

    # 提取库存数量
    stock_text = soup.select_one(".instock.availability")
    stock = 0
    if stock_text:
        # 文字里有 "In stock (22 available)" → 用正则提取数字
        stock_match = re.search(r"\d+", stock_text.text)
        stock = int(stock_match.group()) if stock_match else 0

    # 提取简介
    desc_tag = soup.select_one("#product_description ~ p")
    description = desc_tag.text.strip() if desc_tag else ""

    time.sleep(random.uniform(*REQUEST_DELAY))  # 礼貌等待

    return {"stock": stock, "description": description}


# ============================================
# 第 6 步：下载封面图片（Level 12 的技能）
# ============================================

def download_image(img_url, title):
    """
    下载书的封面图。

    拿回什么：保存的文件路径，或空字符串（失败时）
    """
    os.makedirs(IMG_DIR, exist_ok=True)

    # 用书名做文件名，去掉不合法的字符
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', title)[:50]
    filename = os.path.join(IMG_DIR, f"{safe_name}.jpg")

    # 如果已经下载过就跳过
    if os.path.exists(filename):
        return filename

    response = safe_get(img_url)
    if response:
        with open(filename, "wb") as f:
            f.write(response.content)
        return filename

    return ""


# ============================================
# 第 7 步：主程序 —— 把所有步骤串起来
# ============================================

def main():
    print("🕷️ 综合实战爬虫启动！")
    print(f"   目标: {BASE_URL}")
    print(f"   数据库: {DB_FILE}")
    print(f"   图片目录: {IMG_DIR}/")
    print()

    conn = init_database()
    cursor = conn.cursor()

    total_saved = 0
    page = 1

    while True:
        # 检查是否到达页数限制
        if MAX_PAGES > 0 and page > MAX_PAGES:
            print(f"\n  已达到最大页数限制 ({MAX_PAGES} 页)")
            break

        # 构造列表页 URL
        if page == 1:
            list_url = BASE_URL
        else:
            list_url = f"{BASE_URL}catalogue/page-{page}.html"

        print(f"  📄 第 {page} 页: {list_url}")

        response = safe_get(list_url)
        if not response:
            print(f"  ❌ 无法打开第 {page} 页，停止")
            break

        soup = BeautifulSoup(response.text, "lxml")
        books = parse_list_page(soup)

        if not books:
            print(f"  📭 第 {page} 页没有书了，停止")
            break

        # 处理每本书
        for i, book in enumerate(books, 1):
            print(f"    📖 [{i}/{len(books)}] {book['title'][:40]}...", end="")

            # 获取详情
            detail = parse_detail_page(book["detail_url"])

            # 下载封面
            img_path = download_image(book["img_url"], book["title"])

            # 存入数据库（重复的自动跳过）
            try:
                cursor.execute(
                    """INSERT OR IGNORE INTO books
                       (title, price, rating, stock, description, detail_url, image_path)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        book["title"],
                        book["price"],
                        book["rating"],
                        detail["stock"],
                        detail["description"],
                        book["detail_url"],
                        img_path,
                    )
                )
                if cursor.rowcount > 0:
                    total_saved += 1
                    print(" ✅")
                else:
                    print(" ⏭️ 已存在")
            except Exception as e:
                print(f" ❌ {e}")

            conn.commit()

        # 检查有没有下一页
        next_btn = soup.select_one("li.next a")
        if not next_btn:
            print(f"\n  🏁 没有下一页了")
            break

        page += 1
        time.sleep(random.uniform(*REQUEST_DELAY))

    conn.close()

    # 最终统计
    print()
    print("=" * 60)
    print("  🎉 爬取完成！")
    print("=" * 60)
    print(f"  📊 本次新增: {total_saved} 本书")
    print(f"  💾 数据库:   {DB_FILE}")
    print(f"  🖼️  封面图片:  {IMG_DIR}/ 目录")
    print()
    print("  查看数据的方法:")
    print("    import sqlite3")
    print(f"    conn = sqlite3.connect('{DB_FILE}')")
    print("    cursor = conn.cursor()")
    print("    cursor.execute('SELECT title, price, rating FROM books')")
    print("    for row in cursor.fetchall():")
    print("        print(row)")


if __name__ == "__main__":
    main()
