# BÁO CÁO PHÂN TÍCH DỮ LIỆU & THIẾT KẾ HỆ THỐNG DATA ANALYTICS AGENT
## ĐỀ 04: SÀN THƯƠNG MẠI ĐIỆN TỬ CHỢ VIỆT SỐ (NĂM 2025)

> **Nguyên tắc tính toán:** Toàn bộ số liệu trong báo cáo được trích xuất và kiểm toán trực tiếp bằng Python (`pandas`/`numpy`) từ bộ dữ liệu gốc `Du_lieu/De_04/` (48.480 dòng giao dịch thô, 72.210 dòng sự kiện, 4 bảng danh mục, 360 dòng chỉ tiêu và 1.050 dòng dữ liệu kiểm thử tái nạp). Tuyệt đối không tính tay hoặc ước lượng.

---

## 1. Tóm tắt điều hành (Executive Summary)

Trong năm 2025, hệ thống **Chợ Việt Số** ghi nhận tổng cộng **48.480 dòng dữ liệu thô** từ hai nguồn `source_A.csv` (24.000 dòng) và `source_B.csv` (24.480 dòng). Sau quá trình làm sạch nghiêm ngặt, đối soát toàn vẹn 100% và chống nhân bản dòng (anti-fanout), tập dữ liệu sạch đạt **45.120 giao dịch hợp lệ**, mang lại các kết quả kinh doanh cốt lõi:

| Chỉ số kinh doanh cốt lõi (KPI 2025) | Giá trị thực hiện | Ghi chú kiểm toán |
| :--- | ---: | :--- |
| **Tổng doanh thu thuần (`COMPLETED`)** | **44.863.962.495 VNĐ** | Chỉ tính đơn `COMPLETED`; `CANCELLED`/`RETURNED` = 0 |
| **Tổng giá vốn hàng bán (`COGS`)** | **29.918.969.036 VNĐ** | Tính trên 39.825 đơn `COMPLETED` |
| **Lợi nhuận gộp (`Gross Profit`)** | **14.944.993.459 VNĐ** | Biên lợi nhuận gộp cả năm đạt **33.31%** |
| **Giá trị đơn hàng trung bình (`AOV`)** | **1,126,527.62 VNĐ** | Doanh thu / 39.825 đơn hoàn tất |
| **Tỷ lệ hủy đơn (`Cancel Rate`)** | **6.65%** | 3.001 đơn hủy / 45.120 đơn sạch (2.294 đơn hoàn trả, 5.08%) |
| **Chỉ tiêu doanh thu 2025 (`Target`)** | **46.540.283.629 VNĐ** | Hoàn thành **96.40%** (thiếu 1.676.321.134 VNĐ) |
| **Tăng trưởng doanh thu Q3 → Q4/2025** | **+205.682.176 VNĐ (+1.83%)** | Từ 11.267.885.569 lên 11.473.567.745 VNĐ |

