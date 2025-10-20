import requests
from django.shortcuts import render
from django.conf import settings
from django.http import JsonResponse


# Replace with your ThingSpeak Channel details
THINGSPEAK_CHANNEL_ID = "2944254"
THINGSPEAK_API_KEY = "XCI3MZ4A2TRHQJC3"
THINGSPEAK_URL = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json?api_key={THINGSPEAK_API_KEY}&results=10"

def dashboard(request):
    try:
        response = requests.get(THINGSPEAK_URL)
        data = response.json()
        feeds = data.get("feeds", [])

        soil_moisture = [float(feed["field1"]) if feed["field1"] else None for feed in feeds]
        water_level = [float(feed["field2"]) if feed["field2"] else None for feed in feeds]
        timestamps = [feed["created_at"] for feed in feeds]

    except Exception as e:  
        soil_moisture, water_level, timestamps = [], [], []

    context = {
        "soil_moisture": soil_moisture,
        "water_level": water_level,
        "timestamps": timestamps,
    }
    return render(request, "monitoring/dashboard.html", context)


def api_data(request):
    try:
        response = requests.get(THINGSPEAK_URL)
        data = response.json()
        feeds = data.get("feeds", [])

        timestamps = [feed["created_at"] for feed in feeds]
        soil_moisture = [float(feed["field1"]) if feed["field1"] else None for feed in feeds]
        water_level = [float(feed["field2"]) if feed["field2"] else None for feed in feeds]

        # ✅ Get latest values (last entry in list)
        latest_soil = soil_moisture[-1] if soil_moisture else None
        latest_water = water_level[-1] if water_level else None

        # ✅ Thresholds
        soil_state = "ok"
        water_state = "ok"

        if latest_soil is not None:
            if latest_soil < 30:
                soil_state = "critical"
            elif latest_soil < 40:
                soil_state = "warning"

        if latest_water is not None:
            if latest_water < 10:
                water_state = "critical"
            elif latest_water < 20:
                water_state = "warning"

    except Exception:
        timestamps, soil_moisture, water_level = [], [], []
        latest_soil, latest_water, soil_state, water_state = None, None, "ok", "ok"

    return JsonResponse({
        "timestamps": timestamps,
        "soil_moisture": soil_moisture,
        "water_level": water_level,
        "latest": {"soil": latest_soil, "water": latest_water},
        "soil_state": soil_state,
        "water_state": water_state,
    })

