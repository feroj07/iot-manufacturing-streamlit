# Smart Factory IoT Demo Warehouse

A runnable demonstration of a **Real-Time Streaming Ingestion & Workflow-Orchestrated Data Warehouse** applied to manufacturing IoT telemetry.

## What Is Running Inside This Demo

1. **Simulated Factory Floor (`src/simulator.js`)**
   - 6 industrial machines (`CNC-01`, `PRESS-02`, `ROBOT-03`, `CONV-04`, `KILN-05`, `PACK-06`) streaming temperature, vibration, RPM, pressure, and power telemetry every second.
   - Supports start/stop per machine, thermal/vibration fault injection, malformed packet injection, and simulated edge Wi-Fi outage buffering.

2. **Real Physical Sensor Model (`POST /api/ingest`, `hardware/`)**
   - `ESP32-REAL-01` node accepts live hardware JSON telemetry over HTTP (`POST /api/ingest`).
   - Ready-to-flash Arduino/ESP32 sketch in `hardware/esp32_iot_sensor.ino` (DHT22 temperature + MPU6050 vibration).
   - Hardware test script `hardware/test_real_sensor.js` to stream test hardware packets from a terminal.

3. **Live Animation, Video Export & Photos (`public/factoryCanvas.js`, `public/assets/`)**
   - Interactive 60fps HTML5 Canvas animating all factory machines and live streaming packets through Kafka -> Stream Engine -> Bronze/Silver/Gold -> Orchestrator.
   - Built-in **Record Animation Video (.webm)** button and visual gallery photos (`smart_factory_warehouse.jpg`, `esp32_real_sensor.jpg`).

4. **Real-Time Stream Engine (`src/streamEngine.js`)**
   - Partitioned broker simulation (3 partitions hashed by `machineId` with offset tracking).
   - Schema validator that isolates corrupt messages into `warehouse/dlq/bad_packets.jsonl`.
   - 12-reading sliding-window calculator + sub-second threshold alerting (`warehouse/alerts/alerts.jsonl`).
   - Writes raw micro-batches to `warehouse/bronze/YYYY-MM-DD/HH/microbatch_*.jsonl`.

3. **Workflow Orchestrator & Medallion Lakehouse (`src/orchestrator.js`)**
   - Switchable conceptual view between **Dagster**, **Prefect**, and **Apache Airflow**.
   - Runs automatically every 15 seconds (or immediately on manual trigger / edge outage reconnect backfill):
     1. **Sense Bronze Partitions**
     2. **Compact Small Micro-Files** (`microbatch_*.jsonl` -> `compacted.jsonl`)
     3. **Build Silver Layer** (deduplicate + enrich with machine line/part/operator metadata into `warehouse/silver/`)
     4. **Build Gold Layer** (compute Availability, Performance, Quality, and **OEE** into `warehouse/gold/machine_kpis.json`)
     5. **Quality Gate** (reporting completeness & DLQ ratio)
     6. **Adaptive ML Baselines** (updates dynamic thresholds back into the Stream Engine)

## How to Deploy on Streamlit Community Cloud (Python)

1. Push `streamlit_app.py`, `requirements.txt`, `.streamlit/config.toml`, and `public/assets/` to a GitHub repository.
2. Go to **https://share.streamlit.io**, click **New app**, select your repository/branch, and set **Main file path** to `streamlit_app.py`.
3. Click **Deploy!**

## How to Run Locally (Node.js)

```bash
npm start
```

Then open **http://localhost:3000** in your browser.