**3 phát hiện trọng yếu cần Ban lãnh đạo hành động ngay:**
1. **Cú sốc biên lợi nhuận và tỷ lệ hủy trong Quý 4/2025:** Dù doanh thu Q4 tăng nhẹ `+1,83%` so với Q3, biên lợi nhuận gộp sụt giảm mạnh từ mức ổn định **34,2%–34,6%** (Q1–Q3) xuống chỉ còn **29,69%–29,99%** (Q4), đồng thời tỷ lệ hủy đơn tăng vọt từ **~5,9%** lên **8,12% (T10) → 8,81% (T11) → 9,30% (T12)**. Tương quan Pearson giữa `discount_rate` và `gross_margin` đạt **`r = -0.8761`** (`N = 39.825`), cho thấy chính sách chiết khấu sâu trong Q4 đang ăn mòn trực tiếp biên lợi nhuận.
2. **Phân hóa mạnh giữa các kênh và nhóm hàng trong Q4:** Kênh **APP** (`+475,39 triệu`, `+12,67%`) và nhóm **BEAUTY** (`+501,89 triệu`, `+17,77%`) là hai động lực tăng trưởng chính, gánh toàn bộ đà sụt giảm nghiêm trọng từ kênh **SOCIAL** (`-385,44 triệu`, `-10,71%`, tỷ lệ hủy cao nhất **8,46%**) và nhóm **HOME** (`-301,38 triệu`, `-10,41%`).
3. **Rủi ro chất lượng dữ liệu có cấu trúc:** Đúng **5,94%** (`2.880` dòng) dữ liệu thô bị cách ly do 6 lỗi chuẩn hóa chia đều chính xác 480 dòng mỗi loại (thiếu `zone_id`, mã `product_id` không tồn tại, giá/số lượng/chiết khấu/ngày sai định dạng) và **0,99%** (`480` dòng) bị trùng lặp `record_id`. Cần đưa kiểm tra ràng buộc (schema validation) lên tầng nhập liệu nguồn.

## 2. Kiến trúc hệ thống Data Analytics Agent & Human-in-the-Loop

Hệ thống được xây dựng theo kiến trúc **Agentic Workflow 4 Giai đoạn – 4 Skills chuyên biệt – 3 Chốt kiểm tra Con người (Human-in-the-Loop / HITL)**, đảm bảo tính minh bạch, khả năng truy xuất nguồn gốc (Lineage) và ngăn chặn tuyệt đối lỗi ảo giác số liệu của LLM:

| Giai đoạn | Skill / Thành phần | Nhiệm vụ cốt lõi | Đầu ra (Artifacts) |
| :--- | :--- | :--- | :--- |
| **Giai đoạn 1** | `data_prep` (`prep_de04.py`) | Gắn lineage (`source_file`, `source_row`), phân loại lỗi/trùng lặp, giữ ngoại lai hợp lệ, tổng hợp `events.csv` chống fan-out, nối danh mục & chỉ tiêu. | `clean.csv`, `quarantine.csv`, `duplicates.csv`, `quality_report.json`, `monthly_unit_kpi.csv` |
| **Chốt kiểm tra 1** | **Data Quality & Schema Gate** | Dừng bắt buộc để con người duyệt bảng đối soát 48.480 dòng, tỷ lệ cách ly, danh sách ngoại lai hợp lệ và kiểm toán doanh thu trước/sau Join. | Trạng thái `Approved` / `Re-run` |
| **Giai đoạn 2** | `auto_eda` (`eda.py`) | Thống kê mô tả (`ddof=1`), phát hiện ngoại lai (Tukey `1.5×IQR`), phân tích phân phối và tương quan cặp biến hợp lệ. | `eda_summary.json`, biểu đồ Plotly tương tác |
| **Giai đoạn 3** | `kpi_calculator` & `root_cause_diag` | Tính KPI theo công thức chuẩn, kiểm toán cộng dồn theo chiều, phân tích đóng góp (Contribution Analysis) Q3→Q4 và yếu tố ảnh hưởng tỷ lệ hủy. | `kpi_metrics.json`, `diagnostic.md`, `report_bundle.json` |
| **Chốt kiểm tra 2** | **Logic & Anomaly Validation** | Dừng để chuyên gia xác nhận giả thuyết chẩn đoán (cú sốc chiết khấu & tỷ lệ hủy Q4, ngoại lệ kênh SOCIAL). | Trạng thái `Approved` / `Re-run` |
| **Giai đoạn 4** | **Report & Dashboard Gen** | Xuất báo cáo Markdown/HTML chuẩn in PDF và đồng bộ dữ liệu thời gian thực lên Localhost Dashboard. | `Bao_cao_De_04_ChoVietSo.md`, `.html`, Streamlit (`:8501`), Web (`:3000`) |
| **Chốt kiểm tra 3** | **Executive Sign-off** | Duyệt văn phong, số liệu cuối cùng trước khi ban hành báo cáo chính thức. | Bản phát hành cuối cùng |

