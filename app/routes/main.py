import json
from datetime import datetime, timedelta
import pandas as pd
import requests
from flask import Blueprint, url_for, flash, current_app
from flask_login import login_required, current_user
from app.routes.map import map_bp
from app.Utils.weather_utils import city_tem
from app.Utils.hefeng_api import get_province_weather
from app.forms import ChangePasswordForm, ChangeEmailForm, HistoryAnalysisForm
from app.models import User, UserSearchHistory, WeatherHistory, WeatherData, ProvinceWeatherMap
import logging
from flask import Flask, render_template, request, redirect, session, jsonify
from collections import Counter
from app.extensions import db, cache  # 新增cache导入
from sqlalchemy import text, func
from app.chart_utils import (generate_temp_top10_chart,
                             generate_temp_low_chart,
                             generate_wind_pie_chart,
                             generate_humidity_ring_chart,
                             generate_history_temp_high_chart,
                             generate_history_temp_low_chart,
                             generate_weather_pie_chart,
                             generate_wind_ring_chart
                             )
from collections import defaultdict
import re
from pyecharts import options as opts
from pyecharts.charts import Line, Pie, Bar

main_bp = Blueprint('main', __name__)
logger = logging.getLogger(__name__)


# ---------------------- 欢迎页路由 ----------------------
# app/routes/main.py
@main_bp.route('/')
def root():
    """根路由：未登录跳转欢迎页，已登录跳转主页"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    else:
        return redirect(url_for('main.welcome'))


@main_bp.route('/index')
@login_required
def index():
    try:
        # 实时天气数据查询
        temp_high = WeatherData.query.order_by(WeatherData.温度.desc()).limit(10).all()
        temp_low = WeatherData.query.order_by(WeatherData.温度.asc()).limit(10).all()
        wind_high = WeatherData.query.order_by(WeatherData.风力等级.desc()).limit(10).all()
        humidity_high = WeatherData.query.order_by(WeatherData.湿度.desc()).limit(10).all()

        # 计算今天和昨天的平均温度
        today = datetime.now().date()
        yesterday = today - timedelta(days=1)

        # 获取今天的平均温度
        today_avg_temp = db.session.query(func.avg(WeatherData.温度)).filter(
            func.date(WeatherData.时间) == today
        ).scalar() or 0

        # 获取昨天的平均温度
        yesterday_temp = db.session.query(func.avg(WeatherData.温度)).filter(
            func.date(WeatherData.时间) == yesterday
        ).scalar() or 0

        # 新增：统计天气类型数量
        weather_stats = {
            "晴": WeatherData.query.filter(WeatherData.天气情况.like('%晴%')).count(),
            "雨": WeatherData.query.filter(WeatherData.天气情况.like('%雨%')).count(),
            "多云": WeatherData.query.filter_by(天气情况="多云").count(),
            "雪": WeatherData.query.filter(WeatherData.天气情况.like('%雪%')).count()

        }

        # 生成图表
        charts = {
            'temp_top10': generate_temp_top10_chart(temp_high).render_embed(),
            'temp_low': generate_temp_low_chart(temp_low).render_embed(),
            'wind_pie': generate_wind_pie_chart(wind_high).render_embed(),
            'humidity_ring': generate_humidity_ring_chart(humidity_high).render_embed()
        }

        return render_template('index.html',
                               charts=charts,
                               weather_stats=weather_stats,
                               today_avg_temp=round(float(today_avg_temp), 1),
                               yesterday_temp=round(float(yesterday_temp), 1))
    except Exception as e:
        logger.error(f"Index page error: {str(e)}")
        return f"数据加载失败: {str(e)}", 500


@main_bp.route('/welcome')
def welcome():
    """欢迎页面，不需要登录即可访问"""
    return render_template('welcome.html')


# ---------------------- 数据仪表盘路由 ----------------------
def process_and_render_data(data):
    """处理实时数据生成图表"""
    weather_counts = Counter()
    temp_data = []
    wind_data = []
    humidity_data = []

    for item in data:
        try:
            # 实时数据字段访问（假设缓存存储WeatherData对象）
            weather = item.天气情况
            weather_counts[weather] += 1

            # 温度处理
            temp_data.append((item.城市, float(item.温度)))

            # 风力处理（移除'级'字并转换）
            wind = float(str(item.风力等级).replace('级', ''))
            wind_data.append((item.城市, wind))
        except AttributeError as e:
            logger.error(f"数据字段缺失: {str(e)}")
        except ValueError as e:
            logger.error(f"数据转换错误: {str(e)}")
        except Exception as e:
            logger.error(f"未知错误: {str(e)}")

            # 返回处理后的数据或调用渲染函数
        return {
            'weather_counts': weather_counts,
            'temp_data': temp_data,
            'wind_data': wind_data,
            'humidity_data': humidity_data
        }


# ---------------------- 图表生成工具函数 ----------------------
def generate_combined_temp_chart(high_data, low_data):
    """生成双柱状温度对比图"""
    cities_high = [x[0] for x in high_data]
    values_high = [x[1] for x in high_data]
    cities_low = [x[0] for x in low_data]
    values_low = [x[1] for x in low_data]

    bar = (
        Bar(init_opts=opts.InitOpts(width="100%", height="400px"))
        .add_xaxis(cities_high)
        .add_yaxis("最高温度", values_high, color="#c23531")
        .add_xaxis(cities_low)
        .add_yaxis("最低温度", values_low, color="#2f4554")
        .set_global_opts(
            title_opts=opts.TitleOpts(title="城市温度极值TOP10"),
            datazoom_opts=[opts.DataZoomOpts(type_="inside")],
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )
    return bar


def get_realtime_weather_stats():
    """获取实时天气统计数据"""
    # 从weatherdata表获取所有记录
    records = WeatherData.query.all()

    # 统计天气类型
    weather_stats = defaultdict(int)
    for record in records:
        if record.天气情况:
            weather_stats[record.天气情况.strip()] += 1

    # 获取温度TOP10数据
    temp_high = WeatherData.query.order_by(WeatherData.温度.desc()).limit(10).all()
    temp_low = WeatherData.query.order_by(WeatherData.温度.asc()).limit(10).all()

    return {
        'weather_stats': dict(weather_stats),
        'temp_high': temp_high,
        'temp_low': temp_low}


# ... [保留原有的个人中心路由、历史分析路由和其他工具函数]
# ---------------------- 个人中心路由 ----------------------
@main_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    password_form = ChangePasswordForm()
    email_form = ChangeEmailForm()

    if password_form.validate_on_submit():
        if current_user.check_password(password_form.old_password.data):
            try:
                current_user.set_password(password_form.new_password.data)
                db.session.commit()
                flash('密码修改成功，请重新登录', 'success')
                return redirect(url_for('auth.logout'))
            except Exception as e:
                db.session.rollback()
                logger.error(f"密码修改失败: {str(e)}")
                flash(f'数据库错误: {str(e)}', 'danger')
        else:
            flash('原密码错误', 'danger')

    if email_form.validate_on_submit():
        if current_user.check_password(email_form.password.data):
            existing_user = User.query.filter_by(email=email_form.new_email.data).first()
            if existing_user:
                flash('该邮箱已被注册', 'danger')
            else:
                try:
                    current_user.email = email_form.new_email.data
                    current_user.last_email_update = datetime.utcnow()
                    db.session.commit()
                    flash('邮箱已成功更换', 'success')
                    return redirect(url_for('main.profile'))
                except Exception as e:
                    db.session.rollback()
                    logger.error(f"邮箱更新失败: {str(e)}")
                    flash('邮箱更新失败，请检查网络', 'danger')
        else:
            flash('密码验证失败', 'danger')

    search_history = UserSearchHistory.query.filter_by(
        user_id=current_user.id
    ).order_by(
        UserSearchHistory.search_time.desc()
    ).limit(10).all()

    return render_template(
        'user/profile.html',
        password_form=password_form,
        email_form=email_form,
        search_history=search_history
    )


@main_bp.route('/dashboard')
@login_required
def dashboard():
    try:
        # 所有城市最新一条温度记录（用于自动轮播图）
        subquery = db.session.query(
            WeatherData.城市,
            func.max(WeatherData.时间).label("最新时间")
        ).group_by(WeatherData.城市).subquery()

        latest_records = db.session.query(
            WeatherData.城市,
            WeatherData.温度
        ).join(
            subquery,
            (WeatherData.城市 == subquery.c.城市) & (WeatherData.时间 == subquery.c.最新时间)
        ).order_by(WeatherData.温度.desc()).all()

        city_labels = [r[0] for r in latest_records]
        city_values = [round(r[1], 1) for r in latest_records]

        # 天气类型分布图数据
        weather_dist = db.session.query(
            WeatherData.天气情况,
            func.count(WeatherData.天气情况)
        ).group_by(WeatherData.天气情况).all()

        weather_dist_json = json.dumps([
            {"name": k, "value": v} for k, v in weather_dist
        ], ensure_ascii=False)

        # 实时数据卡片（全局平均）
        avg_temp = db.session.query(func.avg(WeatherData.温度)).scalar()
        avg_humidity = db.session.query(func.avg(WeatherData.湿度)).scalar()
        avg_wind = db.session.query(func.avg(func.cast(WeatherData.风力等级, db.Float))).scalar()
        avg_visibility = db.session.query(func.avg(WeatherData.能见度)).scalar()

        # 昨日平均温度
        yesterday = datetime.now() - timedelta(days=1)
        yesterday_temp = db.session.query(func.avg(WeatherData.温度))\
            .filter(func.date(WeatherData.时间) == yesterday.date()).scalar()
        temp_change = round((avg_temp or 0) - (yesterday_temp or 0), 2)

        # 近24小时温度趋势
        trend_data = (
            db.session.query(
                func.date_format(WeatherData.时间, "%Y-%m-%d %H:00").label("小时"),
                func.avg(WeatherData.温度).label("平均温度")
            )
            .group_by("小时")
            .order_by("小时")
            .limit(24)
            .all()
        )
        temp_trend_hours = [row[0] for row in trend_data]
        temp_trend_values = [round(row[1], 1) for row in trend_data]

        # ✅ 使用 province_weather_map 表填充气泡图与地图数据
        province_records = db.session.query(
            ProvinceWeatherMap.province,
            ProvinceWeatherMap.temperature,
            ProvinceWeatherMap.humidity,
            ProvinceWeatherMap.wind,
            ProvinceWeatherMap.visibility
        ).all()

        province_weather_data = []
        bubble_chart_data = []

        for province, temp, humidity, wind, visibility in province_records:
            try:
                province_weather_data.append({
                    'name': province,
                    'value': round(temp or 0, 1),
                    'displayName': province + ('市' if '市' not in province else ''),
                    'extraData': {
                        'feelsLike': round(temp or 0, 1),
                        'humidity': int(humidity or 0),
                        'windSpeed': round(wind or 0, 1),
                        'windDir': '未知'
                    }
                })
                bubble_chart_data.append({
                    'name': province,
                    'value': [round(temp or 0, 1), int(humidity or 0), round(wind or 0, 1)]
                })
            except Exception as e:
                print(f"跳过异常记录: {e}")

        return render_template('dashboard.html',
            weather_dist=weather_dist,
            weather_dist_json=weather_dist_json,
            city_labels=city_labels,
            city_values=city_values,
            avg_temp=round(avg_temp or 0, 1),
            avg_humidity=round(avg_humidity or 0, 1),
            avg_wind=round(avg_wind or 0, 1),
            avg_visibility=round(avg_visibility or 0, 1),
            yesterday_temp=round(yesterday_temp or 0, 1),
            temp_change=temp_change,
            temp_trend_hours=temp_trend_hours,
            temp_trend_values=temp_trend_values,
            province_weather_json=json.dumps(province_weather_data, ensure_ascii=False),
            bubble_data_json=json.dumps(bubble_chart_data, ensure_ascii=False)
        )

    except Exception as e:
        return render_template('error.html', error=str(e)), 500

API_URL = '#'
API_KEY = '#'
def get_weather(city):
    params = {
        'key': API_KEY,
        'city': city
    }
    try:
        response = requests.get(API_URL, params=params)
        if response.status_code == 200:
            data = response.json()
            if data.get('error_code') == 0:
                return data
        return None
    except:
        return None
@main_bp.route('/api/region_data')
@login_required
def get_region_data():
    """获取区域分布数据的API"""
    try:
        # 硬编码的模拟区域数据
        region_data = {
            '华北地区': 25,
            '东北地区': 18,
            '华东地区': 30,
            '华中地区': 28,
            '华南地区': 32,
            '西南地区': 24,
            '西北地区': 20
        }
        return jsonify(region_data)
    except Exception as e:
        return jsonify({'error': str(e)})


API_URL = ''
API_KEY = ''


def get_weather(city):
    # 使用模拟数据代替实际API调用
    print(f"获取天气数据，城市: {city}")

    # 生成模拟数据
    mock_data = {
        "reason": "查询成功!",
        "result": {
            "city": city,
            "realtime": {
                "temperature": "22",
                "humidity": "65",
                "info": "晴",
                "direct": "东南风",
                "power": "3级",
                "aqi": "58"
            },
            "future": [
                {
                    "date": "2025-04-19",
                    "temperature": "16/25℃",
                    "weather": "晴",
                    "wid": {"day": "晴", "night": "晴"},
                    "direct": "东南风"
                },
                {
                    "date": "2025-04-20",
                    "temperature": "18/27℃",
                    "weather": "多云",
                    "wid": {"day": "多云", "night": "阴"},
                    "direct": "东风"
                },
                {
                    "date": "2025-04-21",
                    "temperature": "17/26℃",
                    "weather": "小雨",
                    "wid": {"day": "小雨", "night": "小雨"},
                    "direct": "东北风"
                },
                {
                    "date": "2025-04-22",
                    "temperature": "15/24℃",
                    "weather": "阴",
                    "wid": {"day": "阴", "night": "多云"},
                    "direct": "北风"
                },
                {
                    "date": "2025-04-23",
                    "temperature": "16/25℃",
                    "weather": "晴",
                    "wid": {"day": "晴", "night": "晴"},
                    "direct": "东南风"
                }
            ]
        },
        "error_code": 0
    }

    print(f"生成模拟天气数据成功")
    return mock_data


@main_bp.route('/forecast', methods=['GET', 'POST'])
@login_required
def forecast():
    """天气预报查询功能，支持登录和非登录用户使用。登录用户的查询历史将被记录。"""
    weather_data = None
    if request.method == 'POST':
        city = request.form.get('city')
        if city:
            # 记录用户查询历史
            if current_user.is_authenticated:
                search_history = UserSearchHistory(user_id=current_user.id, search_content=city)
                db.session.add(search_history)
                db.session.commit()

            # 获取天气数据
            weather_data = get_weather(city)

            # 如果没有数据，显示错误消息
            if not weather_data:
                flash(f'未找到{city}的天气数据', 'warning')

    # 如果是首次访问且没有指定城市，默认显示北京天气
    if weather_data is None and request.method == 'GET':
        default_city = '北京'
        weather_data = get_weather(default_city)

    return render_template('forecast.html', weather_data=weather_data)


try:
    # 使用绝对路径加载文件，并指定编码
    import os

    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    csv_path = os.path.join(os.path.dirname(base_dir), 'city_data.csv')
    df = pd.read_csv(csv_path, encoding='utf-8')
    print(f"成功加载城市数据，共{len(df)}条记录")
except Exception as e:
    print(f"错误: 加载 city_data.csv 文件失败: {str(e)}")
    # 创建一个简单的模拟数据集
    df = pd.DataFrame({
        'areacode': ['101010100', '101020100', '101280101', '101280601'],
        'city': ['北京', '上海', '广州', '深圳'],
        'pinyin': ['beijing', 'shanghai', 'guangzhou', 'shenzhen']
    })


@main_bp.route('/search', methods=['GET'])
@login_required
def search():
    # 如果没有查询参数，直接渲染模板
    if not request.args.get('city'):
        return render_template('search.html')

    # 直接生成模拟数据，不依赖城市匹配
    city = request.args.get('city')
    print(f"收到查询请求，城市: {city}")

    # 使用确定的数据
    areacode = "101010100"  # 北京的区域编码
    matched_city = city  # 直接使用用户输入的城市名称

    # 使用最简单的模拟数据
    mock_response = {
        "status": 0,
        "result": {
            "alerts": [
                {
                    "title": f"{matched_city}黄色大雨预警",
                    "type": "大雨",
                    "level": "黄色",
                    "public_time": "2025-04-19 12:00:00",
                    "effective": "2025-04-19 12:00:00",
                    "expires": "2025-04-20 12:00:00",
                    "geocode": areacode
                },
                {
                    "title": f"{matched_city}蓝色大风预警",
                    "type": "大风",
                    "level": "蓝色",
                    "public_time": "2025-04-19 14:00:00",
                    "effective": "2025-04-19 14:00:00",
                    "expires": "2025-04-20 14:00:00",
                    "geocode": areacode
                }
            ]
        }
    }

    print(f"生成模拟数据成功: {mock_response}")
    return jsonify(mock_response)



# ---------------------- 历史分析路由 ----------------------
@main_bp.route('/history', methods=['GET', 'POST'])
@login_required
def history_analysis():
    form = HistoryAnalysisForm()
    charts = {}

    if form.validate_on_submit():
        city = form.city.data
        year = form.year.data
        time_grain = form.time_grain.data

        # 查询历史数据
        query = WeatherHistory.query.filter_by(城市=city)
        if time_grain == 'month':
            month = form.month.data
            query = query.filter(WeatherHistory.日期.like(f"{year}-{month}%"))
        else:
            query = query.filter(WeatherHistory.日期.like(f"{year}%"))

        records = query.all()

        if not records:
            flash("未找到相关数据", "warning")
            return redirect(url_for('main.history_analysis'))

        # 生成图表（确保调用 generate_history_temp_high_chart）
        charts = {
            'temp_high': generate_history_temp_high_chart(records).render_embed(),
            'temp_low': generate_history_temp_low_chart(records).render_embed(),
            'weather_pie': generate_weather_pie_chart(records).render_embed(),
            'wind_ring': generate_wind_ring_chart(records).render_embed()
        }

    return render_template('history_analysis.html', form=form, charts=charts)


# ---------------------- 工具函数 ----------------------
def generate_temp_chart(dates, data, title, color):
    return (
        Line(init_opts=opts.InitOpts(width="100%", height="100%"))
        .add_xaxis(dates)
        .add_yaxis(
            series_name=title,
            y_axis=data,
            is_smooth=True,
            color=color,
            label_opts=opts.LabelOpts(is_show=False)
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title=title),
            toolbox_opts=opts.ToolboxOpts(is_show=True),
            datazoom_opts=[opts.DataZoomOpts(range_start=0, range_end=100)],
            yaxis_opts=opts.AxisOpts(name="温度(℃)")
        )
    )


def process_wind_data(records):
    wind_directions = Counter()
    for r in records:
        if '级' in r.风向:
            direction = re.sub(r'\d+级', '', r.风向)
            wind_directions[direction] += 1
    return {
        'directions': wind_directions,
        'top10': wind_directions.most_common(10)
    }


def generate_pie_chart(data, title):
    return (
        Pie()
        .add(
            series_name=title,
            data_pair=[list(item) for item in data.items()],
            radius=["30%", "60%"]
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title=title),
            legend_opts=opts.LegendOpts(
                orient="vertical",
                pos_top="15%",
                pos_left="75%"
            )
        )
        .set_series_opts(
            label_opts=opts.LabelOpts(
                formatter="{b}: {d}%",
                font_size=12
            )
        )
    )


def generate_top10_chart(dates, high_records, low_records):
    return (
        Bar()
        .add_xaxis([r.日期 for r in high_records])
        .add_yaxis("最高温度 Top10", [r.最高温度 for r in high_records], color="#c23531")
        .add_yaxis("最低温度 Top10", [r.最低温度 for r in low_records], color="#2f4554")
        .set_global_opts(
            title_opts=opts.TitleOpts(title="全年极端温度 Top10"),
            toolbox_opts=opts.ToolboxOpts(is_show=True),
            datazoom_opts=[opts.DataZoomOpts(type_="inside")],
            yaxis_opts=opts.AxisOpts(name="温度(℃)"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )


def generate_temp_combined_chart(high_records, low_records):
    """生成温度对比柱状图"""
    cities_high = [f"{r.城市} ({r.温度}℃)" for r in high_records]
    values_high = [r.温度 for r in high_records]

    cities_low = [f"{r.城市} ({r.温度}℃)" for r in low_records]
    values_low = [r.温度 for r in low_records]

    return (
        Bar(init_opts=opts.InitOpts(width="100%", height="500px"))
        .add_xaxis(cities_high)
        .add_yaxis("最高温度", values_high, color="#c23531")
        .add_yaxis("最低温度", values_low[::-1], color="#2f4554")  # 反转顺序对齐
        .set_global_opts(
            title_opts=opts.TitleOpts(title="实时温度TOP10对比"),
            toolbox_opts=opts.ToolboxOpts(is_show=True),
            datazoom_opts=[opts.DataZoomOpts(type_="inside")]
        )
    )
