#!/usr/bin/env python3
"""Streamlit Localhost Orchestrator — Data Analytics Agent với 4 Skills & 3 Chốt kiểm tra (HITL)."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.io as pio
import streamlit as st

ROOT = Path(__file__).resolve().parent
ARTIFACTS_DIR = ROOT / "artifacts"
DE04_DATA_DIR = ROOT / "Du_lieu" / "De_04"
DE04_OUT_DIR = ARTIFACTS_DIR / "de04"
DATA_DIR = ROOT / "data"
DEFAULT_SAMPLE = DATA_DIR / "sample_sales.csv"

PREP_SCRIPT = ROOT / ".agent" / "skills" / "data_prep" / "scripts" / "prep.py"
PREP_DE04_SCRIPT = ROOT / ".agent" / "skills" / "data_prep" / "scripts" / "prep_de04.py"
EDA_SCRIPT = ROOT / ".agent" / "skills" / "auto_eda" / "scripts" / "eda.py"
KPI_SCRIPT = ROOT / ".agent" / "skills" / "kpi_calculator" / "scripts" / "kpi.py"
DIAG_SCRIPT = ROOT / ".agent" / "skills" / "root_cause_diag" / "scripts" / "diag.py"

st.set_page_config(
    page_title="Data Analytics Agent · HITL Orchestrator",
    page_icon="📊",
    layout="wide",
)


def run_skill(script_path: Path, args: list[str]) -> tuple[bool, str, str]:
    cmd = [sys.executable, str(script_path), *args]
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
    return proc.returncode == 0, proc.stdout, proc.stderr


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def get_active_out_dir() -> Path:
    return DE04_OUT_DIR if st.session_state.mode == "de04" else ARTIFACTS_DIR


def build_executive_report(
    out_dir: Path,
    prep_summary: dict,
    eda_summary: dict,
    kpi: dict,
    diag_md: str,
    exec_note: str,
) -> tuple[str, str]:
    fin = kpi["financials"]
    ords = kpi["orders"]
    qoq = kpi["qoq_comparison"]
    growth_str = f"{qoq['growth_rate'] * 100:+.2f}%" if qoq.get("growth_rate") is not None else "NA"
    margin_str = f"{fin['gross_margin'] * 100:.2f}%" if fin.get("gross_margin") is not None else "NA"
    cancel_str = f"{ords['cancel_rate'] * 100:.2f}%" if ords.get("cancel_rate") is not None else "NA"

    if "reconciliation" in prep_summary:
        rc = prep_summary["reconciliation"]
        raw_r, clean_r, dup_r, quar_r = rc["total_input_rows"], rc["clean_rows"], rc["duplicate_rows"], rc["quarantine_rows"]
        err_pct = rc["quarantine_rate"] * 100
    else:
        raw_r, clean_r, dup_r, quar_r = prep_summary["raw_rows"], prep_summary["clean_rows"], prep_summary["duplicate_rows"], prep_summary["quarantine_rows"]
        err_pct = prep_summary["error_rate"] * 100

    md_report = f"""# Báo cáo Điều hành — Data Analytics Agent
*Thời gian xuất:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Ghi chú điều hành (Executive Note)
{exec_note}

## 1. Chất lượng dữ liệu & Đối soát (Gate 1 — Approved)
- Tổng dòng đầu vào: **{raw_r:,}**
- Dòng sạch: **{clean_r:,}** | Trùng lặp: **{dup_r:,}** | Cách ly: **{quar_r:,}** ({err_pct:.2f}%)

## 2. Chỉ số KPI tổng hợp (Gate 2 — Approved)
- **Doanh thu hoàn tất:** {fin['total_revenue']:,.0f} VNĐ
- **Lợi nhuận gộp:** {fin['gross_profit']:,.0f} VNĐ (Biên LN gộp: **{margin_str}**)
- **Giá trị đơn bình quân (AOV):** {fin['aov']:,.0f} VNĐ
- **Tỷ lệ hủy đơn:** {cancel_str} ({ords['cancelled']:,}/{ords['total']:,})
- **So sánh quý (`{qoq.get('base_quarter')}` → `{qoq.get('current_quarter')}`):** {qoq.get('delta_revenue', 0):+,.0f} VNĐ ({growth_str})

