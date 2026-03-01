import math
import streamlit as st
import pandas as pd

# ─────────────────────────────────────────────────────────────────────────────
#  Core calculation (inline copy so app.py is self-contained)
# ─────────────────────────────────────────────────────────────────────────────

def calculate_foundation_base(
    length, width, height, base_name,
    b1_count, b2_count,
    nominal_cover=50, quantity=1,
    t1_count=0, t2_count=0,
):
    if length <= 0 or width <= 0 or height <= 0:
        raise ValueError("Length, width, and height must all be positive.")
    if quantity < 1:
        raise ValueError("Quantity must be greater than 0.")
    if b1_count < 1 or b2_count < 1:
        raise ValueError("B1 and B2 counts must each be at least 1.")
    if t1_count < 0 or t2_count < 0:
        raise ValueError("T1 and T2 counts cannot be negative.")
    if (t1_count > 0) != (t2_count > 0):
        raise ValueError("T1 and T2 must both be present or both be absent.")

    cover_m     = nominal_cover / 1000
    STD_BAR     = 12.0
    is_square   = math.isclose(length, width, rel_tol=1e-9)
    shape       = "Square" if is_square else "Rectangle"
    has_top_mat = t1_count > 0

    bar_definitions = {"B1": (b1_count, length), "B2": (b2_count, width)}
    if has_top_mat:
        bar_definitions["T1"] = (t1_count, length)
        bar_definitions["T2"] = (t2_count, width)

    results = {}
    for bar_type, (bars_per_base, run_dim) in bar_definitions.items():
        straight = run_dim - 2 * cover_m
        hooks    = 2 * height - 2 * (2 * cover_m)
        unit_len = straight + hooks

        if unit_len <= 0:
            raise ValueError(f"{bar_type}: unit bar length is non-positive ({unit_len:.4f} m). Check dimensions and cover.")
        if unit_len > STD_BAR:
            raise ValueError(f"{bar_type}: unit bar length ({unit_len:.4f} m) exceeds the 12 m standard bar.")

        pieces_per_std    = int(STD_BAR / unit_len)
        std_bars_per_base = math.ceil(bars_per_base / pieces_per_std)
        std_bars_total    = std_bars_per_base * quantity

        results[bar_type] = {
            "Bars per Base"        : bars_per_base,
            "Run Direction (m)"    : run_dim,
            "Unit Bar Length (m)"  : round(unit_len, 4),
            "Pieces per 12 m Bar"  : pieces_per_std,
            "12 m Bars per Base"   : std_bars_per_base,
            "12 m Bars Total"      : std_bars_total,
        }

    return {
        "base_name"        : base_name,
        "shape"            : shape,
        "length_m"         : length,
        "width_m"          : width,
        "height_m"         : height,
        "nominal_cover_mm" : nominal_cover,
        "quantity"         : quantity,
        "has_top_mat"      : has_top_mat,
        "bar_results"      : results,
    }


# ─────────────────────────────────────────────────────────────────────────────
#  Page config
# ─────────────────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Foundation Base Calculator",
    page_icon="🏗️",
    layout="centered",
)

# ─────────────────────────────────────────────────────────────────────────────
#  Custom CSS — clean engineering / blueprint aesthetic
# ─────────────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Barlow', sans-serif;
}

