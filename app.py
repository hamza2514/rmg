import random

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Hourly Output Generator", layout="wide")

SLOTS = [
    "8:30 AM", "9:30 AM", "10:30 AM", "11:30 AM", "12:30 PM",
    "1:30 PM",  # fixed at 0
    "2:30 PM", "3:30 PM", "4:30 PM", "5:30 PM", "6:30 PM", "7:30 PM",
]
FIXED_ZERO = "1:30 PM"
NUM_LINES = 7
ACTIVE = len(SLOTS) - 1  # 11 working hours


def generate_line(total: int, spread: float, step: int) -> list:
    """Return 11 numbers near each other that sum exactly to total."""
    if total <= 0:
        return [0] * ACTIVE

    mean = total / ACTIVE
    raw = [mean * (1 + random.uniform(-spread, spread)) for _ in range(ACTIVE)]
    scale = total / sum(raw)
    vals = [max(0, round(r * scale / step) * step) for r in raw]

    # Fix the rounding difference so the sum is exactly the total
    diff = total - sum(vals)
    while diff != 0:
        i = random.randrange(ACTIVE)
        unit = step if abs(diff) >= step else 1
        delta = unit if diff > 0 else -unit
        if vals[i] + delta < 0:
            continue
        vals[i] += delta
        diff -= delta
    return vals


def build_table(totals: list, spread: float, step: int) -> pd.DataFrame:
    data = {}
    for n, total in enumerate(totals, start=1):
        nums = iter(generate_line(total, spread, step))
        data[f"Line {n}"] = [0 if s == FIXED_ZERO else next(nums) for s in SLOTS]
    return pd.DataFrame(data, index=SLOTS)


st.title("Hourly Output Generator")
st.caption("Enter the total for each line. The app splits it across the hours (1:30 PM fixed at 0).")

with st.sidebar:
    st.header("Settings")
    spread_pct = st.slider(
        "Variation between hours (%)", 0, 30, 10,
        help="Lower = numbers closer to each other",
    )
    step = st.selectbox("Round numbers to nearest", [1, 5, 10], index=1)

st.subheader("Totals per line")
totals = []
cols = st.columns(NUM_LINES)
for i, col in enumerate(cols, start=1):
    with col:
        totals.append(
            st.number_input(f"Line {i}", min_value=0, value=0, step=10, key=f"total_{i}")
        )

if st.button("Generate", type="primary"):
    st.session_state["table"] = build_table(totals, spread_pct / 100, step)

if "table" in st.session_state:
    df = st.session_state["table"]

    st.subheader("Result")
    show = df.copy()
    show.loc["Total"] = df.sum()
    st.dataframe(show, use_container_width=True)

    st.subheader("Copy into Excel")
    st.caption("Numbers only (12 rows, 8:30 AM to 7:30 PM). Use the copy icon, then paste into Excel.")
    tsv = "\n".join("\t".join(str(v) for v in row) for row in df.values.tolist())
    st.code(tsv, language=None)

    st.download_button("Download CSV", df.to_csv().encode("utf-8"), "hourly_output.csv", "text/csv")
