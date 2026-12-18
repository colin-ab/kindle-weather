#!/usr/bin/env python3
"""Fetch a forecast from Open-Meteo and draw a 600x800 greyscale PNG for a Kindle Touch."""
import json
import sys
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

# ---- Edit these ----
PLACE = "Thatcham"
LAT, LON = 51.401378, -1.253866
TZ = "Europe/London"
# --------------------
W, H = 600, 800

WMO = {
    0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Freezing fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    56: "Freezing drizzle", 57: "Freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Freezing rain", 67: "Freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Showers", 82: "Heavy showers",
    85: "Snow showers", 86: "Snow showers",
    95: "Thunderstorm", 96: "Thunder, hail", 99: "Thunder, hail",
}

URL = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={LAT}&longitude={LON}"
    "&current=temperature_2m,apparent_temperature,weather_code,"
    "wind_speed_10m,wind_direction_10m,relative_humidity_2m"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min,"
    "precipitation_probability_max,sunrise,sunset"
    f"&timezone={TZ.replace('/', '%2F')}&wind_speed_unit=mph&forecast_days=5"
)

DEMO = {
    "current": {"temperature_2m": 6.4, "apparent_temperature": 3.1, "weather_code": 61,
                "wind_speed_10m": 14.2, "wind_direction_10m": 225, "relative_humidity_2m": 88},
    "daily": {
        "time": ["2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21", "2026-12-22"],
        "weather_code": [61, 3, 80, 2, 0],
        "temperature_2m_max": [8.1, 9.0, 7.2, 5.5, 4.0],
        "temperature_2m_min": [4.2, 5.1, 3.0, 0.8, -1.2],
        "precipitation_probability_max": [80, 30, 65, 10, 5],
        "sunrise": ["2026-12-18T08:01"] * 5,
        "sunset": ["2026-12-18T15:52"] * 5,
    },
}


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/", ""):
        try:
            return ImageFont.truetype(base + name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def compass(deg):
    pts = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return pts[round(deg / 45) % 8]


def render(data):
    cur, day = data["current"], data["daily"]
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    now = datetime.now(ZoneInfo(TZ))

    d.text((W // 2, 28), PLACE, font=font(34, True), fill=0, anchor="ma")
    d.text((W // 2, 76), now.strftime("%A %-d %B"), font=font(26), fill=60, anchor="ma")
    d.text((W // 2, 120), f"{round(cur['temperature_2m'])}°", font=font(170, True), fill=0, anchor="ma")
    d.text((W // 2, 320), WMO.get(cur["weather_code"], "Unknown"), font=font(40), fill=0, anchor="ma")
    d.text((W // 2, 372), f"Feels like {round(cur['apparent_temperature'])}°", font=font(26), fill=60, anchor="ma")
    d.line((30, 420, W - 30, 420), fill=0, width=2)

    stats = [
        (f"{day['precipitation_probability_max'][0]}%", "Rain today"),
        (f"{round(cur['wind_speed_10m'])} mph {compass(cur['wind_direction_10m'])}", "Wind"),
        (f"{round(cur['relative_humidity_2m'])}%", "Humidity"),
    ]
    for i, (value, label) in enumerate(stats):
        x = 100 + i * 200
        d.text((x, 436), value, font=font(30, True), fill=0, anchor="ma")
        d.text((x, 478), label, font=font(22), fill=90, anchor="ma")

    d.text((W // 2, 524), f"Sunrise {day['sunrise'][0][11:16]}    Sunset {day['sunset'][0][11:16]}",
           font=font(24), fill=60, anchor="ma")
    d.line((30, 566, W - 30, 566), fill=0, width=2)

    for i in range(1, 5):
        y = 578 + (i - 1) * 46
        name = datetime.strptime(day["time"][i], "%Y-%m-%d").strftime("%a")
        d.text((30, y), name, font=font(28, True), fill=0, anchor="la")
        d.text((120, y + 2), WMO.get(day["weather_code"][i], ""), font=font(24), fill=0, anchor="la")
        d.text((470, y), f"{round(day['temperature_2m_max'][i])}° / {round(day['temperature_2m_min'][i])}°",
               font=font(28), fill=0, anchor="ra")
        d.text((570, y + 2), f"{day['precipitation_probability_max'][i]}%", font=font(24), fill=90, anchor="ra")

    d.text((W // 2, 772), f"Updated {now.strftime('%H:%M')}", font=font(16), fill=110, anchor="ma")
    return img


def main():
    if "--demo" in sys.argv:
        data = DEMO
    else:
        with urllib.request.urlopen(URL, timeout=30) as r:
            data = json.load(r)
    render(data).save("weather.png", optimize=True)
    print("wrote weather.png")


if __name__ == "__main__":
    main()
