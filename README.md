# Smart Factory IoT Monitor — Real-Time Streaming & Workflow Orchestration

A live demonstration of a **Real-Time Streaming Ingestion & Workflow-Orchestrated Data Warehouse** applied to manufacturing IoT telemetry.

## Live Links
* **GitHub Repository:** https://github.com/feroj07/iot-manufacturing-streamlit
* **Live Streamlit Deployment:** `<PASTE_YOUR_STREAMLIT_APP_URL_HERE>` *(e.g. `https://your-app.streamlit.app`)*

---

## Architecture Overview

```text
[ Factory Machines + ESP32 ] ──(1s Live Stream)──► [ Partitioned Stream Engine ]
                                                         │
                         ┌───────────────────────────────┴───────────────────────────────┐
                         ▼                                                               ▼
             [ Hot Path (<1s Alerts) ]                                       [ Dead Letter Queue ]
              • Temp / Vibration Breach                                       • Bad Schema Isolation
                         │
                         ▼
          [ Workflow Orchestrator: Dagster / Prefect / Airflow ]
           ├─ Sense Dirty Bronze Partitions
           ├─ Compact Micro-Batch Files
           ├─ Enrich Silver Layer with Factory & Shift Metadata
           ├─ Compute Gold OEE KPIs (Availability × Performance × Quality)
           └─ Export Live Shift OEE Report (CSV)
```

---

## Factories & Machines Included

1. **Apex PET Bottle Manufacturing Co.** *(Empty PET Bottles Only — No Water)*
   - `DRY-01` — PET Resin Pellet Dryer #1
   - `INJ-02` — Preform Injection Moulder #2
   - `BLOW-03` — Bottle Blow-Moulding Machine #3
   - `ESP32-REAL-01` — Optional Physical Sensor Node (`DHT22 + MPU6050`)

2. **Nova Precision Bolt & Fastener Works** *(Steel Bolt & Nut Manufacturing)*
   - `CUT-01` — Steel Wire Cutter & Header #1
   - `THREAD-02` — Thread Rolling Machine #2
   - `HEAT-03` — Induction Tempering Furnace #3
   - `ESP32-REAL-01` — Optional Physical Sensor Node (`DHT22 + MPU6050`)

---

## What Makes This Demo Unique

| Feature | What It Demonstrates |
| :--- | :--- |
| **Multi-Factory Switcher** | Switch live between an **Empty PET Bottle Plant** and a **Steel Bolt Works** on the fly. |
| **Clickable Machine Photo Modal** | Click any machine name (Streamlit) or double-click a row (Node.js) to inspect its photo, work, and live readings. |
| **Instant Overheat & Vibration Spike** | Injects thermal/vibration faults to trigger real-time alerts and turn live bar charts red above safe thresholds. |
| **Dead Letter Queue (DLQ)** | Isolates corrupt sensor packets cleanly without crashing ingestion. |
| **Wi-Fi Outage & Auto-Backfill** | Buffers telemetry locally during edge disconnects and automatically runs an orchestrator backfill on reconnect. |
| **1-Click Shift Report Export (CSV)** | Download live machine Temperature, Vibration, and Gold OEE KPIs directly from the dashboard. |
| **Hardware-Ready (`ESP32-REAL-01`)** | Includes [hardware/esp32_iot_sensor.ino](hardware/esp32_iot_sensor.ino) to connect real DHT22 + MPU6050 hardware via `POST /api/ingest`. |

---

## How to Run Locally (Node.js)

```bash
node src/server.js
```

Then open **http://localhost:3000** in your browser (or double-click `START_APP.bat` on Windows).

---

Created by **[@feroj07](https://github.com/feroj07)**
