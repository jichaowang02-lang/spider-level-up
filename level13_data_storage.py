"""
==========================================================
  Level 13: 数据存储 —— 把爬到的数据存起来
==========================================================

  之前我们把数据保存成 CSV 和 JSON 文件，但这有局限：
    - 数据量大了文件很难管理
    - 没法高效地搜索和筛选
    - 多次爬取会覆盖旧数据

  更好的方案：存到数据库！

  本节介绍三种常用方式：
    1. SQLite  — Python 自带，零配置，适合中小项目
    2. MongoDB — 灵活的文档数据库，适合结构不固定的数据
    3. pandas  — 数据分析利器，好用的数据处理和导出工具

  准备工作：
    SQLite: Python 自带，无需安装
    MongoDB: pip install pymongo（还需安装 MongoDB 服务）
    pandas: pip install pandas
"""

import sqlite3
import json


def example1_sqlite():
    """示例 1: SQLite 数据库（Python 自带，开袋即食）"""
    print("=" * 60)
    print("  示例 1: SQLite 数据库")
    print("=" * 60)

    print("  SQLite 是什么？")
    print("  一个文件就是一个数据库，不需要装任何软件")
    print("  Python 自带 sqlite3 模块，直接用\n")

    # ─────────────────────────────────────────────
    # sqlite3.connect(数据库文件名)
    #
    # 做了什么：打开（或创建）一个数据库文件
    #          就像打开一个 Excel 文件，不存在就新建
    #
    # 要填什么：数据库文件名（字符串），如 "data.db"
    #          也可以用 ":memory:" 创建内存数据库（关了就没了）
    #
    # 拿回什么：Connection 对象（数据库连接）
    # ─────────────────────────────────────────────
    conn = sqlite3.connect("books.db")

    # ─────────────────────────────────────────────
    # conn.cursor()
    #
    # 做了什么：创建一个"操作员"（游标）
    #          所有数据库操作都通过这个操作员来执行
    # ─────────────────────────────────────────────
    cursor = conn.cursor()

    # ─────────────────────────────────────────────
    # cursor.execute(SQL 语句)
    #
    # 做了什么：执行一条 SQL 命令
    #
    # SQL 是什么？
    #   数据库的"命令语言"，告诉数据库你要做什么
    #   CREATE TABLE → 创建表格
    #   INSERT INTO  → 插入数据
    #   SELECT       → 查询数据
    #   DELETE       → 删除数据
    # ─────────────────────────────────────────────

    # 创建表（如果不存在）
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price TEXT NOT NULL
        )
    """)
    # 解读：创建一个叫 books 的表，有 3 列：
    #   id    → 自动编号
    #   title → 书名（文本）
    #   price → 价格（文本）

    # 插入数据（用 ? 占位符防止 SQL 注入）
    sample_books = [
        ("A Light in the Attic", "£51.77"),
        ("Tipping the Velvet", "£53.74"),
        ("Soumission", "£50.10"),
    ]

    # ─────────────────────────────────────────────
    # cursor.executemany(SQL模板, 数据列表)
    #
    # 做了什么：用同一条 SQL 批量插入多条数据
    #          比一条一条 execute 快得多
    #
    # SQL 中的 ? 是占位符，会被数据列表里的值依次替换
    # ─────────────────────────────────────────────
    cursor.executemany(
        "INSERT INTO books (title, price) VALUES (?, ?)",
        sample_books
    )

    # ─────────────────────────────────────────────
    # conn.commit()
    #
    # 做了什么：把操作"存盘"
    #          不 commit 的话，刚才的操作不会真正写入文件
    #          就像编辑文档后要按 Ctrl+S 保存
    # ─────────────────────────────────────────────
    conn.commit()
    print(f"  ✅ 已插入 {len(sample_books)} 条数据")

    # 查询数据
    # ─────────────────────────────────────────────
    # cursor.fetchall()
    #
    # 做了什么：拿到查询结果的所有行
    # 拿回什么：列表套元组，比如 [(1, "书名", "价格"), ...]
    #
    # 相关方法：
    #   .fetchone()      → 只拿一行
    #   .fetchmany(n)    → 拿 n 行
    # ─────────────────────────────────────────────
    cursor.execute("SELECT * FROM books")
    rows = cursor.fetchall()

    print(f"\n  数据库中的所有书:")
    for row in rows:
        print(f"    ID={row[0]}, 书名={row[1]}, 价格={row[2]}")

    conn.close()
    print(f"\n  📁 数据已保存到 books.db")


def example2_pandas():
    """示例 2: 用 pandas 处理和存储数据"""
    print("\n" + "=" * 60)
    print("  示例 2: pandas 数据处理")
    print("=" * 60)

    try:
        # ─────────────────────────────────────────────
        # pandas —— 数据分析瑞士军刀
        #
        # 做了什么：提供了 DataFrame（数据表格）对象
        #          就像 Python 里的 Excel，可以轻松地
        #          筛选、排序、统计、导出数据
        #
        # 安装：pip install pandas
        # ─────────────────────────────────────────────
        import pandas as pd
    except ImportError:
        print("  ⚠️ 请先安装: pip install pandas")
        return

    # 模拟爬到的数据
    data = [
        {"title": "A Light in the Attic", "price": "£51.77", "stock": 22},
        {"title": "Tipping the Velvet", "price": "£53.74", "stock": 20},
        {"title": "Soumission", "price": "£50.10", "stock": 20},
        {"title": "Sharp Objects", "price": "£47.82", "stock": 20},
        {"title": "Sapiens", "price": "£54.23", "stock": 20},
    ]

    # ─────────────────────────────────────────────
    # pd.DataFrame(数据列表)
    #
    # 做了什么：把字典列表变成一张"表格"
    # 每个字典的键变成列名，值变成数据
    # ─────────────────────────────────────────────
    df = pd.DataFrame(data)
    print(f"  创建的数据表:\n{df}\n")

    # ─────────────────────────────────────────────
    # 导出为各种文件格式
    #
    # df.to_csv("文件名")    → 保存为 CSV（Excel 能打开）
    # df.to_json("文件名")   → 保存为 JSON
    # df.to_excel("文件名")  → 保存为 Excel（需要 pip install openpyxl）
    #
    # index=False → 不保存行号列（通常不需要）
    # ─────────────────────────────────────────────
    df.to_csv("books_pandas.csv", index=False, encoding="utf-8-sig")
    df.to_json("books_pandas.json", orient="records", force_ascii=False, indent=2)

    print("  ✅ 已导出:")
    print("    📁 books_pandas.csv")
    print("    📁 books_pandas.json")


def example3_avoid_duplicates():
    """示例 3: 去重——避免重复数据"""
    print("\n" + "=" * 60)
    print("  示例 3: 去重技巧")
    print("=" * 60)

    conn = sqlite3.connect(":memory:")  # 用内存数据库演示
    cursor = conn.cursor()

    # ─────────────────────────────────────────────
    # UNIQUE 约束 + INSERT OR IGNORE
    #
    # 在建表时给某列加 UNIQUE → 不允许重复值
    # 插入时用 INSERT OR IGNORE → 如果重复就跳过，不报错
    #
    # 这样多次爬取同一个网站，数据不会重复
    # ─────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE,
            price TEXT
        )
    """)

    # 模拟两次爬取，有重复数据
    batch1 = [("书A", "¥10"), ("书B", "¥20"), ("书C", "¥30")]
    batch2 = [("书B", "¥20"), ("书C", "¥30"), ("书D", "¥40")]  # B 和 C 重复

    cursor.executemany("INSERT OR IGNORE INTO books (title, price) VALUES (?, ?)", batch1)
    print(f"  第 1 次爬取: 插入 {len(batch1)} 条")

    cursor.executemany("INSERT OR IGNORE INTO books (title, price) VALUES (?, ?)", batch2)
    print(f"  第 2 次爬取: 插入 {len(batch2)} 条（重复的会自动跳过）")

    cursor.execute("SELECT COUNT(*) FROM books")
    count = cursor.fetchone()[0]
    print(f"\n  ✅ 数据库中实际数据: {count} 条（自动去重了！）")

    cursor.execute("SELECT * FROM books")
    for row in cursor.fetchall():
        print(f"    {row}")

    conn.close()


def main():
    example1_sqlite()
    example2_pandas()
    example3_avoid_duplicates()


if __name__ == "__main__":
    main()