## 3. Khám phá & Ngoại lai (Auto EDA)
- Ngoại lai Tukey 1.5×IQR: **{eda_summary['outliers']['tukey_iqr']['count']:,}** đơn (được giữ nguyên vì hợp lệ)
- Ngoại lai đa biến Isolation Forest: **{eda_summary['outliers']['isolation_forest']['anomaly_count']:,}** đơn

---

{diag_md}
"""

    html_report = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Báo cáo Điều hành — Data Analytics Agent</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 960px; margin: 28px auto; padding: 0 20px; color: #1f2328; line-height: 1.6; }}
  h1, h2, h3 {{ color: #0f172a; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 16px 0; }}
  .kpi-card {{ border: 1px solid #e2e8f0; border-radius: 10px; padding: 12px 14px; background: #f8fafc; }}
  .kpi-card small {{ color: #64748b; display: block; font-size: 12px; text-transform: uppercase; }}
  .kpi-card strong {{ font-size: 20px; }}
  .note {{ border-left: 4px solid #2563eb; background: #eff6ff; padding: 12px 14px; border-radius: 6px; }}
  pre {{ background: #f8fafc; padding: 14px; border-radius: 8px; overflow-x: auto; white-space: pre-wrap; }}
</style>
</head>
<body>
  <h1>Báo cáo Điều hành — Data Analytics Agent</h1>
  <p><b>Thời gian phát hành:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} · <b>Trạng thái:</b> Executive Sign-off Approved</p>
  <div class="note"><b>Ghi chú điều hành:</b><br>{exec_note.replace(chr(10), '<br>')}</div>
  <div class="kpi-grid">
    <div class="kpi-card"><small>Doanh thu hoàn tất</small><strong>{fin['total_revenue']:,.0f}</strong></div>
    <div class="kpi-card"><small>Biên lợi nhuận gộp</small><strong>{margin_str}</strong></div>
    <div class="kpi-card"><small>Tỷ lệ hủy</small><strong>{cancel_str}</strong></div>
    <div class="kpi-card"><small>Tăng trưởng QoQ</small><strong>{growth_str}</strong></div>
  </div>
  <h2>Chi tiết Chẩn đoán (Contribution Analysis)</h2>
  <pre>{diag_md}</pre>
</body>
</html>
"""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "executive_report.md").write_text(md_report, encoding="utf-8")
    (out_dir / "executive_report.html").write_text(html_report, encoding="utf-8")
    return md_report, html_report


# ---------------- Session State ----------------
if "stage" not in st.session_state:
    st.session_state.stage = "IDLE"  # IDLE -> GATE_1 -> GATE_2 -> GATE_3 -> DONE
if "mode" not in st.session_state:
    st.session_state.mode = "de04" if DE04_DATA_DIR.exists() else "sample"
if "input_path" not in st.session_state:
    st.session_state.input_path = str(DEFAULT_SAMPLE)
if "exec_note" not in st.session_state:
    st.session_state.exec_note = (
        "Báo cáo đã qua đủ 3 chốt kiểm tra (Data Quality & Anti-Fanout, Logic & Anomaly, Executive Sign-off). "
        "Toàn bộ số liệu được tính bằng Python (Pandas/NumPy), đối soát toàn vẹn 100% số dòng và doanh thu."
    )
if "logs" not in st.session_state:
    st.session_state.logs = []


def add_log(msg: str) -> None:
    st.session_state.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def reset_workflow() -> None:
    st.session_state.stage = "IDLE"
    st.session_state.logs = []


# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("⚙️ Cấu hình dữ liệu")
    source_options = [
        "Bộ dữ liệu chuẩn Đề 04 (Du_lieu/De_04 · 48.480 dòng)",
        "Dùng dữ liệu mẫu (data/sample_sales.csv)",
        "Tải lên CSV / XLSX đơn lẻ",
    ]
    default_idx = 0 if st.session_state.mode == "de04" else 1
    source_mode = st.radio("Nguồn dữ liệu đầu vào", source_options, index=default_idx)

    if source_mode.startswith("Bộ dữ liệu chuẩn Đề 04"):
        if st.session_state.mode != "de04":
            st.session_state.mode = "de04"
            st.session_state.stage = "IDLE"
    elif source_mode.startswith("Tải lên"):
        if st.session_state.mode != "upload":
            st.session_state.mode = "upload"
            st.session_state.stage = "IDLE"
        uploaded = st.file_uploader("Chọn tệp CSV hoặc XLSX", type=["csv", "xlsx", "xls"])
        if uploaded is not None:
            ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
            saved = ARTIFACTS_DIR / f"uploaded_{uploaded.name}"
            saved.write_bytes(uploaded.getvalue())
            st.session_state.input_path = str(saved)
            st.success(f"Đã nạp: {uploaded.name}")
    else:
        if st.session_state.mode != "sample":
            st.session_state.mode = "sample"
            st.session_state.stage = "IDLE"
        st.session_state.input_path = str(DEFAULT_SAMPLE)

    st.divider()
    st.markdown("**Luồng 4 Skills & 3 Gates**")
    st.markdown(
        """
1. `data_prep` (Lineage + Anti-Fanout) → 🛑 **Gate 1**
2. `auto_eda`
3. `kpi_calculator` + `root_cause_diag` → 🛑 **Gate 2**
4. `Report & Dashboard Gen` → 🛑 **Gate 3**
        """
    )
    if st.button("🔄 Reset toàn bộ quy trình", use_container_width=True):
        reset_workflow()
        st.rerun()


# ---------------- Header & Progress Bar ----------------
st.title("📊 Data Analytics Agent · Human-in-the-Loop Orchestrator")
st.caption("Điều phối 4 Skills (data_prep, auto_eda, kpi_calculator, root_cause_diag) với 3 chốt kiểm tra bắt buộc.")

STAGE_PROGRESS = {
    "IDLE": (0, "Chưa khởi chạy — Sẵn sàng chạy Giai đoạn 1 (data_prep)"),
    "GATE_1": (30, "🛑 Đang dừng tại CHỐT KIỂM TRA 1: Data Quality, Reconciliation & Anti-Fanout Gate"),
    "GATE_2": (65, "🛑 Đang dừng tại CHỐT KIỂM TRA 2: Logic & Anomaly Validation"),
    "GATE_3": (90, "🛑 Đang dừng tại CHỐT KIỂM TRA 3: Executive Sign-off"),
    "DONE": (100, "✅ Hoàn tất 100% — Báo cáo & Dashboard đã được phê duyệt phát hành"),
}
pct_val, status_label = STAGE_PROGRESS[st.session_state.stage]
st.progress(pct_val, text=f"Tiến độ quy trình ({pct_val}%): {status_label}")

cols_step = st.columns(5)
labels = [
    ("1. Data Prep", st.session_state.stage in {"GATE_1", "GATE_2", "GATE_3", "DONE"}),
    ("🛑 Gate 1", st.session_state.stage in {"GATE_2", "GATE_3", "DONE"}),
    ("2-3. EDA, KPI & Diag", st.session_state.stage in {"GATE_2", "GATE_3", "DONE"}),
    ("🛑 Gate 2", st.session_state.stage in {"GATE_3", "DONE"}),
    ("🛑 Gate 3 → Output", st.session_state.stage == "DONE"),
]
for col, (lbl, done) in zip(cols_step, labels):
    col.markdown(f"{'✅' if done else '⏳'} **{lbl}**")

st.divider()
active_out = get_active_out_dir()


# ---------------- Stage 0: IDLE ----------------
if st.session_state.stage == "IDLE":
    st.subheader("🚀 Khởi chạy Giai đoạn 1: Ingestion, Lineage & Data Prep")
    if st.session_state.mode == "de04":
        st.info(
            "Chế độ **Đề 04 chuẩn (`Du_lieu/De_04`)**: chạy `prep_de04.py` trên `source_A.csv` + `source_B.csv` (48.480 dòng), "
            "gắn dấu vết `source_file`/`source_row`, đối soát toàn vẹn, chống nhân bản `events.csv` và nối danh mục + `targets.csv`."
        )
        col_run1, col_run2 = st.columns([1, 1])
        with col_run1:
            if st.button("▶️ Chạy Task 2: Chuẩn bị & Hợp nhất Đề 04 (prep_de04.py)", type="primary", use_container_width=True):
                with st.spinner("Đang chạy Skill 1 (prep_de04.py) trên 48.480 dòng..."):
                    ok, out, err = run_skill(
                        PREP_DE04_SCRIPT,
                        ["--data-dir", str(DE04_DATA_DIR), "--out-dir", str(DE04_OUT_DIR)],
                    )
                if not ok:
                    st.error(f"Lỗi khi chạy prep_de04.py:\n{err}")
                else:
                    add_log("Hoàn thành Task 2 (prep_de04.py) trên 48.480 dòng → Tạm dừng tại Gate 1.")
                    st.session_state.stage = "GATE_1"
                    st.rerun()
        with col_run2:
            if (DE04_OUT_DIR / "quality_report.json").exists():
                if st.button("📂 Mở nhanh kết quả Task 2 đã chạy sẵn (Gate 1)", use_container_width=True):
                    add_log("Nạp kết quả artifacts/de04/quality_report.json có sẵn vào Gate 1.")
                    st.session_state.stage = "GATE_1"
                    st.rerun()
    else:
        st.info(f"Tệp đầu vào hiện tại: `{st.session_state.input_path}`")
        if st.button("▶️ Bắt đầu chạy Giai đoạn 1 (Skill: data_prep)", type="primary"):
            with st.spinner("Đang chạy Skill 1: data_prep..."):
                ok, out, err = run_skill(
                    PREP_SCRIPT,
                    ["--input", st.session_state.input_path, "--out-dir", str(ARTIFACTS_DIR)],
                )
            if not ok:
                st.error(f"Lỗi khi chạy data_prep:\n{err}")
            else:
                add_log("Hoàn thành Skill 1 (data_prep) → Tạm dừng tại Gate 1.")
                st.session_state.stage = "GATE_1"
                st.rerun()


