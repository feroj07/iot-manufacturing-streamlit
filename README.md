# Smart Factory IoT Monitor — Streaming Ingestion & Workflow Orchestration

A runnable demonstration of a **Real-Time Streaming Ingestion & Workflow-Orchestrated Data Warehouse** applied to manufacturing IoT telemetry.

## Live Links
* **GitHub Repository:** https://github.com/feroj07/iot-manufacturing-streamlit
* **Live Streamlit Deployment:** `<PASTE_YOUR_STREAMLIT_APP_URL_HERE>` *(e.g. `https://your-app.streamlit.app`)*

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

## Application Pages

1. **Page 1 — Factory Selector:** Choose the Bottle Manufacturing Factory or Bolt & Fastener Factory.
2. **Page 2 — Live Machines Monitor:** Displays each machine's name, work description, live **Temperature (°C)**, live **Vibration / Shaking (mm/s)**, status, fault controls, and clickable **Machine Photo Popup**.
3. **Page 3 — Live Bar Charts & Orchestrated Warehouse:** Real-time bar charts (**Temperature**, **Vibration**, **Gold OEE %**), switchable **Dagster / Prefect / Apache Airflow** workflow steps, and **Medallion (`Bronze → Silver → Gold` & `DLQ`)** inspector.

---

## How to Deploy on Streamlit Community Cloud (Python)

1. Push `streamlit_app.py`, `requirements.txt`, `.streamlit/config.toml`, `public/assets/`, and `README.md` to GitHub.
2. Go to **https://share.streamlit.io**, click **New app**, select `feroj07/iot-manufacturing-streamlit` (`main`), and set **Main file path** to `streamlit_app.py`.
3. Click **Deploy!**

## How to Run Locally (Node.js)

```bash
node src/server.js
```

Then open **http://localhost:3000** in your browser (or double-click `START_APP.bat` on Windows).
