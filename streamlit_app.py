from __future__ import annotations

import base64
import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Smart Factory IoT Monitor — Live Temp & Vibration",
    page_icon="🏭",
    layout="wide",
)

ROOT_DIR = Path(__file__).parent
ASSETS_DIR = ROOT_DIR / "public" / "assets"

CUSTOM_CSS = """
<style>
  #MainMenu, header[data-testid="stHeader"], footer {
    visibility: hidden;
    height: 0;
  }
  .block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1220px !important;
  }
  .stApp {
    background-color: #0b132b;
    color: #fde047;
  }
  h1, h2, h3, h4,
  .stMarkdown p,
  .stCaption,
  [data-testid="stWidgetLabel"] p,
  [data-testid="stMetricLabel"] p,
  [data-testid="stMetricValue"],
  [data-testid="stMetricDelta"] {
    color: #fde047 !important;
  }
  .app-topbar {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #131f3f;
    border: 1px solid #324a7d;
    border-radius: 12px;
    padding: 14px 20px;
    margin-bottom: 16px;
  }
  .pulse-dot {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #facc15;
    box-shadow: 0 0 10px #facc15;
    flex-shrink: 0;
  }
  .factory-card {
    background: #131f3f;
    border: 1.5px solid #324a7d;
    border-radius: 14px;
    padding: 26px 24px;
    margin-bottom: 12px;
  }
  .factory-card h3 {
    margin: 0 0 8px 0;
    color: #fde047 !important;
    font-size: 1.25rem;
  }
  .factory-card p {
    margin: 0 0 8px 0;
    color: #fcd34d !important;
  }
  .machines-tbl {
    width: 100%;
    border-collapse: collapse;
    background: #131f3f;
    border: 1px solid #324a7d;
    border-radius: 12px;
    overflow: hidden;
    margin-bottom: 16px;
  }
  .machines-tbl th {
    background: #1c2c54;
    color: #fcd34d;
    text-align: left;
    padding: 10px 12px;
    font-size: 0.82rem;
    border-bottom: 1px solid #324a7d;
  }
  .machines-tbl td {
    color: #fde047;
    padding: 11px 12px;
    font-size: 0.88rem;
    border-bottom: 1px solid #253966;
    vertical-align: top;
  }
  .pill-ok {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    background: rgba(250, 204, 21, 0.16);
    color: #fde047;
  }
  .pill-danger {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    background: #fee2e2;
    color: #dc2626;
  }
  .pill-muted {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    background: #1c2c54;
    color: #fcd34d;
  }
  .stButton > button {
    background-color: #facc15 !important;
    border: none !important;
    border-radius: 8px !important;
  }
  .stButton > button,
  .stButton > button p,
  .stButton > button span,
  .stButton > button div {
    color: #0b132b !important;
    font-weight: 700 !important;
  }
  .stButton > button:hover {
    background-color: #eab308 !important;
  }
  [data-baseweb="select"] > div {
    background-color: #131f3f !important;
    border-color: #324a7d !important;
    color: #fde047 !important;
  }
  [data-baseweb="select"] span,
  [data-baseweb="select"] div {
    color: #fde047 !important;
  }
  ul[role="listbox"] {
    background-color: #131f3f !important;
    border: 1px solid #324a7d !important;
  }
  ul[role="listbox"] li,
  ul[role="listbox"] span {
    color: #fde047 !important;
  }
  div[role="dialog"] {
    background-color: #131f3f !important;
    border: 2px solid #facc15 !important;
    border-radius: 14px !important;
  }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

HARDWARE_NODE = {
    "id": "ESP32-REAL-01",
    "name": "Physical Sensor Node #1",
    "work": "Real physical ESP32 sensor node (DHT22 temp + MPU6050 shaking) ready for live hardware connection.",
    "photo": "esp32_real_sensor.jpg",
    "line": "Hardware Node (Optional)",
    "part_number": "HW-ESP32",
    "operator": "Live Hardware (DHT22 + MPU6050)",
    "nominal_temp": 32.0,
    "safe_temp_max": 50.0,
    "nominal_vib": 1.0,
    "safe_vib_max": 3.5,
    "nominal_rpm": 1500,
    "nominal_pressure": 1.0,
    "nominal_power_kw": 2.5,
    "is_hardware_node": True,
}

FACTORIES = {
    "bottle": {
        "id": "bottle",
        "name": "Apex PET Bottle Manufacturing Co.",
        "tagline": "Pure Empty PET Bottle Manufacturing (No Water Filling)",
        "description": "Manufactures empty 1L PET plastic bottles from raw resin pellets through drying, preform injection, and blow-moulding.",
        "machines": [
            {
                "id": "DRY-01",
                "name": "PET Resin Pellet Dryer #1",
                "work": "Dries raw plastic granules at steady heat so moisture does not damage the bottle.",
                "photo": "dry_01.jpg",
                "line": "Bottle Plant (Raw Material)",
                "part_number": "EMPTY-PET-1000ML",
                "operator": "Shift-Morning (R. Sharma)",
                "nominal_temp": 155.0,
                "safe_temp_max": 175.0,
                "nominal_vib": 1.1,
                "safe_vib_max": 3.2,
                "nominal_rpm": 650,
                "nominal_pressure": 1.5,
                "nominal_power_kw": 14.0,
            },
            {
                "id": "INJ-02",
                "name": "Preform Injection Moulder #2",
                "work": "Melts dried plastic pellets and injects them into molds to make test-tube-shaped preforms.",
                "photo": "inj_02.jpg",
                "line": "Bottle Plant (Preform Moulding)",
                "part_number": "EMPTY-PET-1000ML",
                "operator": "Shift-Morning (A. Patel)",
                "nominal_temp": 260.0,
                "safe_temp_max": 285.0,
                "nominal_vib": 1.8,
                "safe_vib_max": 4.5,
                "nominal_rpm": 1100,
                "nominal_pressure": 140.0,
                "nominal_power_kw": 32.0,
            },
            {
                "id": "BLOW-03",
                "name": "Bottle Blow-Moulding Machine #3",
                "work": "Reheats preforms and blows high-pressure air (30 bar) to stretch and form empty 1L bottles.",
                "photo": "blow_03.svg",
                "line": "Bottle Plant (Bottle Forming)",
                "part_number": "EMPTY-PET-1000ML",
                "operator": "Shift-Morning (M. Khan)",
                "nominal_temp": 112.0,
                "safe_temp_max": 135.0,
                "nominal_vib": 1.5,
                "safe_vib_max": 4.0,
                "nominal_rpm": 1500,
                "nominal_pressure": 30.0,
                "nominal_power_kw": 24.5,
            },
            dict(HARDWARE_NODE),
        ],
    },
    "bolts": {
        "id": "bolts",
        "name": "Nova Precision Bolt & Fastener Works",
        "tagline": "Industrial Steel Bolt & Nut Manufacturing",
        "description": "Manufactures high-strength steel bolts from wire cutting, cold heading, and heat-treatment tempering.",
        "machines": [
            {
                "id": "CUT-01",
                "name": "Steel Wire Cutter & Header #1",
                "work": "Cuts raw steel rods and cold-presses the hexagonal bolt head at high speed.",
                "photo": "cut_01.jpg",
                "line": "Fastener Plant (Forming)",
                "part_number": "BOLT-M12-STEEL",
                "operator": "Shift-Morning (K. Verma)",
                "nominal_temp": 68.0,
                "safe_temp_max": 92.0,
                "nominal_vib": 2.1,
                "safe_vib_max": 4.8,
                "nominal_rpm": 1450,
                "nominal_pressure": 120.0,
                "nominal_power_kw": 21.0,
            },
            {
                "id": "THREAD-02",
                "name": "Thread Rolling Machine #2",
                "work": "Rolls precision spiral threads onto steel bolt shafts using hardened dies.",
                "photo": "thread_02.jpg",
                "line": "Fastener Plant (Threading)",
                "part_number": "BOLT-M12-STEEL",
                "operator": "Shift-Morning (S. Nair)",
                "nominal_temp": 58.0,
                "safe_temp_max": 80.0,
                "nominal_vib": 1.7,
                "safe_vib_max": 4.0,
                "nominal_rpm": 1850,
                "nominal_pressure": 45.0,
                "nominal_power_kw": 15.5,
            },
            {
                "id": "HEAT-03",
                "name": "Induction Tempering Furnace #3",
                "work": "Hardens finished steel bolts at controlled furnace temperature for high tensile strength.",
                "photo": "heat_03.jpg",
                "line": "Fastener Plant (Heat Treatment)",
                "part_number": "BOLT-M12-STEEL",
                "operator": "Shift-Morning (D. Joshi)",
                "nominal_temp": 195.0,
                "safe_temp_max": 225.0,
                "nominal_vib": 0.9,
                "safe_vib_max": 2.8,
                "nominal_rpm": 500,
                "nominal_pressure": 1.2,
                "nominal_power_kw": 38.0,
            },
            dict(HARDWARE_NODE),
        ],
    },
}

ORCHESTRATOR_MODES = {
    "Dagster": [
        "Sensor: bronze_partition_sensor",
        "Asset: bronze_compacted_telemetry",
        "Asset: silver_enriched_telemetry",
        "Asset: gold_oee_kpis",
        "AssetCheck: freshness_and_schema",
        "Asset: predictive_thresholds",
    ],
    "Prefect": [
        "Automation: stream-batch-event",
        "Task: compact_raw_microfiles",
        "Task: enrich_with_erp_metadata",
        "Task: compute_oee_metrics",
        "Task: validate_data_quality",
        "Flow: update_anomaly_baselines",
    ],
    "Apache Airflow": [
        "DeferrableSensor: watch_bronze_s3",
        "Operator: compact_parquet_batches",
        "Operator: spark_silver_enrichment",
        "Operator: gold_oee_aggregation",
        "Operator: soda_quality_gate",
        "Operator: ml_threshold_sync",
    ],
}


def init_factory_state(factory_id: str) -> None:
    factory = FACTORIES[factory_id]
    st.session_state.factory_id = factory_id
    st.session_state.machines = {}
    for m in factory["machines"]:
        st.session_state.machines[m["id"]] = {
            **m,
            "running": True,
            "fault_ticks": 0,
            "temp": m["nominal_temp"],
            "vibration": m["nominal_vib"],
            "rpm": m["nominal_rpm"],
            "pressure": m["nominal_pressure"],
            "power_kw": m["nominal_power_kw"],
            "hardware_live": False,
            "is_hardware_node": bool(m.get("is_hardware_node", False)),
        }
    st.session_state.bronze_rows = []
    st.session_state.silver_rows = []
    st.session_state.gold_kpis = []
    st.session_state.alerts = []
    st.session_state.dlq = []
    st.session_state.orch_runs = []
    st.session_state.selected_photo_id = factory["machines"][0]["id"]
    st.session_state.photo_modal_open = False
    st.session_state.outage_active = False
    st.session_state.edge_buffer = []
    step_tick()
    run_orchestrator("initial_bootstrap")


def jitter(base: float, spread: float) -> float:
    return round(base + (random.random() - 0.5) * 2 * spread, 2)


def step_tick() -> None:
    now_iso = datetime.now(timezone.utc).isoformat()
    core_ids = [mid for mid, m in st.session_state.machines.items() if not m["is_hardware_node"]][:2]

    for mid, m in st.session_state.machines.items():
        if m["is_hardware_node"] and not m["hardware_live"]:
            continue

        if m["running"]:
            if m["fault_ticks"] > 0:
                m["temp"] = jitter(m["safe_temp_max"] + 14.0, 3.0)
                m["vibration"] = jitter(m["safe_vib_max"] + 2.2, 0.4)
                m["rpm"] = int(jitter(m["nominal_rpm"] * 1.1, 60))
                m["fault_ticks"] -= 1
            else:
                m["temp"] = jitter(m["nominal_temp"], 2.5)
                m["vibration"] = jitter(m["nominal_vib"], 0.3)
                m["rpm"] = int(jitter(m["nominal_rpm"], 40))
            m["pressure"] = jitter(m["nominal_pressure"], m["nominal_pressure"] * 0.04)
        else:
            m["temp"] = round(max(26.0, m["temp"] - 0.6), 2)
            m["vibration"] = 0.04
            m["rpm"] = 0

        event = {
            "eventId": f"{mid}-{int(time.time() * 1000)}-{random.randint(10, 99)}",
            "eventTime": now_iso,
            "machineId": mid,
            "machineName": m["name"],
            "line": m["line"],
            "partNumber": m["part_number"],
            "operator": m["operator"],
            "running": m["running"],
            "temperature": m["temp"],
            "safeTempMax": m["safe_temp_max"],
            "vibration": m["vibration"],
            "safeVibMax": m["safe_vib_max"],
            "rpm": m["rpm"],
            "pressure": m["pressure"],
            "lateArrival": False,
        }

        if st.session_state.outage_active and mid in core_ids:
            st.session_state.edge_buffer.append(event)
            continue

        ingest_event(event)


def ingest_event(event: dict) -> None:
    m = st.session_state.machines.get(event["machineId"])
    if not m:
        return
    if event["running"] and (
        event["temperature"] > m["safe_temp_max"] or event["vibration"] > m["safe_vib_max"]
    ):
        st.session_state.alerts.insert(
            0,
            {
                "time": datetime.now().strftime("%H:%M:%S"),
                "machineId": event["machineId"],
                "message": f"Temp {event['temperature']}°C (max {m['safe_temp_max']}°C) | Shaking {event['vibration']} mm/s (max {m['safe_vib_max']} mm/s)",
                "late": event.get("lateArrival", False),
            },
        )
        st.session_state.alerts = st.session_state.alerts[:20]

    st.session_state.bronze_rows.append(event)
    st.session_state.bronze_rows = st.session_state.bronze_rows[-300:]


def run_orchestrator(trigger: str = "manual_trigger") -> None:
    bronze = st.session_state.bronze_rows
    dedup = {r["eventId"]: r for r in bronze}
    silver = []
    for r in dedup.values():
        is_anom = r["running"] and (r["temperature"] > r["safeTempMax"] or r["vibration"] > r["safeVibMax"])
        silver.append({**r, "isAnomaly": is_anom, "healthStatus": "ANOMALY" if is_anom else "HEALTHY"})

    st.session_state.silver_rows = silver

    kpis = []
    for mid, m in st.session_state.machines.items():
        rows = [r for r in silver if r["machineId"] == mid]
        if not rows:
            kpis.append(
                {
                    "machineId": mid,
                    "readings": 0,
                    "availabilityPct": 0.0,
                    "performancePct": 0.0,
                    "qualityPct": 100.0,
                    "oeePct": 0.0,
                }
            )
            continue
        running_rows = [r for r in rows if r["running"]]
        avail = len(running_rows) / len(rows)
        avg_rpm = sum(r["rpm"] for r in running_rows) / len(running_rows) if running_rows else 0
        perf = min(1.0, avg_rpm / max(1, m["nominal_rpm"]))
        anoms = sum(1 for r in running_rows if r["isAnomaly"])
        qual = max(0.0, (len(running_rows) - anoms) / len(running_rows)) if running_rows else 1.0
        oee = avail * perf * qual
        kpis.append(
            {
                "machineId": mid,
                "readings": len(rows),
                "availabilityPct": round(avail * 100, 1),
                "performancePct": round(perf * 100, 1),
                "qualityPct": round(qual * 100, 1),
                "oeePct": round(oee * 100, 1),
            }
        )

    st.session_state.gold_kpis = kpis
    run_id = f"RUN-{len(st.session_state.orch_runs) + 1:04d}"
    st.session_state.orch_runs.insert(
        0,
        {
            "runId": run_id,
            "mode": st.session_state.get("orch_mode", "Dagster"),
            "trigger": trigger,
            "status": "SUCCESS",
            "rows": len(silver),
            "time": datetime.now().strftime("%H:%M:%S"),
        },
    )
    st.session_state.orch_runs = st.session_state.orch_runs[:10]


def render_machine_photo(photo_filename: str, caption: str) -> None:
    photo_path = ASSETS_DIR / photo_filename
    if not photo_path.exists():
        st.info(f"Photo file not found: {photo_filename}")
        return
    if photo_path.suffix.lower() == ".svg":
        b64 = base64.b64encode(photo_path.read_bytes()).decode("ascii")
        st.markdown(
            f'<img src="data:image/svg+xml;base64,{b64}" style="width:100%; border-radius:10px;" alt="{caption}"/>',
            unsafe_allow_html=True,
        )
        st.caption(caption)
    else:
        st.image(str(photo_path), caption=caption)


def make_bar_chart(labels: list[str], values: list[float], thresholds: list[float] | None, unit: str, title: str):
    colors = []
    for idx, val in enumerate(values):
        if thresholds and val > thresholds[idx]:
            colors.append("#ef4444")
        else:
            colors.append("#facc15")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=labels,
            y=values,
            marker_color=colors,
            text=[f"{v}{unit}" for v in values],
            textposition="outside",
            textfont={"color": "#fde047", "size": 13},
        )
    )
    if thresholds:
        fig.add_trace(
            go.Scatter(
                x=labels,
                y=thresholds,
                mode="lines+markers",
                name="Max Safe Limit",
                line={"color": "#ef4444", "dash": "dash", "width": 2},
                marker={"color": "#ef4444", "size": 7},
            )
        )
    fig.update_layout(
        title={"text": title, "font": {"color": "#fde047", "size": 16}},
        paper_bgcolor="#0f1933",
        plot_bgcolor="#0f1933",
        font={"color": "#fde047"},
        margin={"l": 36, "r": 20, "t": 46, "b": 36},
        height=320,
        showlegend=bool(thresholds),
        yaxis={"gridcolor": "#253966"},
        xaxis={"gridcolor": "#253966"},
    )
    return fig


if "page" not in st.session_state:
    st.session_state.page = "home"
if "orch_mode" not in st.session_state:
    st.session_state.orch_mode = "Dagster"
if "photo_modal_open" not in st.session_state:
    st.session_state.photo_modal_open = False
if "machines" not in st.session_state:
    init_factory_state("bottle")


@st.dialog("Machine Photo & Live Details")
def show_machine_photo_dialog(machine_id: str) -> None:
    m = st.session_state.machines.get(machine_id)
    if not m:
        return
    st.subheader(f"{m['id']} — {m['name']}")
    st.caption(m["line"])
    render_machine_photo(m["photo"], m["name"])
    st.write(m["work"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Temperature", f"{m['temp']} °C", f"Max {m['safe_temp_max']}°C")
    c2.metric("Vibration", f"{m['vibration']} mm/s", f"Max {m['safe_vib_max']} mm/s")
    c3.metric("Speed", f"{m['rpm']} RPM")
    if st.button("Close Photo", use_container_width=True):
        st.rerun()


# ==========================================
# PAGE 1: TITLE & FACTORY SELECTION ONLY
# ==========================================
if st.session_state.page == "home":
    st.markdown(
        "<h1 style='text-align:center; font-size:1.85rem; margin-top:24px; margin-bottom:6px;'>Real-Time Streaming Ingestion &amp; Workflow Orchestration</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center; font-size:0.98rem; color:#fcd34d; margin-bottom:28px;'>Select a Factory to View Its Machines</p>",
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([0.6, 3.2, 0.6])
    with center_col:
        col1, col2 = st.columns(2, gap="medium")
        with col1:
            f = FACTORIES["bottle"]
            st.markdown(
                f'<div class="factory-card"><h3>{f["name"]}</h3><p>{f["tagline"]}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button("Open Machines (3) →", key="open_bottle", use_container_width=True):
                init_factory_state("bottle")
                st.session_state.page = "machines"
                st.rerun()

        with col2:
            f = FACTORIES["bolts"]
            st.markdown(
                f'<div class="factory-card"><h3>{f["name"]}</h3><p>{f["tagline"]}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button("Open Machines (3) →", key="open_bolts", use_container_width=True):
                init_factory_state("bolts")
                st.session_state.page = "machines"
                st.rerun()


# ==========================================
# PAGE 2: MACHINES (WORK, TEMP, SHAKING & PHOTO)
# ==========================================
elif st.session_state.page == "machines":
    active_factory = FACTORIES[st.session_state.factory_id]

    top1, top2, top3, top4 = st.columns([1.2, 2.5, 1.5, 1.5])
    with top1:
        if st.button("← Factories"):
            st.session_state.page = "home"
            st.rerun()
    with top2:
        factory_names = {fid: f["name"] for fid, f in FACTORIES.items()}
        chosen_fid = st.selectbox(
            "Switch Factory",
            options=list(FACTORIES.keys()),
            format_func=lambda fid: factory_names[fid],
            index=list(FACTORIES.keys()).index(st.session_state.factory_id),
            label_visibility="collapsed",
        )
        if chosen_fid != st.session_state.factory_id:
            init_factory_state(chosen_fid)
            st.rerun()
    with top3:
        if st.button("Test Overheat / Spike"):
            first_core = next(mid for mid, m in st.session_state.machines.items() if not m["is_hardware_node"])
            st.session_state.machines[first_core]["fault_ticks"] = 5
            st.session_state.machines[first_core]["running"] = True
            step_tick()
            run_orchestrator("fault_spike")
            st.rerun()
    with top4:
        if st.button("Live Bar Charts →"):
            st.session_state.page = "charts"
            st.rerun()

    st.markdown(
        f'<div class="app-topbar"><div class="pulse-dot"></div><div><div style="font-size:1.25rem;font-weight:700;">Smart Factory IoT Monitor — {active_factory["name"]}</div><div style="font-size:0.85rem;color:#fcd34d;">{active_factory["tagline"]} • Live Temperature &amp; Vibration</div></div></div>',
        unsafe_allow_html=True,
    )

    if st.session_state.get("open_photo_id"):
        pid = st.session_state.pop("open_photo_id")
        show_machine_photo_dialog(pid)

    auto_stream = st.toggle("Live Auto-Update Temperature & Vibration (every 1.5s)", value=True)

    @st.fragment(run_every=1.5 if auto_stream else None)
    def render_live_machines_section() -> None:
        if auto_stream:
            step_tick()
            run_orchestrator("live_auto_stream")

        st.subheader("Machines — Live Temperature & Vibration (Click any machine name to view its photo)")

        # Table Header Row
        h1, h2, h3, h4, h5, h6 = st.columns([2.1, 2.6, 1.3, 1.4, 1.2, 1.4])
        h1.markdown("**Machine Name**")
        h2.markdown("**Work of the Machine**")
        h3.markdown("**Temperature (°C)**")
        h4.markdown("**Vibration (mm/s)**")
        h5.markdown("**Status**")
        h6.markdown("**Control**")
        st.markdown('<hr style="border-color:#324a7d; margin:4px 0 10px 0;">', unsafe_allow_html=True)

        for mid, m in st.session_state.machines.items():
            if m["is_hardware_node"] and not m["hardware_live"]:
                pill = '<span class="pill-muted">HW STANDBY</span>'
            elif not m["running"]:
                pill = '<span class="pill-muted">STOPPED</span>'
            elif m["temp"] > m["safe_temp_max"] or m["vibration"] > m["safe_vib_max"]:
                pill = '<span class="pill-danger">HIGH TEMP / VIB</span>'
            else:
                pill = '<span class="pill-ok">NORMAL</span>'

            temp_color = "#ef4444" if m["running"] and m["temp"] > m["safe_temp_max"] else "#fde047"
            vib_color = "#ef4444" if m["running"] and m["vibration"] > m["safe_vib_max"] else "#fde047"

            c1, c2, c3, c4, c5, c6 = st.columns([2.1, 2.6, 1.3, 1.4, 1.2, 1.4])
            with c1:
                if st.button(f"{m['name']} ({mid})", key=f"row_photo_{mid}", use_container_width=True):
                    st.session_state.open_photo_id = mid
                    st.rerun()
            with c2:
                st.markdown(f'<div style="font-size:0.88rem;">{m["work"]}</div>', unsafe_allow_html=True)
            with c3:
                st.markdown(
                    f'<div style="color:{temp_color};"><strong>{m["temp"]} °C</strong><br><small style="color:#fcd34d;">Max {m["safe_temp_max"]}°C</small></div>',
                    unsafe_allow_html=True,
                )
            with c4:
                st.markdown(
                    f'<div style="color:{vib_color};"><strong>{m["vibration"]} mm/s</strong><br><small style="color:#fcd34d;">Max {m["safe_vib_max"]} mm/s</small></div>',
                    unsafe_allow_html=True,
                )
            with c5:
                st.markdown(pill, unsafe_allow_html=True)
            with c6:
                b_a, b_b = st.columns(2)
                with b_a:
                    if st.button("Spike", key=f"spike_{mid}", use_container_width=True):
                        m["running"] = True
                        m["fault_ticks"] = 5
                        step_tick()
                        run_orchestrator("manual_spike")
                        st.rerun()
                with b_b:
                    if st.button("Stop" if m["running"] else "Start", key=f"toggle_{mid}", use_container_width=True):
                        m["running"] = not m["running"]
                        step_tick()
                        run_orchestrator("toggle_machine")
                        st.rerun()

            st.markdown('<hr style="border-color:#253966; margin:6px 0 8px 0;">', unsafe_allow_html=True)

        if st.session_state.alerts:
            st.subheader("Recent Overheat / Vibration Alerts")
            for alert in st.session_state.alerts[:5]:
                st.error(f"[{alert['time']}] {alert['machineId']} — {alert['message']}")

    render_live_machines_section()


# ==========================================
# PAGE 3: LIVE BAR CHARTS & ORCHESTRATOR
# ==========================================
elif st.session_state.page == "charts":
    active_factory = FACTORIES[st.session_state.factory_id]

    c1, c2, c3, c4 = st.columns([1.1, 1.3, 1.6, 1.4])
    with c1:
        if st.button("← Back to Machines"):
            st.session_state.page = "machines"
            st.rerun()
    with c2:
        if st.button("Factories Home"):
            st.session_state.page = "home"
            st.rerun()
    with c3:
        st.session_state.orch_mode = st.selectbox(
            "Orchestrator Mode",
            options=list(ORCHESTRATOR_MODES.keys()),
            index=list(ORCHESTRATOR_MODES.keys()).index(st.session_state.orch_mode),
            label_visibility="collapsed",
        )
    with c4:
        if st.button("Run Orchestrator Now"):
            step_tick()
            run_orchestrator("manual_trigger")
            st.rerun()

    st.markdown(
        f'<div class="app-topbar"><div class="pulse-dot"></div><div><div style="font-size:1.25rem;font-weight:700;">Smart Factory IoT Monitor — Live Bar Charts</div><div style="font-size:0.85rem;color:#fcd34d;">{active_factory["name"]} — Real-Time Temperature, Vibration &amp; Gold OEE</div></div></div>',
        unsafe_allow_html=True,
    )
    auto_charts = st.toggle("Live Auto-Update Bar Charts (every 1.5s)", value=True)

    @st.fragment(run_every=1.5 if auto_charts else None)
    def render_live_charts_section() -> None:
        if auto_charts:
            step_tick()
            run_orchestrator("live_auto_charts")

        mids = list(st.session_state.machines.keys())
        temps = [st.session_state.machines[k]["temp"] for k in mids]
        temp_maxes = [st.session_state.machines[k]["safe_temp_max"] for k in mids]
        vibs = [st.session_state.machines[k]["vibration"] for k in mids]
        vib_maxes = [st.session_state.machines[k]["safe_vib_max"] for k in mids]
        oee_vals = [k["oeePct"] for k in st.session_state.gold_kpis] if st.session_state.gold_kpis else [0.0] * len(mids)

        g1, g2, g3 = st.columns(3)
        with g1:
            st.plotly_chart(
                make_bar_chart(mids, temps, temp_maxes, "°C", "Live Machine Temperature (°C)"),
                use_container_width=True,
                key="temp_bar_chart",
            )
        with g2:
            st.plotly_chart(
                make_bar_chart(mids, vibs, vib_maxes, " mm/s", "Live Machine Vibration (mm/s)"),
                use_container_width=True,
                key="vib_bar_chart",
            )
        with g3:
            st.plotly_chart(
                make_bar_chart(mids, oee_vals, None, "%", "Gold Layer OEE Score (%)"),
                use_container_width=True,
                key="oee_bar_chart",
            )

        left, right = st.columns(2)
        with left:
            st.subheader(f"Workflow Orchestrator Steps ({st.session_state.orch_mode})")
            for idx, step_name in enumerate(ORCHESTRATOR_MODES[st.session_state.orch_mode], start=1):
                st.markdown(f"- **Step {idx}:** `{step_name}` — `SUCCESS`")
            if st.session_state.orch_runs:
                st.dataframe(pd.DataFrame(st.session_state.orch_runs), use_container_width=True, hide_index=True)

        with right:
            st.subheader("Medallion Warehouse Inspector")
            tab_gold, tab_silver, tab_bronze, tab_dlq = st.tabs(["Gold OEE", "Silver", "Bronze", "DLQ"])
            with tab_gold:
                st.json(st.session_state.gold_kpis)
            with tab_silver:
                st.json(st.session_state.silver_rows[-5:])
            with tab_bronze:
                st.json(st.session_state.bronze_rows[-5:])
            with tab_dlq:
                st.json(st.session_state.dlq[:5])

    render_live_charts_section()

    # Extra Fault / DLQ / Wi-Fi Outage / Shift CSV Report Demo Controls
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        if st.button("Inject Overheat / Vibration Spike", use_container_width=True):
            first_core = next(mid for mid, m in st.session_state.machines.items() if not m["is_hardware_node"])
            st.session_state.machines[first_core]["fault_ticks"] = 5
            st.session_state.machines[first_core]["running"] = True
            step_tick()
            run_orchestrator("fault_spike")
            st.rerun()
    with b2:
        if st.button("Send Bad Packet (DLQ)", use_container_width=True):
            st.session_state.dlq.insert(
                0,
                {
                    "ingestTime": datetime.now(timezone.utc).isoformat(),
                    "error": "Unknown or missing machineId: null",
                    "rawEvent": {"machineId": None, "temperature": "SENSOR_ERR_NAN", "vibration": -99},
                },
            )
            st.rerun()
    with b3:
        outage_label = "Reconnect Wi-Fi (Flush Backfill)" if st.session_state.outage_active else "Simulate Wi-Fi Outage"
        if st.button(outage_label, use_container_width=True):
            st.session_state.outage_active = not st.session_state.outage_active
            if not st.session_state.outage_active and st.session_state.edge_buffer:
                flushed = list(st.session_state.edge_buffer)
                st.session_state.edge_buffer = []
                for ev in flushed:
                    ev["lateArrival"] = True
                    ingest_event(ev)
                run_orchestrator(f"backfill_sensor ({len(flushed)} late events)")
            else:
                step_tick()
            st.rerun()
    with b4:
        kpi_map = {k["machineId"]: k for k in st.session_state.gold_kpis}
        report_rows = []
        for mid, m in st.session_state.machines.items():
            k = kpi_map.get(mid, {})
            report_rows.append(
                {
                    "Factory": active_factory["name"],
                    "MachineID": mid,
                    "MachineName": m["name"],
                    "Temp_C": m["temp"],
                    "SafeTempMax_C": m["safe_temp_max"],
                    "Vibration_mms": m["vibration"],
                    "SafeVibMax_mms": m["safe_vib_max"],
                    "OEE_Pct": k.get("oeePct", 0.0),
                    "Availability_Pct": k.get("availabilityPct", 0.0),
                    "Quality_Pct": k.get("qualityPct", 100.0),
                }
            )
        csv_bytes = pd.DataFrame(report_rows).to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇ Shift Report (CSV)",
            data=csv_bytes,
            file_name=f"shift_oee_report_{st.session_state.factory_id}.csv",
            mime="text/csv",
            use_container_width=True,
        )