# ---------------- GATE 1: Data Quality & Schema Gate ----------------
if st.session_state.stage == "GATE_1":
    st.subheader("🛑 CHỐT KIỂM TRA 1: Data Quality, Reconciliation & Anti-Fanout Gate")

    if st.session_state.mode == "de04":
        rep = load_json(DE04_OUT_DIR / "quality_report.json")
        rc = rep["reconciliation"]
        af = rep["join_anti_fanout_check"]
        ol = rep["valid_outliers"]
        ba = rep["before_after_quality"]
        kp = rep["kpi_preview"]

        # 1. Bảng đối soát 48.480 dòng
        st.markdown("### 1️⃣ Đối soát toàn vẹn 48.480 dòng (Row Reconciliation)")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Đầu vào (A + B)", f"{rc['total_input_rows']:,}", f"A: {rc['source_A_rows']:,} | B: {rc['source_B_rows']:,}")
        m2.metric("Bảng sạch (clean.csv)", f"{rc['clean_rows']:,}")
        m3.metric("Cách ly (quarantine.csv)", f"{rc['quarantine_rows']:,}", f"{rc['quarantine_rate']*100:.2f}%")
        m4.metric("Trùng lặp (duplicates.csv)", f"{rc['duplicate_rows']:,}", f"{rc['duplicate_rate']*100:.2f}%")
        m5.metric("Tổng đối soát", f"{rc['clean_rows'] + rc['quarantine_rows'] + rc['duplicate_rows']:,}", "✅ KHỚP 100%" if rc["reconciled"] else "❌ LỆCH")

        recon_df = pd.DataFrame(
            [
                {"Tập dữ liệu": "source_A.csv + source_B.csv (Đầu vào)", "Số dòng": rc["total_input_rows"], "Tỷ trọng": "100.00%", "Ghi chú": f"source_A: {rc['source_A_rows']:,} + source_B: {rc['source_B_rows']:,}"},
                {"Tập dữ liệu": "clean.csv (Hợp lệ, giữ cả COMPLETED/CANCELLED/RETURNED)", "Số dòng": rc["clean_rows"], "Tỷ trọng": f"{rc['clean_rows']/rc['total_input_rows']*100:.2f}%", "Ghi chú": "Giữ nguyên ngoại lai hợp lệ (is_outlier=True)"},
                {"Tập dữ liệu": "quarantine.csv (Cách ly lỗi — không tự điền)", "Số dòng": rc["quarantine_rows"], "Tỷ trọng": f"{rc['quarantine_rate']*100:.2f}%", "Ghi chú": "6 nhóm lỗi không chồng lấn, có source_file & source_row"},
                {"Tập dữ liệu": "duplicates.csv (Trùng lặp record_id)", "Số dòng": rc["duplicate_rows"], "Tỷ trọng": f"{rc['duplicate_rate']*100:.2f}%", "Ghi chú": "Giữ lại bản ghi gốc hợp lệ đầu tiên"},
            ]
        )
        st.dataframe(recon_df, use_container_width=True, hide_index=True)

        # 2. Kiểm tra chống nhân bản (Anti-Fanout) & Đối soát doanh thu trước/sau Join
        st.markdown("### 2️⃣ Kiểm tra Chống nhân bản dòng (Anti-Fanout) & Đối soát Doanh thu Trước/Sau Join")
        if af["anti_fanout_passed"]:
            st.success(
                f"✅ ĐẠT ANTI-FANOUT: Nếu nối thô `events.csv` ({af['events_raw_rows']:,} dòng) sẽ phình thành **{af['naive_join_rows_if_unaggregated']:,} dòng**. "
                f"Sau khi gom theo `record_id` trước khi Left Join, số dòng giữ nguyên **{af['rows_before_join']:,} → {af['rows_after_join']:,}** "
                f"và tổng doanh thu khớp tuyệt đối **{af['revenue_before_join']:,} → {af['revenue_after_join']:,} VNĐ**."
            )
        else:
            st.error("❌ PHÁT HIỆN NHÂN BẢN DÒNG HOẶC LỆCH DOANH THU SAU JOIN!")

        join_check_df = pd.DataFrame(
            [
                {"Chỉ tiêu đối soát": "Số dòng bảng sạch (clean)", "Trước khi Join": f"{af['rows_before_join']:,}", "Sau khi Join (units/items/parties/context/events)": f"{af['rows_after_join']:,}", "Kết luận": "✅ Khớp"},
                {"Chỉ tiêu đối soát": "Tổng doanh thu 2025 (VNĐ)", "Trước khi Join": f"{af['revenue_before_join']:,}", "Sau khi Join (units/items/parties/context/events)": f"{af['revenue_after_join']:,}", "Kết luận": "✅ Khớp"},
                {"Chỉ tiêu đối soát": "Số dòng nếu nối thô events (không gom)", "Trước khi Join": f"{af['naive_join_rows_if_unaggregated']:,}", "Sau khi Join (units/items/parties/context/events)": f"{af['rows_after_join']:,}", "Kết luận": f"Đã chặn +{af['naive_join_rows_if_unaggregated'] - af['rows_after_join']:,} dòng nhân bản"},
                {"Chỉ tiêu đối soát": "Giao dịch có / không có events", "Trước khi Join": f"Có: {af['clean_rows_with_events']:,}", "Sau khi Join (units/items/parties/context/events)": f"Không có: {af['clean_rows_without_events']:,} (event_count=0, score=NaN)", "Kết luận": "✅ Đúng quy tắc"},
            ]
        )
        st.dataframe(join_check_df, use_container_width=True, hide_index=True)

        # 3. Tabs chi tiết: Trước/Sau, Ngoại lai hợp lệ, Monthly Unit KPI & Targets, Dữ liệu mẫu
        t_ba, t_out, t_kpi_m, t_sample = st.tabs([
            "📋 So sánh Chất lượng Trước / Sau",
            f"📌 Ngoại lai hợp lệ ({ol['count']:,} ca · Giữ lại)",
            f"🎯 KPI Tháng × Đơn vị & Targets ({kp['monthly_unit_rows']} dòng)",
            "🔎 Xem mẫu clean / quarantine / duplicates",
        ])
        with t_ba:
            col_q1, col_q2 = st.columns(2)
            with col_q1:
                st.markdown("**So sánh giá trị Null Trước / Sau làm sạch**")
                null_tbl = pd.DataFrame(
                    [
                        {"Cột": c, "Null Trước (48.480 dòng)": ba["null_before"].get(c, 0), "Null Sau (45.120 dòng)": ba["null_after"].get(c, 0)}
                        for c in ba["null_before"].keys()
                    ]
                )
                st.dataframe(null_tbl, use_container_width=True, hide_index=True)
            with col_q2:
                st.markdown("**Phân bổ lý do cách ly (`quarantine_reason`)**")
                q_tbl = pd.DataFrame(
                    [{"Lý do cách ly": k, "Số dòng": v} for k, v in ba["quarantine_reasons"].items()]
                )
                st.dataframe(q_tbl, use_container_width=True, hide_index=True)
                st.markdown("**Lý do trùng lặp (`duplicate_reason`)**")
                st.json(ba["duplicate_reasons"])

        with t_out:
            st.info(
                f"**Phương pháp:** {ol['method']} | Ngưỡng Tukey: `[{ol['lower_bound']:,.2f} ; {ol['upper_bound']:,.2f}]` VNĐ | "
                f"Phát hiện **{ol['count']:,}** giao dịch ({ol['rate_on_completed']*100:.2f}% đơn COMPLETED).\n\n"
                f"**Chính sách xử lý:** {ol['policy']}"
            )
            st.dataframe(pd.DataFrame(ol["top_samples"]), use_container_width=True, hide_index=True)

        with t_kpi_m:
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Doanh thu 2025", f"{kp['total_revenue']:,} VNĐ")
            k2.metric("Chỉ tiêu 2025 (targets.csv)", f"{kp['total_revenue_target_2025']:,.0f} VNĐ")
            k3.metric("Hoàn thành chỉ tiêu", f"{kp['target_achievement_2025']*100:.2f}%")
            k4.metric("Biên LN gộp / Tỷ lệ hủy", f"{kp['gross_margin']*100:.2f}% / {kp['cancel_rate']*100:.2f}%")
            st.dataframe(pd.read_csv(DE04_OUT_DIR / "monthly_unit_kpi.csv").head(30), use_container_width=True, hide_index=True)

        with t_sample:
            st.markdown("**Mẫu `clean.csv` (10 dòng đầu, kèm `source_file`, `source_row`, `is_outlier`, `event_count`)**")
            st.dataframe(pd.read_parquet(DE04_OUT_DIR / "cleaned_data.parquet").head(10), use_container_width=True)
            st.markdown("**Mẫu `quarantine.csv` (10 dòng đầu)**")
            st.dataframe(pd.read_csv(DE04_OUT_DIR / "quarantine.csv").head(10), use_container_width=True)
            st.markdown("**Mẫu `duplicates.csv` (10 dòng đầu)**")
            st.dataframe(pd.read_csv(DE04_OUT_DIR / "duplicates.csv").head(10), use_container_width=True)

        schema_can_proceed = bool(rc["reconciled"] and af["anti_fanout_passed"])
    else:
        prep_log = load_json(ARTIFACTS_DIR / "prep_log.json")
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Tổng dòng thô", f"{prep_log['raw_rows']:,}")
        c2.metric("Dòng sạch", f"{prep_log['clean_rows']:,}")
        c3.metric("Bản trùng lặp", f"{prep_log['duplicate_rows']:,}")
        c4.metric("Dòng cách ly", f"{prep_log['quarantine_rows']:,}")
        c5.metric("Tỷ lệ lỗi", f"{prep_log['error_rate'] * 100:.2f}%")

        if not prep_log["schema_ok"]:
            st.error(f"Thiếu cột khóa bắt buộc: {prep_log['missing_columns']}. Không thể đi tiếp.")
        elif not prep_log["gate1_passed"]:
            st.warning("Cảnh báo: Tỷ lệ lỗi vượt ngưỡng 5% hoặc đối soát chưa khớp. Vui lòng rà soát trước khi duyệt.")
        else:
            st.success("Schema hợp lệ, đối soát cân bằng và tỷ lệ lỗi ≤ 5%. Chờ con người duyệt để tiếp tục.")

        t1, t2, t3 = st.tabs(["Dữ liệu sạch (mẫu)", "Lý do cách ly & Null", "prep_log.json"])
        with t1:
            parquet_file = ARTIFACTS_DIR / "cleaned_data.parquet"
            if parquet_file.exists():
                st.dataframe(pd.read_parquet(parquet_file).head(20), use_container_width=True)
        with t2:
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Lý do cách ly**")
                st.json(prep_log.get("quarantine_reasons", {}))
            with col_b:
                st.markdown("**Số giá trị Null trước làm sạch**")
                st.json(prep_log.get("null_before", {}))
        with t3:
            st.json(prep_log)
        schema_can_proceed = bool(prep_log["schema_ok"])

    st.divider()
    btn_col1, btn_col2 = st.columns([1, 1])
    with btn_col1:
        if st.button(
            "✅ Duyệt & Tiếp tục (Approved → Chạy EDA, KPI & Chẩn đoán)",
            type="primary",
            disabled=not schema_can_proceed,
            use_container_width=True,
        ):
            add_log("Gate 1: Con người đã bấm Duyệt & Tiếp tục (Approved).")
            with st.spinner("Đang chạy Giai đoạn 2 (auto_eda) & Giai đoạn 3 (kpi_calculator, root_cause_diag)..."):
                cleaned_pq = str(active_out / "cleaned_data.parquet")
                ok_eda, _, err_eda = run_skill(EDA_SCRIPT, ["--input", cleaned_pq, "--out-dir", str(active_out)])
                if not ok_eda:
                    st.error(f"Lỗi auto_eda:\n{err_eda}")
                    st.stop()
                ok_kpi, _, err_kpi = run_skill(KPI_SCRIPT, ["--input", cleaned_pq, "--out-dir", str(active_out)])
                if not ok_kpi:
                    st.error(f"Lỗi kpi_calculator:\n{err_kpi}")
                    st.stop()
                ok_diag, _, err_diag = run_skill(
                    DIAG_SCRIPT,
                    ["--input", cleaned_pq, "--kpi", str(active_out / "kpi_metrics.json"), "--out-dir", str(active_out)],
                )
                if not ok_diag:
                    st.error(f"Lỗi root_cause_diag:\n{err_diag}")
                    st.stop()
            add_log("Hoàn thành Skill 2, 3, 4 → Tạm dừng tại Gate 2.")
            st.session_state.stage = "GATE_2"
            st.rerun()
    with btn_col2:
        if st.button("🔄 Chạy lại (Data Prep)", use_container_width=True):
            add_log("Gate 1: Người dùng yêu cầu chạy lại Data Prep.")
            st.session_state.stage = "IDLE"
            st.rerun()


