const wsScheme = window.location.protocol === "https:" ? "wss" : "ws";
const socket = new WebSocket(wsScheme + "://" + window.location.host + "/ws/mlpredictor/");

const soilLatest = document.getElementById("soil-latest");
const waterLatest = document.getElementById("water-latest");
const mlPrediction = document.getElementById("ml-prediction");
const soilState = document.getElementById("soil-state");
const waterState = document.getElementById("water-state");

const soilCard = document.getElementById("soil-card");
const waterCard = document.getElementById("water-card");
const mlCard = document.getElementById("ml-card");

let timestamps = [];
let soilData = [];
let waterData = [];

socket.onmessage = function(event) {
    const data = JSON.parse(event.data);

    // Keep last 20 points
    timestamps = (timestamps.concat(data.timestamps)).slice(-20);
    soilData = (soilData.concat(data.soil_moisture)).slice(-20);
    waterData = (waterData.concat(data.water_level)).slice(-20);

    // Update latest readings
    soilLatest.textContent = data.soil ?? "--";
    waterLatest.textContent = data.water ?? "--";
    mlPrediction.textContent = data.ml_prediction ?? "--";
    soilState.textContent = data.soil_state ?? "--";
    waterState.textContent = data.water_state ?? "--";

    // ✅ Update card colors dynamically
    soilCard.className = "card " + (data.soil_state || "");
    waterCard.className = "card " + (data.water_state || "");

    // ✅ ML prediction coloring
    if (data.ml_prediction === 1) {
        mlCard.className = "card ml-need";   // irrigation needed
        mlPrediction.textContent = "Irrigation Needed";
    } else if (data.ml_prediction === 0) {
        mlCard.className = "card ml-ok";     // no irrigation
        mlPrediction.textContent = "No Irrigation";
    } else {
        mlCard.className = "card";           // neutral fallback
        mlPrediction.textContent = "--";
    }
};

socket.onerror = function(event) {
    console.error("WebSocket error:", event);
};