/* ── Page background ── */
.stApp {
    background-color: #f4f1ec;
    background-image:
        linear-gradient(rgba(30,50,90,0.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(30,50,90,0.04) 1px, transparent 1px);
    background-size: 32px 32px;
}

/* ── Header banner ── */
.header-banner {
    background: #1a2e52;
    color: #f4f1ec;
    padding: 2rem 2.5rem 1.5rem;
    border-radius: 4px;
    margin-bottom: 2rem;
    border-left: 6px solid #d4a843;
    position: relative;
    overflow: hidden;
}
.header-banner::after {
    content: "⬡⬡⬡";
    position: absolute;
    right: 2rem;
    top: 50%;
    transform: translateY(-50%);
    font-size: 4rem;
    opacity: 0.06;
    letter-spacing: 0.5rem;
}
.header-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin: 0;
    line-height: 1;
}
.header-sub {
    font-size: 0.9rem;
    color: #a8b8d0;
    margin-top: 0.4rem;
    font-weight: 400;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* ── Section labels ── */
.section-label {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #1a2e52;
    border-bottom: 2px solid #d4a843;
    padding-bottom: 4px;
    margin-bottom: 1rem;
    margin-top: 1.5rem;
}

/* ── Inputs ── */
.stNumberInput input, .stTextInput input, .stSelectbox > div > div {
    background: #fff !important;
    border: 1.5px solid #c8c0b0 !important;
    border-radius: 3px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.92rem !important;
    color: #1a2e52 !important;
}
.stNumberInput input:focus, .stTextInput input:focus {
    border-color: #1a2e52 !important;
    box-shadow: 0 0 0 2px rgba(26,46,82,0.12) !important;
}

label[data-testid="stWidgetLabel"] p {
    font-family: 'Barlow', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.04em !important;
    text-transform: uppercase !important;
    color: #3a4a6a !important;
}

/* ── Calculate button ── */
.stButton > button {
    background: #1a2e52 !important;
    color: #f4f1ec !important;
    border: none !important;
    border-radius: 3px !important;
    font-family: 'Barlow Condensed', sans-serif !important;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    padding: 0.65rem 2.5rem !important;
    width: 100% !important;
    margin-top: 0.5rem !important;
    transition: background 0.15s ease !important;
}
.stButton > button:hover {
    background: #d4a843 !important;
    color: #1a2e52 !important;
}

/* ── Results card ── */
.result-card {
    background: #fff;
    border: 1.5px solid #c8c0b0;
    border-left: 5px solid #1a2e52;
    border-radius: 4px;
    padding: 1.4rem 1.8rem;
    margin-bottom: 1rem;
    font-family: 'DM Mono', monospace;
}
.result-bar-type {
    font-size: 1.1rem;
    font-weight: 500;
    color: #1a2e52;
    border-bottom: 1px solid #e8e0d4;
    padding-bottom: 0.5rem;
    margin-bottom: 0.8rem;
    letter-spacing: 0.06em;
}
.result-row {
    display: flex;
    justify-content: space-between;
    font-size: 0.83rem;
    padding: 0.2rem 0;
    color: #3a4a6a;
}
.result-row span:last-child {
    font-weight: 500;
    color: #1a2e52;
}
.result-highlight {
    background: #1a2e52;
    color: #f4f1ec !important;
    padding: 0.5rem 0.8rem;
    border-radius: 3px;
    margin-top: 0.8rem;
    display: flex;
    justify-content: space-between;
    font-size: 0.88rem;
    font-weight: 500;
}
.result-highlight span:last-child {
    color: #d4a843 !important;
    font-size: 1.1rem;
}

/* ── Summary totals ── */
.totals-box {
    background: #1a2e52;
    color: #f4f1ec;
    border-radius: 4px;
    padding: 1.4rem 1.8rem;
    margin-top: 1.5rem;
    font-family: 'DM Mono', monospace;
}
.totals-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #d4a843;
    margin-bottom: 0.8rem;
}
.totals-row {
    display: flex;
    justify-content: space-between;
    padding: 0.25rem 0;
    font-size: 0.85rem;
    color: #a8b8d0;
    border-bottom: 1px solid rgba(255,255,255,0.07);
}
.totals-row span:last-child {
    color: #f4f1ec;
    font-weight: 500;
}
.grand-total {
    margin-top: 0.8rem;
    display: flex;
    justify-content: space-between;
    font-size: 1.1rem;
    color: #fff;
    font-weight: 500;
}
.grand-total span:last-child {
    color: #d4a843;
    font-size: 1.3rem;
}

