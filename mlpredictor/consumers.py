# mlpredictor/consumers.py
import json
import asyncio
import ssl
import aiohttp
from channels.generic.websocket import AsyncWebsocketConsumer
from .ml_model import predict_irrigation  # ✅ use local model (no 404s)

THINGSPEAK_CHANNEL_ID = "2944254"
THINGSPEAK_API_KEY = "XCI3MZ4A2TRHQJC3"
# always pull the last 20 points
THINGSPEAK_URL = (
    f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json"
    f"?api_key={THINGSPEAK_API_KEY}&results=20"
)


class PredictorConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.running = True
        self.task = asyncio.create_task(self.stream_loop())

    async def disconnect(self, close_code):
        self.running = False
        if hasattr(self, "task"):
            self.task.cancel()

    async def fetch_thingspeak_last20(self):
        ssl_ctx = ssl.create_default_context()
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(THINGSPEAK_URL, ssl=ssl_ctx) as resp:
                    data = await resp.json()
                    return data.get("feeds", []) or []
        except ssl.SSLError:
            # fallback: disable verification (dev only)
            insecure = ssl.create_default_context()
            insecure.check_hostname = False
            insecure.verify_mode = ssl.CERT_NONE
            async with aiohttp.ClientSession() as session:
                async with session.get(THINGSPEAK_URL, ssl=insecure) as resp:
                    data = await resp.json()
                    return data.get("feeds", []) or []

    async def stream_loop(self):
        # thresholds
        soil_warn, soil_crit = 2000, 2900
        water_warn, water_crit = 1400, 1000

        while self.running:
            feeds = await self.fetch_thingspeak_last20()

            # Build arrays from the last 20
            timestamps, soil_arr, water_arr = [], [], []
            if feeds:
                # ThingSpeak returns ascending by time when using results=…
                for i, f in enumerate(feeds, start=1):
                    s = f.get("field1")
                    w = f.get("field2")
                    soil_arr.append(float(s) if s not in (None, "") else None)
                    water_arr.append(float(w) if w not in (None, "") else None)
                    timestamps.append(i)

                latest_soil = soil_arr[-1] if soil_arr else None
                latest_water = water_arr[-1] if water_arr else None
            else:
                latest_soil = None
                latest_water = None

            # Threshold states — soil: higher = drier
            if latest_soil is None:
                soil_state = "unknown"
            elif latest_soil < soil_warn:
                soil_state = "ok"
            elif soil_warn <= latest_soil < soil_crit:
                soil_state = "warning"
            else:
                soil_state = "critical"

            # Threshold states — water: higher = better
            if latest_water is None:
                water_state = "unknown"
            elif latest_water > water_warn:
                water_state = "ok"
            elif water_crit < latest_water <= water_warn:
                water_state = "warning"
            else:
                water_state = "critical"

            # ML prediction (use 0 when None so the model still returns something)
            ml_pred = predict_irrigation(
                latest_soil if latest_soil is not None else 0,
                latest_water if latest_water is not None else 0,
            )
            # if model missing, we send None
            ml_pred = None if ml_pred is None else int(ml_pred)

            payload = {
                "timestamps": timestamps,  # not used in UI, but sent
                "soil_moisture": soil_arr,  # not used in UI, but sent
                "water_level": water_arr,  # not used in UI, but sent
                "soil": latest_soil,
                "water": latest_water,
                "soil_state": soil_state,
                "water_state": water_state,
                "ml_prediction": ml_pred,  # 1 or 0 (or null if model not loaded)
            }

            try:
                await self.send(text_data=json.dumps(payload))
            except Exception:
                break

            await asyncio.sleep(5)