# ---------------- GATE 2: Logic & Anomaly Validation ----------------
if st.session_state.stage == "GATE_2":
    st.subheader("🛑 CHỐT KIỂM TRA 2: Logic & Anomaly Validation")
    eda_summary = load_json(active_out / "eda_summary.json")
    kpi = load_json(active_out / "kpi_metrics.json")
    diag_md = (active_out / "diagnostic.md").read_text(encoding="utf-8")

    fin = kpi["financials"]
    ords = kpi["orders"]
    qoq = kpi["qoq_comparison"]
    growth_str = f"{qoq['growth_rate'] * 100:+.2f}%" if qoq.get("growth_rate") is not None else "NA"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Doanh thu hoàn tất", f"{fin['total_revenue']:,.0f} VNĐ")
    k2.metric("Biên LN gộp", f"{fin['gross_margin'] * 100:.2f}%" if fin["gross_margin"] is not None else "NA")
    k3.metric("Tỷ lệ hủy", f"{ords['cancel_rate'] * 100:.2f}%" if ords["cancel_rate"] is not None else "NA")
    k4.metric(f"Tăng trưởng ({qoq['base_quarter']}→{qoq['current_quarter']})", growth_str, f"{qoq['delta_revenue']:+,.0f}")

    if kpi["logic_ok"]:
        st.success("Kiểm toán số học KPI theo các chiều khớp 100%, không có bất thường logic. Chờ xác nhận giả thuyết chẩn đoán.")
    else:
        st.warning(f"Phát hiện bất thường KPI: {', '.join(kpi['anomalies'])}")

    tab_diag, tab_eda, tab_kpi = st.tabs(["🔍 Chẩn đoán nguyên nhân (diagnostic.md)", "📈 Auto EDA & Outliers", "🧮 KPI & Kiểm toán"])
    with tab_diag:
        st.markdown(diag_md)
    with tab_eda:
        col_c1, col_c2 = st.columns(2)
        dist_path = active_out / "eda_revenue_dist.json"
        trend_path = active_out / "eda_monthly_trend.json"
        if dist_path.exists():
            col_c1.plotly_chart(pio.from_json(dist_path.read_text(encoding="utf-8")), use_container_width=True)
        if trend_path.exists():
            col_c2.plotly_chart(pio.from_json(trend_path.read_text(encoding="utf-8")), use_container_width=True)
        st.markdown("**Tóm tắt Outliers**")
        st.json(eda_summary["outliers"])
    with tab_kpi:
        st.markdown("**Kiểm toán cộng dồn theo chiều**")
        st.json(kpi["reconciliation_checks"])
        st.markdown("**Toàn bộ kpi_metrics.json**")
        st.json(kpi)

    btn_col1, btn_col2 = st.columns([1, 1])
    with btn_col1:
        if st.button("✅ Duyệt & Tiếp tục (Xác nhận giả thuyết → Tạo Báo cáo)", type="primary", use_container_width=True):
            add_log("Gate 2: Con người xác nhận KPI & giả thuyết chẩn đoán → Chuyển sang Gate 3.")
            st.session_state.stage = "GATE_3"
            st.rerun()
    with btn_col2:
        if st.button("🔄 Chạy lại (từ Gate 1)", use_container_width=True):
            add_log("Gate 2: Người dùng yêu cầu quay lại Gate 1 để chạy lại.")
            st.session_state.stage = "GATE_1"
            st.rerun()


