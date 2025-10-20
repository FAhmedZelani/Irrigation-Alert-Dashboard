
        let soilMoistureChart, waterLevelChart;

        // Thresholds
        const SOIL_MOISTURE_WARN = 2500;
        const SOIL_MOISTURE_CRIT = 2900;
        const WATER_LEVEL_WARN = 1800;
        const WATER_LEVEL_CRIT = 1000;

        // Initial chart setup
        function initCharts(timestamps, soilData, waterData) {
            const ctx1 = document.getElementById('soilMoistureChart').getContext('2d');
            const ctx2 = document.getElementById('waterLevelChart').getContext('2d');

            soilMoistureChart = new Chart(ctx1, {
                type: 'line',
                data: {
                    labels: timestamps,
                    datasets: [{
                        label: 'Soil Moisture (raw)',
                        data: soilData,
                        borderColor: 'green',
                        fill: false
                    }]
                }
            });

            waterLevelChart = new Chart(ctx2, {
                type: 'line',
                data: {
                    labels: timestamps,
                    datasets: [{
                        label: 'Water Level (raw)',
                        data: waterData,
                        borderColor: 'blue',
                        fill: false
                    }]
                }
            });
        }

        // Update alert boxes
        function updateAlerts(latestSoil, latestWater) {
            const soilAlert = document.getElementById("soil-alert");
            const waterAlert = document.getElementById("water-alert");

            // Soil moisture
            if (latestSoil === null) {
                soilAlert.textContent = "Soil Moisture: --";
                soilAlert.className = "alert-box";
            } else if (latestSoil >= SOIL_MOISTURE_CRIT) {
                soilAlert.textContent = `Soil Moisture: ${latestSoil} 🚨 CRITICAL`;
                soilAlert.className = "alert-box crit";
            } else if (SOIL_MOISTURE_WARN <= latestSoil < SOIL_MOISTURE_CRIT) {
                soilAlert.textContent = `Soil Moisture: ${latestSoil}⚠️ WARNING`;
                soilAlert.className = "alert-box warn";
            } else {
                soilAlert.textContent = `Soil Moisture: ${latestSoil} ✅ OK`;
                soilAlert.className = "alert-box ok";
            }

            // Water level
            if (latestWater === null) {
                waterAlert.textContent = "Water Level: --";
                waterAlert.className = "alert-box";
            } else if (latestWater <= WATER_LEVEL_CRIT) {
                waterAlert.textContent = `Water Level: ${latestWater} 🚨 CRITICAL`;
                waterAlert.className = "alert-box crit";
            } else if (lwater_crit < latestWater <= water_warn) {
                waterAlert.textContent = `Water Level: ${latestWater}  ⚠️ WARNING`;
                waterAlert.className = "alert-box warn";
            } else {
                waterAlert.textContent = `Water Level: ${latestWater}  ✅ OK`;
                waterAlert.className = "alert-box ok";
            }
        }

        // Fetch data from Django API
        function updateCharts() {
            fetch("/api/data/")
                .then(response => response.json())
                .then(data => {
                    const latestSoil = data.soil_moisture.length ? data.soil_moisture[data.soil_moisture.length - 1] : null;
                    const latestWater = data.water_level.length ? data.water_level[data.water_level.length - 1] : null;

                    updateAlerts(latestSoil, latestWater);

                    if (!soilMoistureChart || !waterLevelChart) {
                        initCharts(data.timestamps, data.soil_moisture, data.water_level);
                    } else {
                        soilMoistureChart.data.labels = data.timestamps;
                        soilMoistureChart.data.datasets[0].data = data.soil_moisture;
                        soilMoistureChart.update();

                        waterLevelChart.data.labels = data.timestamps;
                        waterLevelChart.data.datasets[0].data = data.water_level;
                        waterLevelChart.update();
                    }
                })
                .catch(err => console.error(err));
        }

        // Update every 15 seconds
        setInterval(updateCharts, 15000);

        // Initial fetch
        updateCharts();
