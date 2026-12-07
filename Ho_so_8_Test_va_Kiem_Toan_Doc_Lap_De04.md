# HỒ SƠ 8 BÀI KIỂM THỬ & KIỂM TOÁN ĐỘC LẬP KPI (ĐỀ 04 — CHỢ VIỆT SỐ)

> **Kết quả tổng hợp:** **8/8 PASS** · Thực thi trực tiếp bằng Python (`scripts/run_8_tests_de04.py`) ngày 07/12/2026.

## 1. Bảng kết quả 8 Bài Kiểm thử (T01 – T08)

| Mã | Nhóm kiểm thử | Đầu vào (Input) | Kết quả kỳ vọng (Expected) | Kết quả thực tế (Actual) | Kết luận |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **T01** | Chuẩn hóa (Standardization) | source_A.csv (24.000 dòng) + source_B.csv (24.480 dòng có tiền tố src_, chuỗi kênh/trạng thái chưa đồng nhất) | Đồng bộ tên cột (bỏ src_), channel∈{APP,SOCIAL,WEB}, status∈{CANCELLED,COMPLETED,RETURNED}, ngày ISO YYYY-MM-DD, 0 Null trên 12 cột lõi | channel=['APP', 'SOCIAL', 'WEB'], status=['CANCELLED', 'COMPLETED', 'RETURNED'], date_iso=True, null_after=0 | **PASS** |
| **T02** | Bản lặp (Deduplication) | 48.480 dòng gộp có chứa 480 bản ghi trùng khóa record_id giữa source_A và source_B | Tách đúng 480 dòng trùng vào duplicates.csv kèm duplicate_reason; giữ dòng gốc đầu tiên; clean.csv có 100% khóa duy nhất | duplicates=480, unique_pk=True (45120/45120), conflicting_ids=0 | **PASS** |
| **T03** | Cách ly (Quarantine & Reconciliation) | 48.480 dòng thô chứa 6 nhóm lỗi (thiếu zone_id, sai FK product_id, giá/SL/CK/ngày không hợp lệ) | Không tự điền (zero imputation); cách ly 2.880 dòng kèm quarantine_reason; Input(48.480) == Clean + Quar + Dup | 48.480 == 45120 + 2880 + 480 (tổng=48480, lệch=0), 6 nhóm lỗi × 480 dòng | **PASS** |
| **T04** | Ngoại lai hợp lệ (Valid Outliers) | 39.825 giao dịch COMPLETED gồm các đơn mua sỉ số lượng 120–150 vượt ngưỡng Tukey 1.5×IQR (2.825.910 VNĐ) | Phát hiện & gắn cờ is_outlier=True, GIỮ NGUYÊN trong clean.csv (không xóa làm mất doanh thu thực) | is_outlier_count=224 (0.56%), max_revenue=80,520,000 VNĐ, giữ nguyên đủ 45.120 dòng sạch | **PASS** |
| **T05** | Nối bảng chống nhân bản (Anti-Fanout) | clean.csv (45.120 dòng) Left Join events.csv (72.210 dòng sự kiện, quan hệ 1–nhiều) + 4 bảng danh mục | Gom events về 1 dòng/record_id trước khi nối; giữ nguyên 45.120 dòng và tổng doanh thu không đổi (chặn nối thô 79.125 dòng) | naive_join=79,125 -> sau gom=45,120 dòng; doanh thu trước/sau=44,863,962,495 VNĐ (lệch 0) | **PASS** |
| **T06** | KPI & Kiểm toán độc lập (5 KPI) | Tính KPI bằng luồng chính (prep_de04.py / pandas) vs luồng độc lập hoàn toàn (csv + Decimal ROUND_HALF_UP) | Khớp tuyệt đối (sai số < 1e-5) trên cả 5 KPI: Doanh thu, Lợi nhuận gộp, Biên LN, AOV, Tỷ lệ hủy | Rev=44,863,962,495 (diff=0), GP=14,944,993,459 (diff=0), Margin=33.3118%, AOV=1,126,527.62, Cancel=6.6512% | **PASS** |
| **T07** | Nạp lại (Idempotency / Replay Batch) | Chạy lặp 2 lần liên tiếp tệp replay_batch.csv (1.050 dòng: 1.000 mã mới 01/2026 + 50 mã trùng lịch sử 2025) | Lần 1: +1.000 mới, bỏ 50 trùng (tổng 46.120 khóa). Lần 2: +0 mới, bỏ 1.050 trùng, doanh thu mới = 0 VNĐ | Lần 1: +1000 mới / bỏ 50 (+1,006,136,998 VNĐ); Lần 2: +0 mới / bỏ 1050 (+0 VNĐ), tổng=46,120 | **PASS** |
| **T08** | Thiếu cột bắt buộc (Missing Column Gate) | Tệp CSV lỗi giả lập cố tình xóa 2 cột khóa bắt buộc: record_id và unit_price | Chốt kiểm tra 1 (Schema Gate) lập tức chặn và ném ngoại lệ ValueError liệt kê đúng 2 cột thiếu, không ghi đè dữ liệu sạch | Đã chặn thành công tại Gate 1 -> ValueError: Missing required columns: ['record_id', 'unit_price'] | **PASS** |

## 2. Kiểm tra Độc lập 5 KPI (Tách hoàn toàn khỏi phần tính chính)

Mã kiểm toán độc lập chỉ sử dụng thư viện chuẩn Python (`csv.DictReader` + `decimal.Decimal` với `ROUND_HALF_UP`) đọc thẳng từ tệp thô `source_A.csv`, `source_B.csv`, `units.csv`, `items.csv`, `parties.csv` — **không dùng `pandas` và không gọi lại bất kỳ hàm nào của pipeline chính**:

| Chỉ số KPI kiểm toán | Luồng tính chính (`prep_de04.py`) | Mã độc lập (`csv` + `Decimal`) | Chênh lệch (`Diff`) | Kết luận |
| :--- | ---: | ---: | ---: | :---: |
| **Tổng Doanh thu thuần (VNĐ)** | `44863962495` | `44863962495` | `0` | **PASS** |
| **Lợi nhuận gộp (VNĐ)** | `14944993459` | `14944993459` | `0` | **PASS** |
| **Biên lợi nhuận gộp** | `0.333118` | `0.333118` | `0.0` | **PASS** |
| **AOV đơn hoàn tất (VNĐ)** | `1126527.62` | `1126527.62` | `0.0` | **PASS** |
| **Tỷ lệ hủy đơn** | `0.066512` | `0.066512` | `0.0` | **PASS** |