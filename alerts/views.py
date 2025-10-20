import requests
from django.shortcuts import render
from django.conf import settings
from django.http import JsonResponse


# Replace with your ThingSpeak Channel details
THINGSPEAK_CHANNEL_ID = "2944254"
THINGSPEAK_API_KEY = "XCI3MZ4A2TRHQJC3"
THINGSPEAK_URL = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json?api_key={THINGSPEAK_API_KEY}&results=10"



def alerts_dashboard(request):
    return render(request, "alerts/alerts.html")


def api_data(request):
    try:
        response = requests.get(THINGSPEAK_URL)
        data = response.json()
        feeds = data.get("feeds", [])

        timestamps = [feed["created_at"] for feed in feeds]
        soil_moisture = [float(feed["field1"]) if feed["field1"] else None for feed in feeds]
        water_level = [float(feed["field2"]) if feed["field2"] else None for feed in feeds]

    except Exception:
        timestamps, soil_moisture, water_level = [], [], []

    return JsonResponse({
        "timestamps": timestamps,
        "soil_moisture": soil_moisture,
        "water_level": water_level,
    })

