
from datetime import date, timedelta

from app.integrations.weather_client import (
    get_city_coordinates,
    get_weather_data
)


WEATHER_CODES = {
    0: "晴",
    1: "大部晴朗",
    2: "多云",
    3: "阴",
    45: "有雾",
    48: "雾凇",
    51: "小毛毛雨",
    53: "中等毛毛雨",
    55: "大毛毛雨",
    56: "冻毛毛雨",
    57: "强冻毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    66: "冻雨",
    67: "强冻雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    77: "雪粒",
    80: "小阵雨",
    81: "中阵雨",
    82: "强阵雨",
    85: "小阵雪",
    86: "强阵雪",
    95: "雷雨",
    96: "雷雨伴有小冰雹",
    99: "雷雨伴有大冰雹"
}


def get_weather(city: str, date_type: str = "today") -> dict:
    """查询指定城市今天、明天或指定日期的天气。"""

    if not city or not city.strip():
        raise ValueError("城市名称不能为空")

    if date_type in ("today", "今天"):
        offset = 0
    elif date_type in ("tomorrow", "明天"):
        offset = 1
    else:
        offset = None

    location = get_city_coordinates(city)
    data = get_weather_data(
        location["latitude"],
        location["longitude"]
    )

    current = data["current"]
    daily = data["daily"]

    if offset is not None:
        target_date = (
            date.fromisoformat(current["time"][:10])
            + timedelta(days=offset)
        )
    else:
        try:
            target_date = date.fromisoformat(date_type)
        except ValueError as e:
            raise ValueError(
                "日期格式错误，请使用 today、tomorrow 或 YYYY-MM-DD"
            ) from e

    target_date_str = target_date.isoformat()

    try:
        index = daily["time"].index(target_date_str)
    except ValueError as e:
        raise ValueError(
            f"天气预报中没有 {target_date_str} 的数据"
        ) from e

    weather_code = daily["weather_code"][index]

    result = {
        "city": location["name"],
        "country": location["country"],
        "date": target_date_str,
        "weather": WEATHER_CODES.get(weather_code, "未知天气"),
        "temp_max": daily["temperature_2m_max"][index],
        "temp_min": daily["temperature_2m_min"][index],
        "precipitation_probability": (
            daily["precipitation_probability_max"][index]
        ),
        "precipitation_sum": daily["precipitation_sum"][index],
        "wind_speed": daily["wind_speed_10m_max"][index],
        "temperature_unit": "℃",
        "wind_speed_unit": "km/h"
    }

    if offset == 0:
        result.update({
            "current_temperature": current["temperature_2m"],
            "feels_like": current["apparent_temperature"],
            "humidity": current["relative_humidity_2m"]
        })

    return result
