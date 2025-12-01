# spider/map.py
import pymysql
from datetime import datetime
import random

# 数据库配置
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "weather_system",
    "charset": "utf8mb4"
}

def init_db():
    """初始化数据库表"""
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()

    # 创建天气数据表
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS weather_data (
        id INT AUTO_INCREMENT PRIMARY KEY,
        province VARCHAR(50) NOT NULL,
        temperature FLOAT,
        humidity FLOAT,
        wind_level FLOAT,
        visibility FLOAT,
        update_time DATETIME
    )
    """
    cursor.execute(create_table_sql)
    
    # 插入测试数据
    test_data = [
        ('北京', 28, 75, 3, 10),
        ('上海', 30, 80, 2, 8),
        ('广州', 32, 85, 2, 9),
        ('深圳', 31, 82, 3, 8),
        ('天津', 27, 70, 4, 9),
        ('重庆', 29, 78, 2, 7),
        ('成都', 26, 83, 1, 8),
        ('杭州', 29, 77, 2, 9),
        ('武汉', 30, 81, 3, 8),
        ('西安', 27, 68, 3, 10),
        ('南京', 28, 76, 2, 9),
        ('长沙', 29, 79, 2, 8),
        ('青岛', 25, 73, 4, 10),
        ('厦门', 30, 84, 3, 8),
        ('哈尔滨', 22, 65, 4, 10),
        ('澳门', 31, 85, 4, 7)
    ]

    insert_sql = """
    INSERT INTO weather_data (province, temperature, humidity, wind_level, visibility, update_time)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    current_time = datetime.now()
    for data in test_data:
        cursor.execute(insert_sql, (*data, current_time))

    conn.commit()
    cursor.close()
    conn.close()

def get_province_weather_from_db():
    """从数据库获取各省份的天气数据

    Returns:
        包含各省份天气数据的字典，格式与和风天气API兼容
    """
    try:
        conn = pymysql.connect(**db_config)
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 获取最新的天气数据
        query = """
        SELECT province, temperature, humidity, wind_level, visibility, update_time
        FROM weather_data
        WHERE update_time = (SELECT MAX(update_time) FROM weather_data)
        """

        cursor.execute(query)
        results = cursor.fetchall()

        province_weather = {}
        for row in results:
            province = row['province']
            temperature = float(row['temperature'])
            humidity = float(row['humidity'])
            wind_level = float(row['wind_level'])
            visibility = float(row['visibility'])

            # 添加一些随机波动，使数据看起来更真实
            temperature += random.uniform(-1.0, 1.0)
            humidity += random.uniform(-5.0, 5.0)

            province_weather[province] = {
                "温度": round(temperature, 1),
                "湿度": round(humidity, 1),
                "风力": round(wind_level, 1),
                "能见度": round(visibility, 1)
            }

        return province_weather

    except Exception as e:
        print(f"从数据库获取天气数据时出错: {str(e)}")
        return {}

    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    # 初始化数据库
    init_db()
    print("数据库初始化完成")
