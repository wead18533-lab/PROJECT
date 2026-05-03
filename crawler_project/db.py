import mysql.connector
from config import DB_CONFIG
import datetime


def get_conn():
    conn = mysql.connector.connect(**DB_CONFIG)
    conn.set_charset_collation('utf8mb4', 'utf8mb4_unicode_ci')
    return conn


def ensure_author_columns():
    """
    确保作者字段存在，如果不存在则创建
    """
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        # 检查作者字段是否存在
        cursor.execute("""
            SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = 'bilibili视频数据' AND COLUMN_NAME = '作者'
        """)
        
        if not cursor.fetchone():
            # 字段不存在，创建它们
            print("⚠️  作者字段不存在，正在创建...")
            cursor.execute("""
                ALTER TABLE bilibili视频数据 
                ADD COLUMN 作者 VARCHAR(200) DEFAULT ''
            """)
            print("✅ 作者字段创建成功")
        
        # 检查作者ID字段
        cursor.execute("""
            SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = 'bilibili视频数据' AND COLUMN_NAME = '作者ID'
        """)
        
        if not cursor.fetchone():
            print("⚠️  作者ID字段不存在，正在创建...")
            cursor.execute("""
                ALTER TABLE bilibili视频数据 
                ADD COLUMN 作者ID VARCHAR(50) DEFAULT ''
            """)
            print("✅ 作者ID字段创建成功")
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"⚠️  创建作者字段时出错: {e}")


def insert_video(video):
    conn = get_conn()
    cursor = conn.cursor()

    # ===== ✅ 处理发布时间（兼容不同接口）=====
    pub_ts = video.get("pubdate") or video.get("created")

    if pub_ts:
        pub_time = datetime.datetime.fromtimestamp(pub_ts)
    else:
        pub_time = None  # 防止报错

    # ===== 获取作者信息 =====
    author_name = video.get("作者", "")
    author_id = video.get("作者ID", "")

    # ===== SQL =====
    sql = """
    INSERT INTO bilibili视频数据
    (视频ID, 标题, 视频链接, 播放量, 点赞数, 投币数, 收藏数, 转发数, 标签, 简介, 来源, 抓取关键词, AI总结, 发布时间, 作者, 作者ID)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)

    ON DUPLICATE KEY UPDATE
    标题=VALUES(标题),
    视频链接=VALUES(视频链接),
    播放量=VALUES(播放量),
    点赞数=VALUES(点赞数),
    投币数=VALUES(投币数),
    收藏数=VALUES(收藏数),
    转发数=VALUES(转发数),
    标签=VALUES(标签),
    简介=VALUES(简介),
    来源=VALUES(来源),
    抓取关键词=VALUES(抓取关键词),
    AI总结=VALUES(AI总结),
    发布时间=VALUES(发布时间),
    作者=VALUES(作者),
    作者ID=VALUES(作者ID)
    """

    # ===== values =====
    values = (
        video["视频ID"],
        video["标题"],
        video["视频链接"],
        video["播放量"],
        video["点赞数"],
        video["投币数"],
        video["收藏数"],
        video["转发数"],
        video["标签"],
        video["简介"],
        video["来源"],
        video["抓取关键词"],
        video["AI总结"],
        pub_time,
        author_name,
        author_id
    )

    try:
        cursor.execute(sql, values)
        conn.commit()
    except mysql.connector.errors.ProgrammingError as e:
        # 如果是字段不存在的错误，尝试自动创建字段
        if "1054" in str(e) and "作者" in str(e):
            print("⚠️  作者字段不存在，正在自动创建...")
            conn.close()
            ensure_author_columns()
            # 重试插入
            insert_video(video)
            return
        else:
            raise

    cursor.close()
    conn.close()