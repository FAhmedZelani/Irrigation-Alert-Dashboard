# alerts/consumers.py
import json
import asyncio
import ssl
import aiohttp
from channels.generic.websocket import AsyncWebsocketConsumer

# ThingSpeak configuration
THINGSPEAK_CHANNEL_ID = "2944254"
THINGSPEAK_API_KEY = "XCI3MZ4A2TRHQJC3"
THINGSPEAK_URL = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json?api_key={THINGSPEAK_API_KEY}&results=10"

class AlertsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.running = True
        self.task = asyncio.create_task(self.send_alerts())

        # initialize lists
        self.timestamps = []
        self.soil_data = []
        self.water_data = []

    async def disconnect(self, close_code):
        self.running = False
        if hasattr(self, "task"):
            self.task.cancel()

    async def send_alerts(self):
        soil_warn, soil_crit = 2000, 2900
        water_warn, water_crit = 2000, 1000
        counter = 0

        while self.running:
            feeds = await self.fetch_thingspeak_data()

            if feeds:
                soil = float(feeds[-1]["field1"]) if feeds[-1]["field1"] else None
                water = float(feeds[-1]["field2"]) if feeds[-1]["field2"] else None
                new_data = True
            else:
                soil, water = None, None
                new_data = False

            # update history only if new data
            if new_data:
                counter += 1
                self.timestamps.append(counter)
                self.soil_data.append(soil)
                self.water_data.append(water)

                # keep only last 20 points
                self.timestamps = self.timestamps[-20:]
                self.soil_data = self.soil_data[-20:]
                self.water_data = self.water_data[-20:]

            # Threshold states
            if soil is None or soil < soil_warn:
                soil_state = "ok"
            elif soil_warn <= soil < soil_crit:
                soil_state = "warning"
            else:
                soil_state = "critical"

            if water is None or water > water_warn:
                water_state = "ok"
            elif water_crit < water <= water_warn:
                water_state = "warning"
            else:
                water_state = "critical"

            # ML prediction (use 0 if no new data)
            ml_prediction = await self.fetch_ml_prediction(soil or 0, water or 0)

            data = {
                "timestamps": self.timestamps,
                "soil_moisture": self.soil_data,
                "water_level": self.water_data,
                "soil_state": soil_state,
                "water_state": water_state,
                "ml_prediction": ml_prediction,
                "new_data": new_data
            }

            try:
                await self.send(text_data=json.dumps(data))
            except:
                break

            await asyncio.sleep(5)
