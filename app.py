import datetime
import random

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="NOVA // Control Deck",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Share+Tech+Mono&display=swap');

:root {
    --neon-cyan: #00f0ff;
    --neon-magenta: #ff2bd6;
    --neon-purple: #a855f7;
    --deep-space: #05060f;
}

.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(168,85,247,0.18), transparent 40%),
        radial-gradient(circle at 85% 15%, rgba(0,240,255,0.15), transparent 42%),
        radial-gradient(circle at 50% 95%, rgba(255,43,214,0.12), transparent 45%),
        linear-gradient(180deg, #05060f 0%, #0a0a1f 100%);
    color: #d6f7ff;
}

* { font-family: 'Share Tech Mono', monospace; }

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    font-weight: 900;
    font-size: 3.4rem;
    line-height: 1.05;
    background: linear-gradient(90deg, var(--neon-cyan), var(--neon-magenta), var(--neon-purple));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 24px rgba(0,240,255,0.35);
    margin-bottom: 0;
}

.hero-sub {
    color: #7fdfff;
    letter-spacing: 5px;
    text-transform: uppercase;
    font-size: 0.9rem;
    opacity: 0.8;
}

.panel {
    border: 1px solid rgba(0,240,255,0.35);
    border-radius: 14px;
    padding: 18px 22px;
    background: rgba(10,14,35,0.55);
    box-shadow: 0 0 22px rgba(0,240,255,0.10), inset 0 0 22px rgba(168,85,247,0.08);
    backdrop-filter: blur(4px);
}

.status-online { color: #39ff14; text-shadow: 0 0 8px #39ff14; }
.status-warn { color: #ffb800; text-shadow: 0 0 8px #ffb800; }

[data-testid="stMetricValue"] {
    font-family: 'Orbitron', sans-serif;
    color: var(--neon-cyan);
    text-shadow: 0 0 12px rgba(0,240,255,0.6);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(10,10,30,0.95), rgba(5,6,15,0.98));
    border-right: 1px solid rgba(0,240,255,0.25);
}

.stButton > button {
    font-family: 'Orbitron', sans-serif;
    letter-spacing: 2px;
    color: #05060f;
    background: linear-gradient(90deg, var(--neon-cyan), var(--neon-magenta));
    border: none;
    border-radius: 10px;
    box-shadow: 0 0 18px rgba(0,240,255,0.45);
    transition: all 0.2s ease;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 28px rgba(255,43,214,0.6);
    color: #05060f;
}

hr { border-color: rgba(0,240,255,0.25); }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ⌁ NAV CONSOLE")
    st.markdown('<span class="status-online">● SYSTEMS ONLINE</span>', unsafe_allow_html=True)
    st.divider()
    sector = st.selectbox("SECTOR", ["Andromeda-7", "Orion Belt", "Kepler-442", "Deep Void"])
    thrust = st.slider("THRUSTER OUTPUT %", 0, 100, 74)
    shields = st.slider("SHIELD FREQUENCY (THz)", 1.0, 9.9, 5.5)
    warp = st.toggle("WARP DRIVE", value=True)
    st.divider()
    st.caption(f"STARDATE {datetime.date.today().strftime('%Y.%j')}")

st.markdown('<div class="hero-sub">// interstellar command interface</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">NOVA CONTROL DECK</div>', unsafe_allow_html=True)
st.markdown(f"**TARGET SECTOR:** `{sector}`  &nbsp;|&nbsp;  **WARP:** "
            + ("`ENGAGED`" if warp else "`STANDBY`"), unsafe_allow_html=True)
st.divider()

c1, c2, c3, c4 = st.columns(4)
c1.metric("HULL INTEGRITY", "98.6%", "0.4%")
c2.metric("REACTOR CORE", f"{thrust*12} MW", f"{thrust-70} MW")
c3.metric("SHIELD FREQ", f"{shields:.1f} THz", "stable")
c4.metric("O₂ RESERVE", "312 hrs", "-6 hrs")

st.markdown("### ⟟ TELEMETRY STREAM")
left, right = st.columns([2, 1])

with left:
    idx = pd.date_range(end=datetime.datetime.now(), periods=60, freq="min")
    data = pd.DataFrame(
        {
            "Neutrino Flux": np.cumsum(np.random.randn(60)) + 40,
            "Plasma Density": np.cumsum(np.random.randn(60)) + 55,
            "Gravity Well": np.cumsum(np.random.randn(60)) + 30,
        },
        index=idx,
    )
    st.line_chart(data, height=320)

with right:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("#### ◈ CREW LOG")
    logs = [
        "07:14 — Warp coils nominal",
        "07:22 — Micro-meteor deflected",
        "07:31 — Comms relay synced",
        "07:40 — Nav lock acquired",
    ]
    for log in logs:
        st.markdown(f"`{log}`")
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()
b1, b2, b3 = st.columns(3)
if b1.button("🚀 ENGAGE JUMP", use_container_width=True):
    with st.status("Charging warp core...", expanded=True) as status:
        st.write("Aligning gravimetric field...")
        st.write("Spooling reactor to 100%...")
        st.write(f"Jump vector locked → {sector}")
        status.update(label=f"JUMP COMPLETE → {sector}", state="complete")
    st.balloons()

if b2.button("🛡️ RAISE SHIELDS", use_container_width=True):
    st.toast(f"Shields raised @ {shields:.1f} THz", icon="🛡️")

if b3.button("📡 SCAN SECTOR", use_container_width=True):
    signals = random.randint(2, 9)
    st.toast(f"{signals} unknown signals detected in {sector}", icon="📡")

st.caption("NOVA OS v4.2.1 // encrypted subspace channel // unauthorized access will be vaporized")
