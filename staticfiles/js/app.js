const wsScheme = location.protocol === "https:" ? "wss" : "ws";
const socket = new WebSocket(`${wsScheme}://${location.host}/ws/alerts/`);

let soilChart, waterChart;

function ensureCharts(labels, soilData, waterData) {
  const soilCtx = document.getElementById('soilChart').getContext('2d');
  const waterCtx = document.getElementById('waterChart').getContext('2d');

  if (!soilChart) {
    soilChart = new Chart(soilCtx, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [{ label: 'Soil Moisture (raw)', data: soilData, borderColor: 'green', fill: false, tension: 0.2 }]
      },
      options: { animation: false, scales: { x: { ticks: { maxRotation: 0, autoSkip: true } } } }
    });
  } else {
    soilChart.data.labels = labels;
    soilChart.data.datasets[0].data = soilData;
    soilChart.update();
  }

  if (!waterChart) {
    waterChart = new Chart(waterCtx, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [{ label: 'Water Level (raw)', data: waterData, borderColor: 'blue', fill: false, tension: 0.2 }]
      },
      options: { animation: false, scales: { x: { ticks: { maxRotation: 0, autoSkip: true } } } }
    });
  } else {
    waterChart.data.labels = labels;
    waterChart.data.datasets[0].data = waterData;
    waterChart.update();
  }
}

function setState(elCard, elText, state) {
  elCard.classList.remove("ok", "warning", "critical");
  elCard.classList.add(state);
  elText.textContent = state.toUpperCase();
}

socket.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (!data.ok) return;

  const labels = data.timestamps || [];
  const soil = data.soil_moisture || [];
  const water = data.water_level || [];

  // Update latest values and states
  const soilLatest = data.latest?.soil ?? "--";
  const waterLatest = data.latest?.water ?? "--";
  document.getElementById("soil-latest").textContent = soilLatest;
  document.getElementById("water-latest").textContent = waterLatest;

  setState(
    document.getElementById("soil-card"),
    document.getElementById("soil-state"),
    data.soil_state || "ok"
  );
  setState(
    document.getElementById("water-card"),
    document.getElementById("water-state"),
    data.water_state || "ok"
  );

  ensureCharts(labels, soil, water);
};

socket.onopen = () => console.log("WebSocket connected");
socket.onclose = () => console.log("WebSocket disconnected");
socket.onerror = (e) => console.error("WebSocket error", e);