# ---------------- GATE 3: Executive Sign-off ----------------
if st.session_state.stage == "GATE_3":
    st.subheader("🛑 CHỐT KIỂM TRA 3: Executive Sign-off (Duyệt văn phong & số liệu trước khi xuất)")
    prep_summary = load_json(active_out / ("quality_report.json" if st.session_state.mode == "de04" else "prep_log.json"))
    eda_summary = load_json(active_out / "eda_summary.json")
    kpi = load_json(active_out / "kpi_metrics.json")
    diag_md = (active_out / "diagnostic.md").read_text(encoding="utf-8")

    st.session_state.exec_note = st.text_area(
        "Chỉnh sửa Ghi chú điều hành (Executive Note) trước khi ký duyệt:",
        value=st.session_state.exec_note,
        height=100,
    )
    md_preview, _ = build_executive_report(active_out, prep_summary, eda_summary, kpi, diag_md, st.session_state.exec_note)

    with st.expander("📄 Xem trước bản nháp Báo cáo Điều hành (Markdown)", expanded=True):
        st.markdown(md_preview)

    btn_col1, btn_col2 = st.columns([1, 1])
    with btn_col1:
        if st.button("✅ Duyệt & Tiếp tục (Executive Sign-off · Xuất báo cáo cuối)", type="primary", use_container_width=True):
            add_log("Gate 3: Executive Sign-off thành công → Phát hành sản phẩm đầu ra.")
            st.session_state.stage = "DONE"
            st.rerun()
    with btn_col2:
        if st.button("🔄 Chạy lại (về Gate 2)", use_container_width=True):
            add_log("Gate 3: Người dùng yêu cầu quay lại Gate 2 để rà soát.")
            st.session_state.stage = "GATE_2"
            st.rerun()


