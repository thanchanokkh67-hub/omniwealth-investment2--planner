import os
import random
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from investment_core import (
    PORTFOLIO_MODELS,
    assess_investor_profile,
    calculate_portfolio_metrics,
    check_portfolio_weights,
)

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION & MODERN UI STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="Investment Planner | ทีมอ้วนกลมอารมณ์ดี",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Prompt:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] {
        font-family: 'Prompt', 'Inter', sans-serif;
    }
    .ticker-wrap {
        width: 100%;
        overflow: hidden;
        background: linear-gradient(90deg, #0f172a, #1e3a8a, #0f172a);
        color: #f8fafc;
        padding: 10px 0;
        border-radius: 10px;
        margin-bottom: 1.2rem;
        border: 1px solid #334155;
        white-space: nowrap;
    }
    .ticker-move {
        display: inline-block;
        animation: ticker 38s linear infinite;
        font-size: 0.88rem;
    }
    @keyframes ticker {
        0% { transform: translateX(0%); }
        100% { transform: translateX(-50%); }
    }
    .pos { color: #34d399; font-weight: 700; }
    .neg { color: #f87171; font-weight: 700; }
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 60%, #0284c7 100%);
        color: #ffffff;
        padding: 1.8rem 2.2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.15);
    }
    .risk-alert {
        background-color: rgba(239, 68, 68, 0.10);
        border-left: 5px solid #ef4444;
        padding: 0.95rem 1.2rem;
        border-radius: 10px;
        margin-top: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_assets() -> pd.DataFrame:
    return pd.read_csv("assets_reference.csv")


assets_df = load_assets()

if "custom_weights" not in st.session_state:
    st.session_state.custom_weights = dict(
        PORTFOLIO_MODELS["พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)"]["weights"]
    )

# ---------------------------------------------------------
# 2. LIVE REAL-TIME TICKER BAR
# ---------------------------------------------------------
rng_live = random.Random(2026)
ticker_chunks = []
for _, row in assets_df.iterrows():
    pct = round(rng_live.uniform(-2.65, 3.35), 2)
    cls = "pos" if pct >= 0 else "neg"
    sign = "+" if pct >= 0 else ""
    ticker_chunks.append(
        f"<span><strong>{row['ticker']}</strong> ({row['sub_category'].split(' (')[0]}): "
        f"<span class='{cls}'>{sign}{pct}%</span></span>"
    )
ticker_html = " &nbsp;&nbsp;|&nbsp;&nbsp; ".join(ticker_chunks * 2)
st.markdown(
    f'<div class="ticker-wrap"><div class="ticker-move">{ticker_html}</div></div>',
    unsafe_allow_html=True,
)

# Hero Banner
st.markdown(
    """
    <div class="hero-banner">
        <span style="background:rgba(255,255,255,0.18); padding:4px 12px; border-radius:999px; font-size:0.8rem;">
            โครงงานเรื่อง การวางแผนการลงทุนในสินทรัพย์ทางการเงินและสินทรัพย์ทางเลือก • ทีมอ้วนกลมอารมณ์ดี
        </span>
        <h1 style="margin:0.6rem 0 0.4rem; font-size:1.85rem;">
            📊 ระบบวิเคราะห์และจำลองการจัดพอร์ตการลงทุนครบวงจร
        </h1>
        <p style="margin:0; opacity:0.92; font-size:0.95rem;">
            ศึกษาผลตอบแทน ความเสี่ยง สภาพคล่อง และทดลองจัดสรรเงินลงทุนในสินทรัพย์ทางการเงิน (อนุพันธ์ ตราสารหนี้ ตราสารทุน อสังหาฯ กองทุนรวม คริปโตฯ) และสินทรัพย์ทางเลือก (ทองคำ น้ำมัน พระเครื่อง นาฬิกา เครื่องประดับ)
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 3. SIDEBAR: INVESTOR RISK ASSESSMENT & 3 PORTFOLIOS
# ---------------------------------------------------------
with st.sidebar:
    st.header("🧭 แบบประเมินความเสี่ยงนักลงทุน")
    age = st.slider("1. อายุปัจจุบันของคุณ (ปี)", 18, 75, 25)
    horizon = st.slider("2. ระยะเวลาที่สามารถลงทุนต่อเนื่อง (ปี)", 1, 25, 5)
    reaction = st.selectbox(
        "3. หากพอร์ตปรับตัวลดลง 15% คุณจะทำอย่างไร?",
        options=[
            (1, "ขายออกทันทีเพื่อรักษาเงินต้นที่เหลือ"),
            (2, "ถือรอดูสถานการณ์และประเมินข้อมูล"),
            (3, "มองเป็นโอกาสทยอยลงทุนเพิ่ม"),
        ],
        index=1,
        format_func=lambda x: x[1],
    )[0]
    goal = st.selectbox(
        "4. เป้าหมายหลักของการลงทุนครั้งนี้",
        options=[
            (1, "เน้นความปลอดภัย รักษาเงินต้น"),
            (2, "สร้างสมดุล เติบโตชนะเงินเฟ้อ"),
            (3, "เน้นผลตอบแทนสูงสุดในระยะยาว"),
        ],
        index=1,
        format_func=lambda x: x[1],
    )[0]

    rec_model_name = assess_investor_profile(age, horizon, reaction, goal)
    rec_model_data = PORTFOLIO_MODELS[rec_model_name]
    rec_metrics = calculate_portfolio_metrics(assets_df, rec_model_data["weights"], 100000.0, 5)

    st.divider()
    st.subheader("🎯 พอร์ตการลงทุนที่เหมาะสมกับคุณ")
    st.success(f"**{rec_model_name}**")
    st.caption(rec_model_data["description"])

    st.markdown(
        f"""
        <div class="risk-alert">
            <strong>⚠️ ความเสี่ยงย้อนหลัง (Maximum Drawdown):</strong><br/>
            แผนนี้เคยลดลงมากสุด <strong>{rec_metrics['max_drawdown_pct']:.1f}%</strong>
            หากลงทุน 100,000 บาท อาจเห็นมูลค่าเงินลงทุนเหลือต่ำสุดประมาณ
            <strong>{rec_metrics['min_remaining_value']:,.0f} บาท</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("📥 นำพอร์ตนี้ไปทดลองปรับสัดส่วน", use_container_width=True):
        st.session_state.custom_weights = dict(rec_model_data["weights"])
        st.rerun()

# ---------------------------------------------------------
# 4. MAIN TABS (6 CORE MODULES)
# ---------------------------------------------------------
tab_search, tab_sandbox, tab_models, tab_compare, tab_export, tab_team = st.tabs([
    "🔍 ค้นหาสินทรัพย์ทุกชนิดแบบเรียลไทม์",
    "🧪 ทดลองจัดพอร์ตการลงทุน (Sandbox)",
    "📂 ตัวอย่างพอร์ต 3 ระดับความเสี่ยง",
    "📊 เปรียบเทียบผลตอบแทน vs ความเสี่ยง",
    "💾 ส่งออกรายงาน (outputs)",
    "👥 ข้อมูลโครงงานและทีมผู้จัดทำ",
])

# === TAB 1: REAL-TIME SEARCH ACROSS ALL ASSETS ===
with tab_search:
    st.subheader("ค้นหาและวิเคราะห์สินทรัพย์ทางการเงินและสินทรัพย์ทางเลือกทุกประเภท")
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        q_text = st.text_input(
            "พิมพ์ชื่อสินทรัพย์ รหัส หรือหมวดหมู่ (เช่น SET50, พันธบัตร, อนุพันธ์, ทองคำ, น้ำมัน, คริปโต, พระเครื่อง, นาฬิกา, เพชร)",
            placeholder="ค้นหาสินทรัพย์ทุกชนิดแบบเรียลไทม์...",
        )
    with c2:
        selected_sub = st.selectbox(
            "กรองตามประเภทสินทรัพย์",
            ["ทั้งหมด (All)"] + list(assets_df["sub_category"].unique()),
        )
    with c3:
        sort_opt = st.selectbox(
            "เรียงลำดับตาม",
            ["ผลตอบแทนคาดหวัง (สูง -> ต่ำ)", "ความผันผวน (ต่ำ -> สูง)", "เงินลงทุนขั้นต่ำ (น้อย -> มาก)"],
        )

    view_df = assets_df.copy()
    if selected_sub != "ทั้งหมด (All)":
        view_df = view_df[view_df["sub_category"] == selected_sub]

    if q_text.strip():
        q_low = q_text.strip().lower()
        cond = (
            view_df["ticker"].str.lower().str.contains(q_low, regex=False)
            | view_df["name"].str.lower().str.contains(q_low, regex=False)
            | view_df["sub_category"].str.lower().str.contains(q_low, regex=False)
            | view_df["description"].str.lower().str.contains(q_low, regex=False)
        )
        view_df = view_df[cond]

    if sort_opt == "ผลตอบแทนคาดหวัง (สูง -> ต่ำ)":
        view_df = view_df.sort_values("expected_return", ascending=False)
    elif sort_opt == "ความผันผวน (ต่ำ -> สูง)":
        view_df = view_df.sort_values("volatility", ascending=True)
    else:
        view_df = view_df.sort_values("min_capital", ascending=True)

    st.caption(f"แสดงข้อมูลทั้งหมด **{len(view_df)}** รายการ")
    st.dataframe(
        view_df[[
            "ticker", "name", "sub_category", "expected_return", "volatility",
            "max_drawdown", "liquidity", "min_capital", "valuation_metric"
        ]].rename(columns={
            "ticker": "รหัสสินทรัพย์",
            "name": "ชื่อสินทรัพย์",
            "sub_category": "หมวดหมู่สินทรัพย์",
            "expected_return": "ผลตอบแทนคาดหวัง/ปี (%)",
            "volatility": "ความผันผวน/ปี (%)",
            "max_drawdown": "Max Drawdown (%)",
            "liquidity": "สภาพคล่อง",
            "min_capital": "เงินลงทุนขั้นต่ำ (บาท)",
            "valuation_metric": "เกณฑ์ประเมินมูลค่า",
        }),
        use_container_width=True,
        hide_index=True,
    )

    if len(view_df) > 0:
        add_c1, add_c2 = st.columns([3, 1])
        with add_c1:
            pick_ticker = st.selectbox(
                "เลือกสินทรัพย์เพื่อเพิ่มเข้าสู่พอร์ตทดลอง",
                options=view_df["ticker"].tolist(),
                format_func=lambda t: f"{t} — {view_df.loc[view_df['ticker'] == t, 'name'].values[0]}",
            )
        with add_c2:
            st.write("")
            st.write("")
            if st.button("➕ เพิ่มเข้าพอร์ตทดลอง", use_container_width=True):
                if pick_ticker not in st.session_state.custom_weights:
                    st.session_state.custom_weights[pick_ticker] = 10.0
                    st.toast(f"เพิ่ม {pick_ticker} เข้าสู่พอร์ตทดลองเรียบร้อยแล้ว!")
                else:
                    st.warning(f"{pick_ticker} มีอยู่ในพอร์ตทดลองแล้ว")

# === TAB 2: EXPERIMENTAL PORTFOLIO SANDBOX ===
with tab_sandbox:
    st.subheader("🧪 ทดลองจำลองการจัดสรรเงินลงทุน (Experimental Portfolio Allocation)")
    col_left, col_right = st.columns([1.1, 1.2])

    with col_left:
        capital = st.number_input(
            "กำหนดเงินลงทุนเริ่มต้น (บาท)", min_value=1000, max_value=100000000, value=100000, step=10000
        )
        invest_years = st.slider("ระยะเวลาจำลองการเติบโต (ปี)", 1, 20, 5)
        st.markdown("**ปรับสัดส่วนสินทรัพย์ในพอร์ต (ผลรวมต้องเท่ากับ 100.0%):**")

        new_w_dict = {}
        remove_list = []
        for t_code, w_pct in list(st.session_state.custom_weights.items()):
            a_name = assets_df.loc[assets_df["ticker"] == t_code, "name"].values[0]
            s_c1, s_c2 = st.columns([4, 1])
            with s_c1:
                val = st.slider(
                    f"{t_code} ({a_name})",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(w_pct),
                    step=1.0,
                    key=f"sb_{t_code}",
                )
                new_w_dict[t_code] = val
            with s_c2:
                st.write("")
                if st.button("🗑️", key=f"rm_{t_code}", help="นำออกจากพอร์ต"):
                    remove_list.append(t_code)

        if remove_list:
            for item in remove_list:
                st.session_state.custom_weights.pop(item, None)
            st.rerun()

        st.session_state.custom_weights = new_w_dict

        b1, b2 = st.columns(2)
        with b1:
            if st.button("⚖️ ปรับสัดส่วนอัตโนมัติให้ครบ 100%", use_container_width=True):
                s_tot = sum(st.session_state.custom_weights.values())
                if s_tot > 0:
                    norm_w = {
                        k: round((v / s_tot) * 100.0, 1)
                        for k, v in st.session_state.custom_weights.items()
                    }
                    first_key = next(iter(norm_w))
                    norm_w[first_key] = round(norm_w[first_key] + (100.0 - sum(norm_w.values())), 1)
                    st.session_state.custom_weights = norm_w
                    st.rerun()
        with b2:
            if st.button("🔄 รีเซ็ตเป็นพอร์ตสมดุล", use_container_width=True):
                st.session_state.custom_weights = dict(
                    PORTFOLIO_MODELS["พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)"]["weights"]
                )
                st.rerun()

    with col_right:
        is_ok, tot_pct, status_msg = check_portfolio_weights(st.session_state.custom_weights)
        if not is_ok:
            st.error(f"❌ {status_msg}")
        else:
            st.success(f"✅ {status_msg}")
            metrics = calculate_portfolio_metrics(
                assets_df, st.session_state.custom_weights, capital, invest_years
            )

            k1, k2, k3 = st.columns(3)
            k1.metric("ผลตอบแทนคาดหวัง/ปี", f"+{metrics['expected_return_pct']:.2f}%")
            k2.metric("ความผันผวนพอร์ต/ปี", f"{metrics['volatility_pct']:.2f}%")
            k3.metric("Return / Risk Ratio", f"{metrics['return_per_risk']:.2f}")

            st.markdown(
                f"""
                <div class="risk-alert">
                    <strong>⚠️ ความเสี่ยงย้อนหลัง (Maximum Drawdown):</strong><br/>
                    แผนนี้เคยลดลงมากสุด <strong>{metrics['max_drawdown_pct']:.1f}%</strong>
                    หากลงทุน {capital:,.0f} บาท อาจเห็นมูลค่าเงินลงทุนเหลือต่ำสุดประมาณ
                    <strong>{metrics['min_remaining_value']:,.0f} บาท</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

            fig_donut = px.pie(
                names=list(st.session_state.custom_weights.keys()),
                values=list(st.session_state.custom_weights.values()),
                hole=0.45,
                title="สัดส่วนการจัดสรรเงินลงทุน (Asset Allocation)",
            )
            fig_donut.update_layout(height=290, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_donut, use_container_width=True)

            df_growth = pd.DataFrame({
                "ปีที่": [f"ปีที่ {y}" for y in metrics["years"]],
                "มูลค่าเงินลงทุนสะสม (บาท)": metrics["wealth_projection"],
            })
            fig_line = px.line(
                df_growth,
                x="ปีที่",
                y="มูลค่าเงินลงทุนสะสม (บาท)",
                markers=True,
                title=f"แนวโน้มการเติบโตของเงินลงทุน {capital:,.0f} บาท ในระยะเวลา {invest_years} ปี",
            )
            fig_line.update_layout(height=280, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_line, use_container_width=True)

# === TAB 3: 3 STANDARD PORTFOLIO MODELS (SECTION 5.3) ===
with tab_models:
    st.subheader("📂 ตัวอย่างพอร์ตการลงทุน 3 รูปแบบตามระดับความเสี่ยง")
    cols_m = st.columns(3)
    for idx, (p_title, p_info) in enumerate(PORTFOLIO_MODELS.items()):
        p_met = calculate_portfolio_metrics(assets_df, p_info["weights"], 100000.0, 5)
        with cols_m[idx]:
            st.markdown(f"### {p_title}")
            st.info(p_info["description"])
            st.metric("ผลตอบแทนคาดหวัง/ปี", f"+{p_met['expected_return_pct']:.2f}%")
            st.metric("ความผันผวน/ปี", f"{p_met['volatility_pct']:.2f}%")
            st.warning(
                f"ลดลงสูงสุด (MDD): **{p_met['max_drawdown_pct']:.1f}%** "
                f"(เหลือต่ำสุด ~{p_met['min_remaining_value']:,.0f} บาท จาก 100,000 บาท)"
            )
            w_df = pd.DataFrame({
                "สินทรัพย์": list(p_info["weights"].keys()),
                "สัดส่วน (%)": list(p_info["weights"].values()),
            })
            st.dataframe(w_df, use_container_width=True, hide_index=True)

# === TAB 4: RISK VS RETURN VISUALIZATION ===
with tab_compare:
    st.subheader("📊 เปรียบเทียบผลตอบแทนและความเสี่ยงของสินทรัพย์ทุกประเภท")
    fig_scatter = px.scatter(
        assets_df,
        x="volatility",
        y="expected_return",
        color="sub_category",
        size="expected_return",
        hover_name="name",
        labels={
            "volatility": "ความผันผวนต่อปี (%)",
            "expected_return": "ผลตอบแทนคาดหวังต่อปี (%)",
            "sub_category": "ประเภทสินทรัพย์",
        },
        title="แผนภาพความเสี่ยงและผลตอบแทน (Risk-Return Trade-off Map)",
    )
    fig_scatter.update_layout(height=440)
    st.plotly_chart(fig_scatter, use_container_width=True)

    grp_df = (
        assets_df.groupby("sub_category", as_index=False)
        .agg({"expected_return": "mean", "volatility": "mean", "max_drawdown": "mean"})
        .round(2)
    )
    fig_bar = go.Figure(data=[
        go.Bar(name="ผลตอบแทนเฉลี่ย/ปี (%)", x=grp_df["sub_category"], y=grp_df["expected_return"], marker_color="#2563eb"),
        go.Bar(name="ความผันผวนเฉลี่ย/ปี (%)", x=grp_df["sub_category"], y=grp_df["volatility"], marker_color="#f59e0b"),
    ])
    fig_bar.update_layout(barmode="group", title="เปรียบเทียบค่าเฉลี่ยรายหมวดหมู่สินทรัพย์", height=380)
    st.plotly_chart(fig_bar, use_container_width=True)

# === TAB 5: EXPORT TO OUTPUTS FOLDER ===
with tab_export:
    st.subheader("💾 ส่งออกรายงานแผนการลงทุนลงโฟลเดอร์ outputs/")
    st.write("สามารถส่งออกสรุปแผนการลงทุนและตารางวิเคราะห์สินทรัพย์เป็นไฟล์ CSV เพื่อนำไปใช้งานต่อใน Excel หรือรายงานได้ทันที")

    summary_rows = []
    for t_k, w_v in st.session_state.custom_weights.items():
        r_info = assets_df[assets_df["ticker"] == t_k].iloc[0]
        summary_rows.append({
            "Ticker": t_k,
            "Asset_Name": r_info["name"],
            "Category": r_info["sub_category"],
            "Allocation_Pct": w_v,
            "Expected_Return_Pct": r_info["expected_return"],
            "Volatility_Pct": r_info["volatility"],
            "Liquidity": r_info["liquidity"],
        })
    export_df = pd.DataFrame(summary_rows)
    st.dataframe(export_df, use_container_width=True, hide_index=True)

    csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
    if st.button("📁 บันทึกไฟล์ลงโฟลเดอร์ outputs/portfolio_summary.csv"):
        os.makedirs("outputs", exist_ok=True)
        export_df.to_csv("outputs/portfolio_summary.csv", index=False, encoding="utf-8-sig")
        st.success("บันทึกไฟล์ outputs/portfolio_summary.csv สำเร็จเรียบร้อย!")

    st.download_button(
        label="⬇️ ดาวน์โหลดรายงานพอร์ตการลงทุน (CSV)",
        data=csv_bytes,
        file_name="portfolio_summary_อ้วนกลมอารมณ์ดี.csv",
        mime="text/csv",
    )

# === TAB 6: PROJECT PROPOSAL & TEAM INFO ===
with tab_team:
    st.subheader("👥 โครงร่างโครงงานและคณะผู้จัดทำ")
    st.markdown(
        """
        * **ชื่อโครงงาน:** การวางแผนการลงทุนในสินทรัพย์ทางการเงินและสินทรัพย์ทางเลือก *(Investment Planning in Financial Assets and Alternative Investments)*
        * **ชื่อทีม:** **อ้วนกลมอารมณ์ดี**
        * **แนวคิดของทีม:** *เรียนรู้การลงทุนอย่างมีความรู้ วางแผนอย่างมีเป้าหมาย และสร้างความมั่งคั่งในระยะยาว*

        #### รายชื่อสมาชิกในทีม
        1. **นาย ธรรย์ชนก คุณฟอง** (รหัสนักศึกษา 6703591)
        2. **นาย ศิวกร ตุมกา** (รหัสนักศึกษา 6701361)
        3. **นาย ชัยวัฒน์ พลสูงเนิน** (รหัสนักศึกษา 6704474)

        #### ขอบเขตสินทรัพย์ที่ศึกษาในโครงงาน
        * **สินทรัพย์ทางการเงินและการลงทุนทั่วไป:** อนุพันธ์ (Derivatives), ตราสารหนี้ (Fixed Income), ตราสารทุน (Equity), อสังหาริมทรัพย์ (Real Estate), กองทุนรวม (Mutual Funds) และคริปโตเคอร์เรนซี (Cryptocurrency)
        * **สินทรัพย์ทางเลือก (Alternative Investments):** ทองคำ, น้ำมัน, คริปโตเคอร์เรนซี, อสังหาริมทรัพย์, พระเครื่อง, นาฬิกา และเครื่องประดับ (Jewelry)
        """
    )

# ---------------------------------------------------------
# 5. DISCLAIMER FOOTER
# ---------------------------------------------------------
st.divider()
st.caption(
    "⚠️ **หมายเหตุและคำเตือน (Disclaimer):** โครงงานนี้จัดทำโดย **ทีมอ้วนกลมอารมณ์ดี** เพื่อการศึกษาข้อมูลและจำลองการจัดพอร์ตการลงทุนเท่านั้น "
    "ข้อมูลผลตอบแทนและความเสี่ยงเป็นข้อมูลจำลองเพื่อการเรียนรู้ ไม่มีการนำเงินจริงไปลงทุน และไม่ใช่คำแนะนำในการลงทุนจริง"
)
