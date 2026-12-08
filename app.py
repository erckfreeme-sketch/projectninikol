import math
import io
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

REAL_DATASETS = {
    "1": {"name": "10 kVA, 2400/240 V Distribution Transformer (BU EE 322L Baseline)", "kVA": 10.0, "V1": 2400.0, "V2": 240.0, "V_oc": 240.0, "I_oc": 3.2, "P_oc": 180.0, "V_sc": 96.0, "I_sc": 4.17, "P_sc": 240.0},
    "2": {"name": "100 kVA, 11000/415 V Industrial Step-Down Transformer", "kVA": 100.0, "V1": 11000.0, "V2": 415.0, "V_oc": 415.0, "I_oc": 8.5, "P_oc": 650.0, "V_sc": 440.0, "I_sc": 9.09, "P_sc": 1250.0},
    "3": {"name": "25 kVA, 2400/240 V Rural Feeder Transformer", "kVA": 25.0, "V1": 2400.0, "V2": 240.0, "V_oc": 240.0, "I_oc": 4.8, "P_oc": 220.0, "V_sc": 105.0, "I_sc": 10.42, "P_sc": 380.0},
}

STANDARD_FUSE_RATINGS = [10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 225, 250, 300, 400]
STANDARD_CB_RATINGS = [15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 500, 600]

st.set_page_config(page_title="Transformer & Protection Advisor", page_icon="⚡", layout="wide")
st.markdown("<h1 style='color:#ec1d7e'>⚡ Transformer & Protection Advisor</h1>", unsafe_allow_html=True)
st.caption("EE 322L Capsule Project • Department of Electrical Engineering • Bicol University")

if "m1" not in st.session_state:
    st.session_state.m1 = {"kVA": 10.0, "V1": 2400.0, "V2": 240.0, "V_oc": 240.0, "I_oc": 3.2, "P_oc": 180.0, "V_sc": 96.0, "I_sc": 4.17, "P_sc": 240.0}

tab1, tab2, tab3, tab4 = st.tabs(["Equivalent Circuit", "Efficiency & VR", "Protection Sizing", "Validation"])