## 3. Chuẩn bị, Làm sạch, Đối soát & Chống nhân bản dữ liệu (Task 2)

### 3.1. Gắn dấu vết nguồn & Đối soát toàn vẹn số dòng (Row Reconciliation)

Ngay khi nạp `source_A.csv` và `source_B.csv`, pipeline gắn hai cột `source_file` và `source_row` (đánh số từ dòng 2 sau tiêu đề). Toàn bộ dữ liệu được phân luồng chặt chẽ theo nguyên tắc **không tự ý điền (no imputation)** các trường định danh, ngày, giá hoặc chiết khấu bị thiếu/lỗi:

| Hạng mục đối soát | Số dòng | Tỷ lệ trên đầu vào | Trạng thái kiểm toán |
| :--- | ---: | ---: | :--- |
| Nguồn `source_A.csv` | 24.000 | 49.50% | Đã gắn `source_file`, `source_row` |
| Nguồn `source_B.csv` | 24.480 | 50.50% | Đã gắn `source_file`, `source_row` |
| **Tổng đầu vào (`Input`)** | **48.480** | **100.00%** | Cơ sở đối soát gốc |
| Dữ liệu sạch (`clean.csv`) | 45.120 | 93.07% | Đủ khóa, ngày, giá, số lượng hợp lệ |
| Cách ly lỗi (`quarantine.csv`) | 2.880 | 5.94% | Có cột `quarantine_reason` chi tiết |
| Trùng lặp (`duplicates.csv`) | 480 | 0.99% | Giữ lại dòng gốc hợp lệ (`0` ca xung đột nội dung) |
| **Kiểm tra `Input == Clean + Quarantine + Duplicates`** | **48.480** | **Khớp tuyệt đối (lệch 0 dòng)** | **PASS (`reconciled = True`)** |

### 3.2. Phân loại nguyên nhân cách ly (`quarantine_reason`) và chất lượng Trước/Sau

Trước làm sạch, cột `zone_id` có **480 giá trị Null**; sau làm sạch, toàn bộ 12 cột nghiệp vụ cốt lõi trong `clean.csv` có **0 giá trị Null**. Chi tiết 2.880 dòng bị cách ly:

| Mã lỗi (`quarantine_reason`) | Số dòng | Tỷ trọng trong Quarantine | Xử lý theo quy ước Đề 04 |
| :--- | ---: | ---: | :--- |
| `invalid_product_id_fk` | 480 | 16.67% | Mã sản phẩm không tồn tại trong bảng danh mục `items.csv` |
| `invalid_unit_price` | 480 | 16.67% | Đơn giá âm hoặc không hợp lệ (<= 0 / sai kiểu) |
| `invalid_discount_rate` | 480 | 16.67% | Tỷ lệ chiết khấu nằm ngoài miền hợp lệ [0, 1] |
| `invalid_quantity` | 480 | 16.67% | Số lượng đặt hàng <= 0 hoặc không phải số nguyên dương |
| `invalid_record_date` | 480 | 16.67% | Ngày giao dịch không phân giải được hoặc nằm ngoài phạm vi |
| `missing_zone_id` | 480 | 16.67% | Khuyết mã khu vực (`zone_id` Null) — không tự điền |

### 3.3. Chính sách xử lý Ngoại lai hợp lệ (`Valid Outliers`)

Áp dụng quy tắc **Tukey `1.5×IQR`** trên doanh thu của 39.825 giao dịch `COMPLETED` (`Q1 = 538.560`, `Q3 = 1.453.500`, `IQR = 914.940`, ngưỡng trên = **`2.825.910 VNĐ`**), hệ thống phát hiện **224 giao dịch ngoại lai** (chiếm **0.56%** tổng đơn hoàn tất).

