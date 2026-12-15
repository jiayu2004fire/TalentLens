
import requests


# Open-Meteo API 地址
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# 请求超时时间
TIMEOUT = 10


def get_city_coordinates(city: str) -> dict:
    """
    根据城市名称获取经纬度及城市信息。
    """

    if not city or not city.strip():
        raise ValueError("城市名称不能为空")

    params = {
        "name": city.strip(),
        "count": 5,
        "language": "zh",
        "format": "json"
    }

    try:
        response = requests.get(
            GEOCODING_URL,
            params=params,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as e:
        raise RuntimeError(f"城市查询请求失败：{e}") from e

    results = data.get("results", [])

    if not results:
        raise ValueError(f"未找到城市：{city}")

    # 暂时采用第一个匹配结果
    location = results[0]

    return {
        "name": location["name"],
        "country": location.get("country", ""),
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "timezone": location.get("timezone", "auto")
    }


def get_weather_data(
    latitude: float,
    longitude: float
) -> dict:
    """
    根据经纬度获取当前天气和未来天气预报。
    """

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "precipitation_probability_max,"
            "wind_speed_10m_max"
        ),
        "forecast_days": 7,
        "timezone": "auto",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh"
    }

    try:
        response = requests.get(
            WEATHER_URL,
            params=params,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as e:
        raise RuntimeError(f"天气查询请求失败：{e}") from e

    if "daily" not in data or "current" not in data:
        raise RuntimeError("天气 API 返回的数据不完整")

    return data