/* ── Error ── */
.error-box {
    background: #fff0f0;
    border: 1.5px solid #e05555;
    border-left: 5px solid #e05555;
    border-radius: 4px;
    padding: 1rem 1.4rem;
    color: #8b1a1a;
    font-family: 'DM Mono', monospace;
    font-size: 0.85rem;
}

/* ── Info pill ── */
.info-pill {
    display: inline-block;
    background: #e8f0ff;
    color: #1a2e52;
    font-family: 'Barlow', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 2px 10px;
    border-radius: 20px;
    margin: 2px;
}

/* ── Checkbox ── */
.stCheckbox label p {
    font-family: 'Barlow', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.92rem !important;
    color: #1a2e52 !important;
    text-transform: none !important;
    letter-spacing: 0 !important;
}

/* Hide Streamlit branding */
#MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  Header
# ─────────────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="header-banner">
    <p class="header-title">Foundation Base Calculator</p>
    <p class="header-sub">Standard bar quantity take-off  ·  12 m bar schedule</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  Input form
# ─────────────────────────────────────────────────────────────────────────────

with st.form("calc_form"):

    # ── Base identification ──────────────────────────────────────────────────
    st.markdown('<p class="section-label">Base identification</p>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        base_name = st.text_input("Base name", value="FB1", placeholder="e.g. FB1")
    with col2:
        shape = st.selectbox("Shape", ["Square", "Rectangle"])

    # ── Dimensions ───────────────────────────────────────────────────────────
    st.markdown('<p class="section-label">Dimensions</p>', unsafe_allow_html=True)

    if shape == "Square":
        col1, col2 = st.columns(2)
        with col1:
            length = st.number_input("Length (m)", min_value=0.1, value=2.5, step=0.05, format="%.3f")
        with col2:
            height = st.number_input("Height / Depth (m)", min_value=0.1, value=0.45, step=0.05, format="%.3f")
        width = length
    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            length = st.number_input("Length (m)", min_value=0.1, value=3.0, step=0.05, format="%.3f")
        with col2:
            width = st.number_input("Width (m)", min_value=0.1, value=2.0, step=0.05, format="%.3f")
        with col3:
            height = st.number_input("Height / Depth (m)", min_value=0.1, value=0.5, step=0.05, format="%.3f")

    # ── Cover & quantity ─────────────────────────────────────────────────────
    st.markdown('<p class="section-label">Cover &amp; Quantity</p>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        nominal_cover = st.number_input("Nominal Cover (mm)", min_value=20, max_value=100, value=50, step=5)
    with col2:
        quantity = st.number_input("Number of identical bases", min_value=1, value=1, step=1)

    # ── Bottom mat ───────────────────────────────────────────────────────────
    st.markdown('<p class="section-label">Bottom mat bars (always required)</p>', unsafe_allow_html=True)
    st.caption("**B1** runs along **length**  ·  **B2** runs along **width**")

    col1, col2 = st.columns(2)
    with col1:
        b1_count = st.number_input("B1 bar count", min_value=1, value=12, step=1)
    with col2:
        b2_count = st.number_input("B2 bar count", min_value=1, value=12, step=1)

    # ── Top mat ──────────────────────────────────────────────────────────────
    st.markdown('<p class="section-label">Top mat bars (optional)</p>', unsafe_allow_html=True)

    has_top = st.checkbox("Include top mat (T1 & T2)", value=False)

    if has_top:
        st.caption("**T1** runs along **length**  ·  **T2** runs along **width**")
        col1, col2 = st.columns(2)
        with col1:
            t1_count = st.number_input("T1 bar count", min_value=1, value=10, step=1)
        with col2:
            t2_count = st.number_input("T2 bar count", min_value=1, value=10, step=1)
    else:
        t1_count = 0
        t2_count = 0

    submitted = st.form_submit_button("▶  Calculate Bar Schedule")


# ─────────────────────────────────────────────────────────────────────────────
#  Results
# ─────────────────────────────────────────────────────────────────────────────

if submitted:
    try:
        data = calculate_foundation_base(
            length=length, width=width, height=height,
            base_name=base_name,
            b1_count=int(b1_count), b2_count=int(b2_count),
            nominal_cover=nominal_cover,
            quantity=int(quantity),
            t1_count=int(t1_count), t2_count=int(t2_count),
        )

        st.markdown('<p class="section-label">Results</p>', unsafe_allow_html=True)

        # Info pills
        pills_html = (
            f'<span class="info-pill">{data["base_name"]}</span>'
            f'<span class="info-pill">{data["shape"]}</span>'
            f'<span class="info-pill">{data["length_m"]} m × {data["width_m"]} m × {data["height_m"]} m</span>'
            f'<span class="info-pill">Cover {data["nominal_cover_mm"]} mm</span>'
            f'<span class="info-pill">Qty {data["quantity"]}</span>'
        )
        st.markdown(pills_html, unsafe_allow_html=True)
        st.write("")

        grand_total = 0

        for bar_type, r in data["bar_results"].items():
            grand_total += r["12 m Bars Total"]
            card = f"""
            <div class="result-card">
                <div class="result-bar-type">{bar_type} — {'Length direction' if bar_type in ('B1','T1') else 'Width direction'}</div>
                <div class="result-row"><span>Bars per base</span><span>{r['Bars per Base']}</span></div>
                <div class="result-row"><span>Run dimension</span><span>{r['Run Direction (m)']} m</span></div>
                <div class="result-row"><span>Unit bar length</span><span>{r['Unit Bar Length (m)']} m</span></div>
                <div class="result-row"><span>Pieces cut per 12 m bar</span><span>{r['Pieces per 12 m Bar']}</span></div>
                <div class="result-row"><span>12 m bars needed per base</span><span>{r['12 m Bars per Base']}</span></div>
                <div class="result-highlight">
                    <span>12 m bars required (×{data['quantity']} bases)</span>
                    <span>{r['12 m Bars Total']} bars</span>
                </div>
            </div>
            """
            st.markdown(card, unsafe_allow_html=True)

        # Totals box
        totals_rows = "".join(
            f'<div class="totals-row"><span>{bt}</span><span>{r["12 m Bars Total"]} bars</span></div>'
            for bt, r in data["bar_results"].items()
        )
        totals_html = f"""
        <div class="totals-box">
            <div class="totals-title">Grand Total — 12 m Standard Bars</div>
            {totals_rows}
            <div class="grand-total">
                <span>TOTAL</span>
                <span>{grand_total} bars</span>
            </div>
        </div>
        """
        st.markdown(totals_html, unsafe_allow_html=True)

        # ── CSV download ─────────────────────────────────────────────────────
        rows = []
        for bt, r in data["bar_results"].items():
            rows.append({
                "Base Name"            : data["base_name"],
                "Bar Type"             : bt,
                "Bars per Base"        : r["Bars per Base"],
                "Unit Bar Length (m)"  : r["Unit Bar Length (m)"],
                "Pieces per 12 m Bar"  : r["Pieces per 12 m Bar"],
                "12 m Bars per Base"   : r["12 m Bars per Base"],
                "Quantity of Bases"    : data["quantity"],
                "12 m Bars Total"      : r["12 m Bars Total"],
            })
        df = pd.DataFrame(rows)
        csv = df.to_csv(index=False).encode("utf-8")

        st.write("")
        st.download_button(
            label="⬇  Download bar schedule as CSV",
            data=csv,
            file_name=f"{base_name}_bar_schedule.csv",
            mime="text/csv",
        )

    except ValueError as e:
        st.markdown(
            f'<div class="error-box">⚠ {e}</div>',
            unsafe_allow_html=True,
        )