- **Quyết định nghiệp vụ:** **GIỮ NGUYÊN** toàn bộ 224 giao dịch này trong `clean.csv` và gắn cờ `is_outlier = True`, vì đây là các đơn hàng mua sỉ/số lượng lớn hợp lệ (`quantity` từ 120–150 đơn vị, đầy đủ khóa ngoại, đơn giá và chiết khấu đúng chuẩn). Việc xóa bỏ sẽ làm sai lệch nghiêm trọng tổng doanh thu thực tế.

**Top 5 giao dịch ngoại lai hợp lệ lớn nhất (kèm truy xuất nguồn gốc):**

| Nguồn & Dòng gốc | Mã đơn (`record_id`) | Ngày | Vùng / Kênh | Nhóm hàng | SL | Đơn giá | Chiết khấu | Doanh thu |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| `source_A.csv`:#8077 | `D04-016151` | 2025-07-28 | NAM / WEB | HOME | 150 | 536.800 | 0.00% | **80.520.000** |
| `source_A.csv`:#14329 | `D04-028655` | 2025-11-09 | NAM / APP | BOOK | 150 | 522.100 | 0.00% | **78.315.000** |
| `source_B.csv`:#14068 | `D04-028134` | 2025-03-15 | BAC / APP | HOME | 150 | 510.000 | 5.00% | **72.675.000** |
| `source_A.csv`:#10682 | `D04-021361` | 2025-07-13 | TRUNG / APP | HOME | 150 | 497.200 | 15.00% | **63.393.000** |
| `source_A.csv`:#262 | `D04-000521` | 2025-09-13 | NAM / APP | BEAUTY | 150 | 497.200 | 15.00% | **63.393.000** |

### 3.4. Hợp nhất danh mục & Kiểm toán Chống nhân bản dòng (`Anti-Fanout`)

Bảng `events.csv` chứa **72.210 dòng sự kiện** thuộc **36.041 mã giao dịch duy nhất** (quan hệ 1–nhiều). Nếu nối trực tiếp (`Left Join`) vào `clean.csv` mà không tổng hợp trước, số dòng sẽ bị phình lên **79.125 dòng** (+75.37%), gây nhân bản doanh thu nghiêm trọng.

Pipeline đã tổng hợp `events.csv` về duy nhất 1 dòng / `record_id` (`event_count`, `event_score_mean` giữ `NaN` khi `event_count = 0`), sau đó mới nối với `units.csv`, `items.csv`, `parties.csv`, `context.csv` và kiểm toán:
- **Số dòng trước / sau Join:** `45.120` → **`45.120`** (Chênh lệch: `0` dòng).
- **Tổng doanh thu trước / sau Join:** `44.863.962.495 VNĐ` → **`44.863.962.495 VNĐ`** (Chênh lệch: `0 VNĐ` — **PASS**).
- **Đối chiếu chỉ tiêu (`targets.csv`):** Bảng chỉ tiêu nằm ở mức `tháng × zone_id` (360 dòng), được nối riêng với bảng tổng hợp `monthly_unit_kpi.csv` (360 dòng) — tuyệt đối không nhân theo số giao dịch.

## 4. Phân tích Khám phá Dữ liệu (EDA) & Tương quan

### 4.1. Thống kê mô tả các biến cốt lõi (đơn `COMPLETED`, quy ước độ lệch chuẩn mẫu `ddof=1`)

