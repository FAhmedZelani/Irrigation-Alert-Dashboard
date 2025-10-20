// Correct WebSocket reference
const wsScheme = window.location.protocol === "https:" ? "wss" : "ws";
const socket = new WebSocket(`${wsScheme}://${window.location.host}/ws/alerts/`);

let soilChart, waterChart;

// --- Determine color based on state ---
function getColor(state) {
    switch (state) {
        case "critical": return "red";
        case "warning": return "orange";
        default: return "green";
    }
}

// --- Chart updater with dynamic line colors ---
function updateCharts(labels, soilData, waterData, soilState, waterState) {
    const soilCtx = document.getElementById("soilChart").getContext("2d");
    const waterCtx = document.getElementById("waterChart").getContext("2d");

    const soilColor = getColor(soilState);
    const waterColor = getColor(waterState);

    if (!soilChart) {
        soilChart = new Chart(soilCtx, {
            type: "line",
            data: {
                labels: labels,
                datasets: [{
                    label: "Soil Moisture",
                    data: soilData,
                    borderColor: soilColor,
                    fill: false,
                    tension: 0.3
                }]
            },
            options: { animation: false }
        });
    } else {
        soilChart.data.labels = labels;
        soilChart.data.datasets[0].data = soilData;
        soilChart.data.datasets[0].borderColor = soilColor;
        soilChart.update();
    }   

    if (!waterChart) {
        waterChart = new Chart(waterCtx, {
            type: "line",
            data: {
                labels: labels,
                datasets: [{
                    label: "Water Level",
                    data: waterData,
                    borderColor: waterColor,
                    fill: false,
                    tension: 0.3
                }]
            },
            options: { animation: false }
        });
    } else {
        waterChart.data.labels = labels;
        waterChart.data.datasets[0].data = waterData;
        waterChart.data.datasets[0].borderColor = waterColor;
        waterChart.update();
    }
}

// --- Update card state ---
function setState(cardEl, stateEl, state) {
    cardEl.classList.remove("ok", "warning", "critical");
    cardEl.classList.add(state);
    stateEl.textContent = state.toUpperCase();
}

// --- Handle WebSocket messages ---
socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (!data.ok) return;

    const labels = data.timestamps || [];
    const soilData = (data.soil_moisture || []).map(v => v ?? null);
    const waterData = (data.water_level || []).map(v => v ?? null);

    // Latest values
    document.getElementById("soil-latest").textContent = data.latest?.soil ?? "--";
    document.getElementById("water-latest").textContent = data.latest?.water ?? "--";

    // Update state cards
    setState(document.getElementById("soil-card"), document.getElementById("soil-state"), data.soil_state || "ok");
    setState(document.getElementById("water-card"), document.getElementById("water-state"), data.water_state || "ok");

    // Update charts with dynamic colors
    updateCharts(labels, soilData, waterData, data.soil_state, data.water_state);
};

// --- WebSocket status logging ---
socket.onopen = () => console.log("✅ WebSocket connected");
socket.onclose = () => console.log("❌ WebSocket disconnected");
socket.onerror = (e) => console.error("⚠️ WebSocket error", e);