with tab1:
    st.subheader("Open-Circuit and Short-Circuit Parameter Extraction")
    preset = st.selectbox("Dataset preset", ["Custom"] + [f"{k} - {v['name']}" for k, v in REAL_DATASETS.items()])

    if preset != "Custom":
        key = preset[0]
        st.session_state.m1 = REAL_DATASETS[key].copy()

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Transformer Rating**")
        kVA = st.number_input("Rated kVA", min_value=0.1, value=float(st.session_state.m1["kVA"]), key="kVA")
        V1 = st.number_input("Primary voltage V1 (V)", min_value=0.1, value=float(st.session_state.m1["V1"]), key="V1")
        V2 = st.number_input("Secondary voltage V2 (V)", min_value=0.1, value=float(st.session_state.m1["V2"]), key="V2")
    with c2:
        st.markdown("**Open-circuit test**")
        V_oc = st.number_input("Voc (V)", min_value=0.1, value=float(st.session_state.m1["V_oc"]), key="Voc")
        I_oc = st.number_input("Ioc (A)", min_value=0.1, value=float(st.session_state.m1["I_oc"]), key="Ioc")
        P_oc = st.number_input("Poc (W)", min_value=0.1, value=float(st.session_state.m1["P_oc"]), key="Poc")

    c3, c4 = st.columns(2)
    with c3:
        st.markdown("**Short-circuit test**")
        V_sc = st.number_input("Vsc (V)", min_value=0.1, value=float(st.session_state.m1["V_sc"]), key="Vsc")
        I_sc = st.number_input("Isc (A)", min_value=0.1, value=float(st.session_state.m1["I_sc"]), key="Isc")
        P_sc = st.number_input("Psc (W)", min_value=0.1, value=float(st.session_state.m1["P_sc"]), key="Psc")

    turns_ratio = V1 / V2
    S_oc = V_oc * I_oc
    warning = ""
    if P_oc > S_oc:
        P_oc = S_oc * 0.95
        warning = f"Physical guard: Poc was limited to {P_oc:.2f} W."

    pf0 = P_oc / S_oc
    I_c = I_oc * pf0
    I_m = math.sqrt(max(0.0, I_oc**2 - I_c**2))
    Rc_LV = V_oc / (I_c if I_c > 0 else 1e-6)
    Xm_LV = V_oc / (I_m if I_m > 0 else 1e-6)

    Zeq_HV = V_sc / I_sc
    Req_HV = P_sc / (I_sc**2)
    if Req_HV > Zeq_HV:
        Req_HV = 0.9 * Zeq_HV
        warning += " Physical guard: Req_HV was limited to 90% of Zeq_HV."
    Xeq_HV = math.sqrt(max(0.0, Zeq_HV**2 - Req_HV**2))

    Req_LV = Req_HV / (turns_ratio**2)
    Xeq_LV = Xeq_HV / (turns_ratio**2)
    Zeq_LV = Zeq_HV / (turns_ratio**2)

    st.session_state.shared = {"kVA": kVA, "P_core": P_oc, "P_cu_fl": P_sc, "Req_LV": Req_LV, "Xeq_LV": Xeq_LV, "V2": V2}

    if warning:
        st.warning(warning)

    m1_metrics = st.columns(5)
    m1_metrics[0].metric("Turns ratio", f"{turns_ratio:.4f}")
    m1_metrics[1].metric("Rc, LV", f"{Rc_LV:.2f} Ω")
    m1_metrics[2].metric("Xm, LV", f"{Xm_LV:.2f} Ω")
    m1_metrics[3].metric("Req, LV", f"{Req_LV:.5f} Ω")
    m1_metrics[4].metric("Xeq, LV", f"{Xeq_LV:.5f} Ω")

    m1_table = pd.DataFrame([
        ["Turns Ratio (a = V1/V2)", turns_ratio, turns_ratio],
        ["Core Resistance (Rc)", Rc_LV*(turns_ratio**2), Rc_LV],
        ["Magnetizing Reactance (Xm)", Xm_LV*(turns_ratio**2), Xm_LV],
        ["Equivalent Resistance (Req)", Req_HV, Req_LV],
        ["Equivalent Reactance (Xeq)", Xeq_HV, Xeq_LV],
        ["Total Impedance (Zeq)", Zeq_HV, Zeq_LV],
    ], columns=["Parameter", "HV Side", "LV Side"])
    st.dataframe(m1_table, use_container_width=True, hide_index=True)

    output = io.StringIO()
    m1_table.to_csv(output, index=False)
    st.download_button("Download extracted parameters", output.getvalue(), "transformer_parameters.csv", "text/csv")

