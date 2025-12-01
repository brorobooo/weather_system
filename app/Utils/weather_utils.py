from pymysql import connect
from collections import defaultdict
from pymysql.cursors import DictCursor

def create_connection():
    """创建数据库连接"""
    return connect(
        host='localhost',
        user='root',
        password='123456',
        database='weather_system',
        port=3306,
        charset='utf8mb4',
        cursorclass=DictCursor
    )

def city_tem(data_type='温度', date=None):
    """获取省份天气数据（增强版）

    Args:
        data_type: 数据类型，默认为'温度'
        date: 日期过滤，默认为None

    Returns:
        包含各省份气象数据的字典
    """
    try:
        conn = create_connection()
        with conn.cursor() as cursor:
            # 构建动态查询
            sql = """
                SELECT
                    城市,
                    ROUND(AVG(温度),1) AS 温度,
                    ROUND(AVG(体感温度),1) AS 体感温度,
                    MAX(风力等级) AS 风力等级,
                    ROUND(AVG(湿度),1) AS 湿度,
                    ROUND(AVG(能见度),1) AS 能见度
                FROM weatherdata
                {where_clause}
                GROUP BY 城市
            """.format(
                where_clause=f"WHERE DATE(时间) = '{date}'" if date else ""
            )

            cursor.execute(sql)
            city_data = cursor.fetchall()

        # 标准省份名称列表（与地图匹配）
        # 这些名称必须与地图中的名称完全一致
        province_list = [
            '北京', '天津', '河北', '山西', '内蒙古', '辽宁', '吉林', '黑龙江',
            '上海', '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南',
            '湖北', '湖南', '广东', '广西', '海南', '重庆', '四川', '贵州',
            '云南', '西藏', '陕西', '甘肃', '青海', '宁夏', '新疆', '台湾',
            '香港', '澳门'
        ]

        # 城市到标准省份名称的映射
        # 确保所有省份名称与地图中的名称完全一致
        special_city_map = {
            # 直辖市
            '北京市': '北京',
            '北京': '北京',
            '天津市': '天津',
            '天津': '天津',
            '上海市': '上海',
            '上海': '上海',
            '重庆市': '重庆',
            '重庆': '重庆',

            # 省会城市
            '石家庄': '河北',
            '河北省': '河北',
            '太原': '山西',
            '山西省': '山西',
            '呼和浩特': '内蒙古',
            '内蒙古自治区': '内蒙古',
            '沈阳': '辽宁',
            '辽宁省': '辽宁',
            '长春': '吉林',
            '吉林省': '吉林',
            '哈尔滨': '黑龙江',
            '黑龙江省': '黑龙江',
            '南京': '江苏',
            '江苏省': '江苏',
            '杭州': '浙江',
            '浙江省': '浙江',
            '合肥': '安徽',
            '安徽省': '安徽',
            '福州': '福建',
            '福建省': '福建',
            '南昌': '江西',
            '江西省': '江西',
            '济南': '山东',
            '山东省': '山东',
            '郑州': '河南',
            '河南省': '河南',
            '武汉': '湖北',
            '湖北省': '湖北',
            '长沙': '湖南',
            '湖南省': '湖南',
            '广州': '广东',
            '广东省': '广东',
            '南宁': '广西',
            '广西壮族自治区': '广西',
            '海口': '海南',
            '海南省': '海南',
            '成都': '四川',
            '四川省': '四川',
            '贵阳': '贵州',
            '贵州省': '贵州',
            '昆明': '云南',
            '云南省': '云南',
            '拉萨': '西藏',
            '西藏自治区': '西藏',
            '西安': '陕西',
            '陕西省': '陕西',
            '兰州': '甘肃',
            '甘肃省': '甘肃',
            '西宁': '青海',
            '青海省': '青海',
            '银川': '宁夏',
            '宁夏回族自治区': '宁夏',
            '乌鲁木齐': '新疆',
            '新疆维吾尔自治区': '新疆',
            '台北': '台湾',
            '台湾省': '台湾',
            '香港': '香港',
            '香港特别行政区': '香港',
            '澳门': '澳门',
            '澳门特别行政区': '澳门',
        }

        # 聚合省份数据
        province_stats = defaultdict(list)
        for record in city_data:
            city = record['城市']

            # 首先检查特殊城市映射
            if city in special_city_map:
                province = special_city_map[city]
                province_stats[province].append(record)
                continue

            # 然后检查城市名称是否包含省份名称
            matched = False
            for province in province_list:
                if province in city or city in province:
                    province_stats[province].append(record)
                    matched = True
                    break

            # 如果没有匹配，将其归类为“其他”
            if not matched:
                print(f"未匹配的城市: {city}")
                province_stats['其他'].append(record)

        # 计算省份平均值
        result = {}
        for province, records in province_stats.items():
            if records:
                # 处理风力等级，将字符串转换为数字
                wind_levels = []
                for r in records:
                    try:
                        # 尝试将风力等级转换为数字
                        if isinstance(r['风力等级'], str) and '级' in r['风力等级']:
                            wind_level = float(r['风力等级'].replace('级', ''))
                        else:
                            wind_level = float(r['风力等级'])
                        wind_levels.append(wind_level)
                    except (ValueError, TypeError):
                        # 如果转换失败，使用默认值
                        wind_levels.append(0)

                # 确保有风力数据
                max_wind = max(wind_levels) if wind_levels else 0

                # 处理能见度数据
                visibility_values = []
                for r in records:
                    try:
                        if '能见度' in r and r['能见度'] is not None:
                            visibility_values.append(float(r['能见度']))
                    except (ValueError, TypeError):
                        pass

                # 计算能见度平均值
                avg_visibility = round(sum(visibility_values) / len(visibility_values), 1) if visibility_values else 0

                result[province] = {
                    '温度': round(sum(r['温度'] for r in records) / len(records), 1),
                    '湿度': round(sum(r['湿度'] for r in records) / len(records), 1),
                    '风力': max_wind,  # 使用数字而非字符串
                    '能见度': avg_visibility  # 使用计算的平均值
                }
        return result

    except Exception as e:
        print(f"数据库操作失败: {str(e)}")
        return {}
    finally:
        if conn:
            conn.close()
