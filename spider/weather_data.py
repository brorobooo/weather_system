# import mysql.connector
# from mysql.connector import Error
# from datetime import datetime
#
# # 数据库配置（根据实际信息修改）
# DB_CONFIG = {
#     "host": "localhost",
#     "user": "root",
#     "password": "root",
#     "database": "weather_system",
# }
#
#
# def process_and_transfer_data():
#     try:
#         # 连接到数据库
#         conn = mysql.connector.connect(**DB_CONFIG)
#         cursor = conn.cursor()
#
#         # Step 1: 创建新表 weather_data（如果不存在）
#         create_table_query = """
#         CREATE TABLE IF NOT EXISTS weather_data (
#             id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
#             城市 VARCHAR(255),
#             时间 DATE,
#             温度 FLOAT,
#             体感温度 FLOAT,
#             天气情况 VARCHAR(255),
#             风力等级 VARCHAR(255),
#             湿度 FLOAT,
#             能见度 FLOAT
#         )
#         """
#         cursor.execute(create_table_query)
#         print("新表 weather_data 已创建/已存在")
#
#         # Step 2: 从原表读取数据
#         cursor.execute("""
#             SELECT 城市, 时间, 温度, 体感温度, 天气情况, 风力等级, 湿度, 能见度
#             FROM weatherdata
#         """)
#         raw_data = cursor.fetchall()
#
#         # Step 3: 处理数据
#         processed_data = []
#         for row in raw_data:
#             # 提取日期部分（格式如 "2025-04-15"）
#             raw_time = row[1]
#             date_part = raw_time.split("T")[0]  # 直接截取 T 前的日期部分
#
#             # 转换为日期对象（可选验证）
#             try:
#                 date_obj = datetime.strptime(date_part, "%Y-%m-%d").date()
#             except ValueError as e:
#                 print(f"时间格式错误: {raw_time}, 错误: {e}")
#                 continue  # 跳过无效数据
#
#             # 重组数据（映射字段：休感温度 -> 体感温度）
#             processed_row = (
#                 row[0],  # 城市
#                 date_obj,  # 处理后的时间
#                 row[2],  # 温度
#                 row[3],  # 原"休感温度" -> 新"体感温度"
#                 row[4],  # 天气情况
#                 row[5],  # 风力等级
#                 row[6],  # 湿度
#                 row[7]  # 能见度
#             )
#             processed_data.append(processed_row)
#
#         # Step 4: 插入数据到新表
#         insert_query = """
#             INSERT INTO weather_data (
#                 城市, 时间, 温度, 体感温度, 天气情况, 风力等级, 湿度, 能见度
#             ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
#         """
#         cursor.executemany(insert_query, processed_data)
#         conn.commit()
#         print(f"成功插入 {len(processed_data)} 条数据到 weather_data 表")
#
#     except Error as e:
#         print(f"数据库错误: {e}")
#     finally:
#         if conn.is_connected():
#             cursor.close()
#             conn.close()
#             print("数据库连接已关闭")
#
#
# if __name__ == "__main__":
#     process_and_transfer_data()
import mysql.connector
from mysql.connector import Error
from datetime import datetime

# 数据库配置（根据实际信息修改）
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "weather_system",
}


def process_and_transfer_data():
    try:
        # 连接到数据库
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Step 1: 创建新表 weather_data（如果不存在）
        create_table_query = """
        CREATE TABLE IF NOT EXISTS weather_data (
            id INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
            城市 VARCHAR(255),
            时间 DATE,
            温度 FLOAT,
            体感温度 FLOAT,
            天气情况 VARCHAR(255),
            风力等级 VARCHAR(255),
            湿度 FLOAT,
            能见度 FLOAT
        )
        """
        cursor.execute(create_table_query)
        print("新表 weather_data 已创建/已存在")

        # 新增：每次运行前清空 weather_data 表
        truncate_query = "TRUNCATE TABLE weather_data;"
        cursor.execute(truncate_query)
        print("已清空 weather_data 表中的原有数据")

        # Step 2: 从原表读取数据
        cursor.execute("""
            SELECT 城市, 时间, 温度, 体感温度, 天气情况, 风力等级, 湿度, 能见度
            FROM weatherdata
        """)
        raw_data = cursor.fetchall()

        # Step 3: 处理数据
        processed_data = []
        for row in raw_data:
            # 提取日期部分（格式如 "2025-04-15"）
            raw_time = row[1]
            date_part = raw_time.split("T")[0]  # 直接截取 T 前的日期部分

            # 转换为日期对象（可选验证）
            try:
                date_obj = datetime.strptime(date_part, "%Y-%m-%d").date()
            except ValueError as e:
                print(f"时间格式错误: {raw_time}, 错误: {e}")
                continue  # 跳过无效数据

            # 重组数据（映射字段：休感温度 -> 体感温度）
            processed_row = (
                row[0],  # 城市
                date_obj,  # 处理后的时间
                row[2],  # 温度
                row[3],  # 原"休感温度" -> 新"体感温度"
                row[4],  # 天气情况
                row[5],  # 风力等级
                row[6],  # 湿度
                row[7]  # 能见度
            )
            processed_data.append(processed_row)

        # Step 4: 插入数据到新表
        insert_query = """
            INSERT INTO weather_data (
                城市, 时间, 温度, 体感温度, 天气情况, 风力等级, 湿度, 能见度
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.executemany(insert_query, processed_data)
        conn.commit()
        print(f"成功插入 {len(processed_data)} 条数据到 weather_data 表")

    except Error as e:
        print(f"数据库错误: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
            print("数据库连接已关闭")


if __name__ == "__main__":
    process_and_transfer_data()