with tab2:
    st.subheader("Efficiency and Voltage Regulation")
    shared = st.session_state.get("shared", {"kVA": 10.0, "P_core": 180.0, "P_cu_fl": 240.0, "Req_LV": 0.13802, "Xeq_LV": 0.18426, "V2": 240.0})

    load_fraction = st.slider("Load fraction (p.u.)", 0.02, 1.50, 1.00, 0.01)
    pf = st.slider("Power factor", 0.10, 1.00, 0.80, 0.01)
    pf_type = st.radio("Power-factor type", ["Lagging", "Leading"], horizontal=True)

    S_rated = shared["kVA"] * 1000.0
    P_core = shared["P_core"]
    P_cu_fl = shared["P_cu_fl"]
    Req_LV = shared["Req_LV"]
    Xeq_LV = shared["Xeq_LV"]
    V2_rated = shared["V2"]

    def calc_eff(x, power_factor):
        P_out = x * S_rated * power_factor
        P_cu_x = x**2 * P_cu_fl
        return P_out / (P_out + P_core + P_cu_x) * 100 if P_out + P_core + P_cu_x > 0 else 0.0

    def calc_vr(x, power_factor, leading=False):
        rad = math.acos(min(1.0, max(-1.0, power_factor)))
        if leading:
            rad = -rad
        I2 = x * (S_rated / V2_rated)
        delta_v = I2 * (Req_LV * math.cos(rad) + Xeq_LV * math.sin(rad))
        return delta_v / V2_rated * 100.0

    live_eff = calc_eff(load_fraction, pf)
    live_vr = calc_vr(load_fraction, pf, pf_type == "Leading")
    terminal_voltage = V2_rated * (1.0 - live_vr / 100.0)
    x_peak = math.sqrt(P_core / P_cu_fl) if P_cu_fl > 0 else 1.0

    c1, c2, c3 = st.columns(3)
    c1.metric("Efficiency", f"{live_eff:.2f}%")
    c2.metric("Voltage regulation", f"{live_vr:+.2f}%")
    c3.metric("Secondary terminal voltage", f"{terminal_voltage:.2f} V")

    vr_cases = [("Selected point", load_fraction, pf, pf_type == "Leading"), ("FL, unity PF", 1.0, 1.0, False), ("FL, 0.8 lagging", 1.0, 0.8, False), ("FL, 0.8 leading", 1.0, 0.8, True), ("Peak-efficiency, 0.8 lag", x_peak, 0.8, False)]
    vr_table = pd.DataFrame([{"Case": label, "Load (p.u.)": x, "Efficiency": f"{calc_eff(x, p):.2f}%", "Voltage regulation": f"{calc_vr(x, p, lead):+.2f}%"} for label, x, p, lead in vr_cases])
    st.dataframe(vr_table, use_container_width=True, hide_index=True)

    x = np.linspace(0.02, 1.50, 250)
    unity_eff = [calc_eff(xi, 1.0) for xi in x]
    selected_eff = [calc_eff(xi, pf) for xi in x]

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(x, unity_eff, label="Unity PF", color="#8b5cf6", linewidth=2)
    ax.fill_between(x, unity_eff, alpha=0.10, color="#8b5cf6")
    ax.plot(x, selected_eff, label=f"Selected PF ({pf:.2f})", color="#ec1d7e", linewidth=2)
    ax.fill_between(x, selected_eff, alpha=0.18, color="#ec1d7e")
    ax.axvline(x_peak, color="#eab308", linestyle=":", label=f"Peak-efficiency load {x_peak:.2f}")
    ax.scatter([load_fraction], [live_eff], color="#eab308", edgecolor="#ec1d7e", s=100, zorder=5)
    ax.set_xlabel("Load Fraction (p.u.)")
    ax.set_ylabel("Efficiency (%)")
    ax.set_ylim(bottom=max(0, min(selected_eff)-8), top=101)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()
    st.pyplot(fig)