| Biến phân tích | Số mẫu (`N`) | Trung bình (`Mean`) | Độ lệch chuẩn (`Std`) | Nhỏ nhất (`Min`) | Phân vị 25% (`P25`) | Trung vị (`Median`) | Phân vị 75% (`P75`) | Phân vị 99% (`P99`) | Lớn nhất (`Max`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Doanh thu (VNĐ) | 39.825 | 1.126.528 | 1.732.079 | 156.200 | 538.560 | 965.580 | 1.453.500 | 2.684.000 | 80.520.000 |
| Lợi nhuận gộp (VNĐ) | 39.825 | 375.267 | 585.004 | 7.302 | 176.000 | 311.580 | 487.872 | 1.014.048 | 31.402.800 |
| Biên LN gộp (tỷ lệ) | 39.825 | 0.3299 | 0.0572 | 0.0362 | 0.3020 | 0.3370 | 0.3711 | 0.4191 | 0.4191 |
| Số lượng (đv) | 39.825 | 3.25 | 4.67 | 1.00 | 2.00 | 3.00 | 4.00 | 7.00 | 150.00 |
| Số ngày giao hàng | 39.825 | 20.39 | 11.51 | 1.00 | 10.00 | 20.00 | 30.00 | 40.00 | 40.00 |
| Điểm sự kiện TB (1–5) | 29.834 | 3.00 | 1.10 | 1.00 | 2.00 | 3.00 | 4.00 | 5.00 | 5.00 |

*Lưu ý:* `event_score_mean` chỉ tính trên **29.834** đơn `COMPLETED` có phát sinh sự kiện (`event_count > 0`); các đơn không có sự kiện giữ nguyên `NaN` (không thay bằng 0).

### 4.2. Phân tích tương quan cặp biến (Pearson `r` trên cặp hợp lệ)

| Cặp biến kiểm định | Số cặp hợp lệ (`N`) | Hệ số Pearson (`r`) | Diễn giải nghiệp vụ |
| :--- | ---: | ---: | :--- |
| `discount_rate` vs `gross_margin` | 39.825 | **`-0.8761`** | **Tương quan nghịch rất mạnh:** Chiết khấu tăng đẩy trực tiếp biên lợi nhuận gộp giảm sâu. |
| `delivery_days` vs `event_score_mean` | 29.834 | `0.0020` | Gần như không tương quan tuyến tính; điểm đánh giá sự kiện ít phụ thuộc thời gian giao dự kiến. |
| `promo_index` vs `revenue` | 39.825 | `-0.0110` | Không có tương quan tuyến tính; chỉ số khuyến mãi bối cảnh (0–10) chưa tạo cú hích rõ rệt lên quy mô đơn hàng. |

## 5. Kết quả KPI theo Thời gian & Thực hiện Chỉ tiêu 2025

### 5.1. Tổng hợp hiệu quả kinh doanh theo Quý (Q1 – Q4/2025)

| Quý | Tổng đơn | Hoàn tất | Đơn hủy | Doanh thu (VNĐ) | Lợi nhuận gộp (VNĐ) | Biên LN gộp | Tỷ lệ hủy | Chỉ tiêu (VNĐ) | % Đạt chỉ tiêu |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Q1/2025** | 11.215 | 9.956 | 672 | 11.133.436.570 | 3.828.578.966 | **34.39%** | **5.99%** | 11.606.721.185 | 95.92% |
| **Q2/2025** | 11.159 | 9.895 | 662 | 10.989.072.611 | 3.797.858.251 | **34.56%** | **5.93%** | 11.445.935.886 | 96.01% |
| **Q3/2025** | 11.325 | 10.096 | 669 | 11.267.885.569 | 3.891.770.449 | **34.54%** | **5.91%** | 11.606.114.266 | 97.09% |
| **Q4/2025** | 11.421 | 9.878 | 998 | 11.473.567.745 | 3.426.785.793 | **29.87%** | **8.74%** | 11.881.512.292 | 96.57% |
| **Cả năm 2025** | **45.120** | **39.825** | **3.001** | **44.863.962.495** | **14.944.993.459** | **33.31%** | **6.65%** | **46.540.283.629** | **96.40%** |

### 5.2. Diễn biến chi tiết 12 tháng năm 2025

| Tháng | Đơn sạch | Doanh thu (VNĐ) | Lợi nhuận gộp (VNĐ) | Biên LN gộp | Tỷ lệ hủy | Chỉ tiêu (VNĐ) | % Đạt chỉ tiêu |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025-01 | 3.842 | 3.874.560.122 | 1.334.527.198 | 34.44% | 5.41% | 3.936.729.120 | 98.42% |
| 2025-02 | 3.510 | 3.405.275.664 | 1.175.225.952 | 34.51% | 6.30% | 3.564.737.993 | 95.53% |
| 2025-03 | 3.863 | 3.853.600.784 | 1.318.825.816 | 34.22% | 6.29% | 4.105.254.072 | 93.87% |
| 2025-04 | 3.602 | 3.498.399.875 | 1.209.975.847 | 34.59% | 5.72% | 3.639.761.839 | 96.12% |
| 2025-05 | 3.821 | 3.761.779.530 | 1.303.018.126 | 34.64% | 6.12% | 3.909.956.810 | 96.21% |
| 2025-06 | 3.736 | 3.728.893.206 | 1.284.864.278 | 34.46% | 5.94% | 3.896.217.237 | 95.71% |
| 2025-07 | 3.807 | 3.833.943.264 | 1.328.646.668 | 34.65% | 6.12% | 3.886.634.759 | 98.64% |
| 2025-08 | 3.789 | 3.799.854.579 | 1.314.390.059 | 34.59% | 5.96% | 3.889.190.475 | 97.70% |
| 2025-09 | 3.729 | 3.634.087.726 | 1.248.733.722 | 34.36% | 5.63% | 3.830.289.032 | 94.88% |
| 2025-10 | 3.917 | 3.952.400.118 | 1.173.404.866 | 29.69% | 8.12% | 4.147.191.198 | 95.30% |
| 2025-11 | 3.653 | 3.851.462.834 | 1.152.675.666 | 29.93% | 8.81% | 3.973.299.583 | 96.93% |
| 2025-12 | 3.851 | 3.669.704.793 | 1.100.705.261 | 29.99% | 9.30% | 3.761.021.511 | 97.57% |

**Nhận xét điểm gãy cấu trúc tháng 10–12/2025:** Trong 9 tháng đầu năm, biên lợi nhuận gộp luôn duy trì ở vùng **34,22% – 34,65%** và tỷ lệ hủy dưới **6,30%**. Bước sang tháng 10/2025, biên lợi nhuận gộp rơi ngay xuống **29,69%** (-4,67 điểm phần trăm so với tháng 9) trong khi tỷ lệ hủy leo thang liên tiếp qua 3 tháng cuối năm: **8,12% → 8,81% → 9,30%**. Hệ quả là mặc dù doanh thu Q4 cao nhất năm (`11,47 tỷ VNĐ`), nhưng lợi nhuận gộp Q4 (`3,43 tỷ VNĐ`) lại thấp nhất cả 4 quý (giảm `464,98 triệu VNĐ` so với Q3).

## 6. Chẩn đoán Nguyên nhân gốc rễ (Root Cause & Contribution Analysis)

### 6.1. Phân tích đóng góp biến động doanh thu Q3 → Q4/2025 (`+205.682.176 VNĐ`, `+1.83%`)

Tổng đóng góp của mọi phân đoạn trên từng chiều đều kiểm toán khớp chính xác **`+205.682.176 VNĐ`** (`100,00%` mức tăng ròng):

#### Theo Kênh bán hàng (`channel`)

| Phân đoạn | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Chênh lệch (`Delta`) | Tăng trưởng QoQ | Tỷ trọng đóng góp |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **APP** | 3.753.285.601 | 4.228.674.992 | **+475.389.391** | +12.67% | +231.13% |
| **SOCIAL** | 3.598.085.414 | 3.212.645.549 | **-385.439.865** | -10.71% | -187.40% |
| **WEB** | 3.916.514.554 | 4.032.247.204 | **+115.732.650** | +2.95% | +56.27% |

#### Theo Nhóm sản phẩm (`category`)

| Phân đoạn | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Chênh lệch (`Delta`) | Tăng trưởng QoQ | Tỷ trọng đóng góp |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **BEAUTY** | 2.824.333.510 | 3.326.225.197 | **+501.891.687** | +17.77% | +244.01% |
| **HOME** | 2.894.111.925 | 2.592.729.417 | **-301.382.508** | -10.41% | -146.53% |
| **BOOK** | 2.768.322.307 | 2.853.185.001 | **+84.862.694** | +3.07% | +41.26% |
| **SPORT** | 2.781.117.827 | 2.701.428.130 | **-79.689.697** | -2.87% | -38.74% |

#### Theo Vùng địa lý (`region`)

| Phân đoạn | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Chênh lệch (`Delta`) | Tăng trưởng QoQ | Tỷ trọng đóng góp |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **TRUNG** | 3.588.437.742 | 3.766.210.002 | **+177.772.260** | +4.95% | +86.43% |
| **BAC** | 3.642.083.850 | 3.802.529.968 | **+160.446.118** | +4.41% | +78.01% |
| **NAM** | 4.037.363.977 | 3.904.827.775 | **-132.536.202** | -3.28% | -64.44% |

#### Theo Phân khúc khách hàng (`segment`)

| Phân đoạn | Doanh thu Q3 (VNĐ) | Doanh thu Q4 (VNĐ) | Chênh lệch (`Delta`) | Tăng trưởng QoQ | Tỷ trọng đóng góp |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **NEW** | 3.623.592.508 | 3.901.044.863 | **+277.452.355** | +7.66% | +134.89% |
| **REGULAR** | 3.965.583.943 | 3.720.806.895 | **-244.777.048** | -6.17% | -119.01% |
| **PRIORITY** | 3.678.709.118 | 3.851.715.987 | **+173.006.869** | +4.70% | +84.11% |

### 6.2. Phân tích yếu tố tác động tới Tỷ lệ hủy đơn (`Cancel Rate`)

Để tránh rò rỉ dữ liệu thời gian (data leakage), các yếu tố được tách biệt rõ thành nhóm **trước đặt đơn (pre-order)** và **sau đặt đơn (post-order)**:

| Yếu tố phân tích | Nhóm / Mức | Tổng đơn | Số đơn hủy | Tỷ lệ hủy (%) | Nhận định |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Kênh đặt (Pre-order) | APP | 14.996 | 836 | **5.57%** | SOCIAL cao vượt trội (+2,89 điểm % so với APP) |
|  | SOCIAL | 15.084 | 1.276 | **8.46%** |  |
|  | WEB | 15.040 | 889 | **5.91%** |  |
| Mức chiết khấu (Pre-order) | <= trung vị (0.08) | 27.703 | 1.640 | **5.92%** | Đơn chiết khấu > 8% có tỷ lệ hủy cao hơn +1,89 điểm % |
|  | > trung vị (0.08) | 17.417 | 1.361 | **7.81%** |  |
| Vùng địa lý (Pre-order) | BAC | 15.104 | 957 | **6.34%** | Miền TRUNG có tỷ lệ hủy cao nhất (7,21%) |
|  | NAM | 15.145 | 972 | **6.42%** |  |
|  | TRUNG | 14.871 | 1.072 | **7.21%** |  |
| Ngày giao dự kiến (Pre-order) | 0-2 ngày | 2.273 | 153 | **6.73%** | Chênh lệch nhỏ giữa các khung thời gian (6,60%–7,25%) |
|  | 3-4 ngày | 2.263 | 164 | **7.25%** |  |
|  | 5-6 ngày | 2.356 | 162 | **6.88%** |  |
|  | >=7 ngày | 38.228 | 2.522 | **6.60%** |  |
| Số sự kiện hậu mãi (Post-order) | 0 sự kiện | 11.278 | 715 | **6.34%** | Biến hậu kiểm — không dùng để dự báo trước khi chốt đơn |
|  | 1 sự kiện | 11.149 | 772 | **6.92%** |  |
|  | 2 sự kiện | 11.381 | 745 | **6.55%** |  |
|  | >=3 sự kiện | 11.312 | 769 | **6.80%** |  |

## 7. Kiểm thử Tính bất biến khi tái nạp dữ liệu (Idempotency / Replay Batch Test)

Để đảm bảo hệ thống vận hành an toàn khi chạy lại lô dữ liệu (`replay_batch.csv` gồm **1.050 dòng** phát sinh tháng 01/2026, trong đó có 50 mã trùng với lịch sử 2025), pipeline được chạy liên tiếp 2 lần trên cùng tệp đầu vào:

| Lần chạy | Số dòng đầu vào | Nạp mới hợp lệ | Bỏ qua do trùng khóa | Tổng khóa duy nhất sau chạy | Doanh thu nạp mới (VNĐ) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Lần 1** | 1.050 | 1.000 | 50 | **46.120** | 1.006.136.998 |
| **Lần 2** | 1.050 | 0 | 1.050 | **46.120** | 0 |

**Kết luận kiểm thử:** Hệ thống đạt chuẩn **Idempotent 100%** — chạy lại lần 2 không tạo thêm bất kỳ bản ghi trùng lặp hay doanh thu ảo nào (`added_new = 0`, `new_revenue = 0 VNĐ`).

## 8. Khuyến nghị Hành động & Kế hoạch Triển khai (Q1–Q2/2026)

| Ưu tiên | Hạng mục hành động | Căn cứ định lượng từ dữ liệu 2025 | Mục tiêu kỳ vọng |
| :---: | :--- | :--- | :--- |
| **P0** | **Tái thiết kế chính sách chiết khấu Q4 & đặt trần giảm giá theo nhóm hàng** | `r(discount_rate, gross_margin) = -0.8761`; biên LN Q4 rơi từ 34,5% xuống 29,8%; đơn chiết khấu >8% có tỷ lệ hủy 7,81%. | Kéo biên LN gộp trở lại vùng **33,5% – 34,5%** và giảm hủy đơn ảo. |
| **P0** | **Siết xác thực đơn hàng trên kênh `SOCIAL` & khu vực `TRUNG`** | Kênh `SOCIAL` giảm `-10,71%` (`-385,44 tr`) trong Q4 và có tỷ lệ hủy cao nhất **8,46%**; miền `TRUNG` hủy **7,21%**. | Áp dụng xác nhận OTP/đặt cọc nhỏ cho đơn SOCIAL giá trị cao; giảm tỷ lệ hủy SOCIAL xuống dưới **6,5%**. |
| **P1** | **Nhân rộng mô hình tăng trưởng `APP` + `BEAUTY` và kích hoạt lại nhóm `REGULAR` & `HOME`** | `APP` (+12,67%) và `BEAUTY` (+17,77%) dẫn dắt tăng trưởng; ngược lại `HOME` (-10,41%) và `REGULAR` (-6,17%) suy giảm mạnh. | Chuyển dịch tệp khách SOCIAL sang APP bằng voucher độc quyền; triển khai gói giữ chân khách `REGULAR` cho ngành `HOME`. |
| **P1** | **Đưa kiểm soát Schema & Lineage lên cổng nhập liệu (Data Contract)** | 2.880 dòng lỗi (5,94%) chia đều 6 lỗi chuẩn hóa + 480 dòng trùng lặp (0,99%). | Giảm tỷ lệ cách ly (quarantine) xuống **< 1,0%** ngay từ Q1/2026. |

---
*Báo cáo được sinh tự động từ mã nguồn kiểm toán Python (`scripts/generate_report_de04.py`) ngày 06/12/2026. Mọi con số có thể tái lập 100% từ `artifacts/de04/quality_report.json` và `artifacts/de04/report_bundle.json`.*