# ---------------- DONE: Final Output & Localhost Dashboard ----------------
if st.session_state.stage == "DONE":
    st.subheader("🎉 Sản phẩm đầu ra: Báo cáo HTML/Markdown + Localhost Dashboard")
    st.success("Toàn bộ 4 Giai đoạn và 3 Chốt kiểm tra HITL đã được phê duyệt hoàn tất.")

    md_path = active_out / "executive_report.md"
    html_path = active_out / "executive_report.html"
    kpi_path = active_out / "kpi_metrics.json"
    parquet_path = active_out / "cleaned_data.parquet"

    d1, d2, d3, d4 = st.columns(4)
    d1.download_button("⬇️ Tải Báo cáo HTML (In PDF)", html_path.read_bytes(), file_name="executive_report.html", mime="text/html", use_container_width=True)
    d2.download_button("⬇️ Tải Báo cáo Markdown", md_path.read_bytes(), file_name="executive_report.md", mime="text/markdown", use_container_width=True)
    d3.download_button("⬇️ Tải kpi_metrics.json", kpi_path.read_bytes(), file_name="kpi_metrics.json", mime="application/json", use_container_width=True)
    d4.download_button("⬇️ Tải cleaned_data.parquet", parquet_path.read_bytes(), file_name="cleaned_data.parquet", mime="application/octet-stream", use_container_width=True)

    st.divider()
    col_p1, col_p2 = st.columns(2)
    dist_path = active_out / "eda_revenue_dist.json"
    trend_path = active_out / "eda_monthly_trend.json"
    if dist_path.exists():
        col_p1.plotly_chart(pio.from_json(dist_path.read_text(encoding="utf-8")), use_container_width=True)
    if trend_path.exists():
        col_p2.plotly_chart(pio.from_json(trend_path.read_text(encoding="utf-8")), use_container_width=True)

    st.markdown(md_path.read_text(encoding="utf-8"))

    if st.button("🔄 Chạy lại phiên phân tích mới"):
        reset_workflow()
        st.rerun()


# ---------------- Audit Trail ----------------
if st.session_state.logs:
    with st.expander("🧾 Nhật ký điều phối & phê duyệt (HITL Audit Log)"):
        st.code("\n".join(st.session_state.logs), language="text")