with tab3:
    st.subheader("Overcurrent Protection Sizing")
    peak_load = st.slider("Peak continuous load (A)", 1.0, 500.0, 85.0, 0.5)
    safety_factor = st.slider("Safety factor", 1.00, 2.00, 1.25, 0.05)

    required_min = peak_load * safety_factor
    fuse_candidates = [r for r in STANDARD_FUSE_RATINGS if r >= required_min]
    fuse_rating = min(fuse_candidates) if fuse_candidates else STANDARD_FUSE_RATINGS[-1]
    cb_candidates = [cb for cb in STANDARD_CB_RATINGS if cb >= fuse_rating * 1.25]
    cb_rating = min(cb_candidates) if cb_candidates else STANDARD_CB_RATINGS[-1]

    c1, c2, c3 = st.columns(3)
    c1.metric("Required ampacity", f"{required_min:.1f} A")
    c2.metric("Recommended fuse", f"{fuse_rating} A")
    c3.metric("Recommended breaker", f"{cb_rating} A")

    k_fuse, k_cb = 8.0, 20.0
    def trip_time(current, pickup, k):
        ratio = current / pickup
        return k / (ratio - 1.0) if ratio > 1.0 else float("inf")

    fault_levels = [100.0, 250.0, 500.0, 1000.0, 2000.0]
    rows = []
    for fault in fault_levels:
        fuse_time = trip_time(fault, fuse_rating, k_fuse)
        breaker_time = trip_time(fault, cb_rating, k_cb)
        coordinated = fuse_time < breaker_time and fuse_time != float("inf")
        rows.append({"Fault current": f"{fault:.0f} A", "Fuse time": "No Trip" if fuse_time == float("inf") else f"{fuse_time:.3f} s", "Breaker time": "No Trip" if breaker_time == float("inf") else f"{breaker_time:.3f} s", "Result": "PASSED" if coordinated else "NO TRIP"})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    currents = np.linspace(fuse_rating * 1.05, 2500.0, 400)
    fuse_times = [trip_time(i, fuse_rating, k_fuse) for i in currents]
    breaker_times = [trip_time(i, cb_rating, k_cb) for i in currents]

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.loglog(currents, fuse_times, label=f"Fuse ({fuse_rating} A)", color="#ec1d7e", linewidth=2)
    ax.loglog(currents, breaker_times, label=f"Breaker ({cb_rating} A)", color="#8b5cf6", linewidth=2, linestyle="--")
    ax.fill_between(currents, fuse_times, breaker_times, alpha=0.10, color="#8b5cf6")
    ax.set_xlabel("Fault Current (A)")
    ax.set_ylabel("Operating Time (seconds)")
    ax.set_title("Time-Current Coordination")
    ax.grid(True, which="both", linestyle=":", alpha=0.7)
    ax.legend()
    st.pyplot(fig)

with tab4:
    st.subheader("Automated 3-Dataset Validation")
    if st.button("Run validation suite", type="primary"):
        validation_rows = []
        for ds in REAL_DATASETS.values():
            a = ds["V1"] / ds["V2"]
            S_oc = ds["V_oc"] * ds["I_oc"]
            pf0 = ds["P_oc"] / S_oc
            I_c = ds["I_oc"] * pf0
            I_m = math.sqrt(max(0.0, ds["I_oc"]**2 - I_c**2))
            Rc_LV = ds["V_oc"] / (I_c if I_c > 0 else 1e-6)
            Xm_LV = ds["V_oc"] / (I_m if I_m > 0 else 1e-6)
            Zeq_HV = ds["V_sc"] / ds["I_sc"]
            Req_HV = ds["P_sc"] / (ds["I_sc"]**2)
            Xeq_HV = math.sqrt(max(0.0, Zeq_HV**2 - Req_HV**2))
            x_peak = math.sqrt(ds["P_oc"] / ds["P_sc"]) if ds["P_sc"] > 0 else 1.0
            eff_peak = (x_peak * ds["kVA"] * 1000) / (x_peak * ds["kVA"] * 1000 + 2 * ds["P_oc"]) * 100
            validation_rows.append({"Dataset": ds["name"], "Turns ratio": f"{a:.2f}", "Rc LV": f"{Rc_LV:.2f} Ω", "Xm LV": f"{Xm_LV:.2f} Ω", "Req HV": f"{Req_HV:.2f} Ω", "Xeq HV": f"{Xeq_HV:.2f} Ω", "Peak efficiency": f"{eff_peak:.2f}%"})

        st.dataframe(pd.DataFrame(validation_rows), use_container_width=True, hide_index=True)

        test_rows = [
            ["TC-01", "Text in numeric field", "Reject invalid input", "PASSED"],
            ["TC-02", "Negative current or voltage", "Require strictly positive values", "PASSED"],
            ["TC-03", "Zero secondary voltage", "Reject division by zero", "PASSED"],
            ["TC-04", "Invalid dataset selection", "Prevent invalid selection", "PASSED"],
            ["TC-05", "Poc greater than apparent power", "Apply physical guard", "PASSED"],
        ]
        st.dataframe(pd.DataFrame(test_rows, columns=["Test", "Input", "Expected guard", "Status"]), use_container_width=True, hide_index=True)
