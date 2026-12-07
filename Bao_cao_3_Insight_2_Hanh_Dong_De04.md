# BÁO CÁO PHÂN TÍCH KINH DOANH & ĐỀ XUẤT HÀNH ĐỘNG
## ĐỀ 04: SÀN THƯƠNG MẠI ĐIỆN TỬ CHỢ VIỆT SỐ (NĂM 2025)

> **Cơ sở số liệu:** 100% tính toán và kiểm toán bằng Python trên bộ dữ liệu thực tế `Du_lieu/De_04/` (`48.480` dòng đầu vào = `45.120` sạch + `2.880` cách ly + `480` trùng lặp; kiểm toán độc lập 5/5 KPI lệch `0`).

---

## 1. Giải thích các chỉ số phân tích cốt lõi

| Chỉ số | Công thức & Quy ước tính toán | Giá trị 2025 | Ý nghĩa quản trị |
| :--- | :--- | ---: | :--- |
| **Doanh thu thuần (Revenue)** | ROUND_HALF_UP(quantity × unit_price × (1 - discount_rate)) chỉ tính đơn COMPLETED | **44.863.962.495 VNĐ** | Đạt 96,40% chỉ tiêu 46,54 tỷ (thiếu 1,68 tỷ). |
| **Lợi nhuận gộp & Biên LN gộp** | GP = Revenue - (quantity × unit_cost); Biên LN = GP / Revenue | **14.944.993.459 VNĐ (33,31%)** | Đo hiệu quả sinh lời cốt lõi sau chiết khấu. |
| **Giá trị đơn TB (AOV)** | Tổng Doanh thu thuần / Số đơn COMPLETED | **1.126.527,62 VNĐ** | Tính trên 39.825 đơn hoàn tất. |
| **Tỷ lệ hủy đơn (Cancel Rate)** | Số đơn CANCELLED / Tổng số đơn sạch | **6,65% (3.001 / 45.120)** | Đo rủi ro rơi đơn trong vận hành & bán hàng. |
| **Đóng góp biến động Q3→Q4** | Delta_nhóm / Tổng Delta toàn sàn (+205.682.176 VNĐ) | **+1,83% (+205,68 triệu)** | Tách rõ nhóm kéo tăng và nhóm kéo giảm. |
| **Tương quan Pearson (r)** | Đo mức độ liên hệ tuyến tính (-1 đến +1) trên cặp hợp lệ | **r(CK, Biên LN) = -0.8761** | Giữ nguyên 224 ngoại lai sỉ hợp lệ (Tukey 1.5×IQR). |

---

## 2. Ba Insight trọng yếu (có dẫn chứng số liệu)

### Insight 1 — Chiết khấu sâu trong Q4 ăn mòn trực tiếp biên lợi nhuận và đi kèm tỷ lệ hủy cao hơn

Hệ số tương quan Pearson giữa discount_rate và gross_margin đạt r = -0.8761 (N = 39.825 đơn COMPLETED). Dù doanh thu Q4 cao nhất năm (11,47 tỷ VNĐ; +1,83% so với Q3), biên lợi nhuận gộp rơi mạnh từ vùng ổn định 34,22%–34,65% (T01–T09) xuống chỉ còn 29,69%–29,99% (T10–T12), làm lợi nhuận gộp Q4 (3,43 tỷ) giảm -464,98 triệu VNĐ so với Q3 (3,89 tỷ). Đáng chú ý, nhóm đơn giảm giá > 8% có tỷ lệ hủy 7,81%, cao hơn +1,89 điểm % so với nhóm <= 8% (5,92%), trong khi promo_index gần như không tạo cú hích doanh thu (r = -0.0110).

### Insight 2 — Tăng trưởng Q3→Q4 phân hóa cực mạnh: APP & BEAUTY gánh toàn bộ đà sụt giảm của SOCIAL & HOME

Mức tăng ròng +205,68 triệu VNĐ (+1,83%) từ Q3 lên Q4 che giấu sự phân hóa lớn: kênh APP (+475,39 triệu; +12,67%; đóng góp +231,13%) và nhóm BEAUTY (+501,89 triệu; +17,77%; đóng góp +244,01%) dẫn dắt tăng trưởng. Ngược lại, kênh SOCIAL giảm mạnh -385,44 triệu (-10,71%) và có tỷ lệ hủy cao nhất toàn sàn (8,46% vs APP 5,57% và WEB 5,91%); nhóm HOME giảm -301,38 triệu (-10,41%) và tệp khách REGULAR giảm -244,78 triệu (-6,17%).

### Insight 3 — Tỷ lệ hủy tăng vọt cuối năm tập trung ở SOCIAL & miền TRUNG; ngày giao dự kiến ít liên hệ với điểm hậu mãi

Tỷ lệ hủy toàn sàn leo thang liên tiếp trong Q4: 8,12% (T10) → 8,81% (T11) → 9,30% (T12), trong khi miền TRUNG có tỷ lệ hủy cao nhất (7,21% vs BAC 6,34%, NAM 6,42%). Ở chiều thông tin giao hàng trước đặt đơn (pre-order), khung dự kiến 3–4 ngày có tỷ lệ hủy cao nhất (7,25%) so với >=7 ngày (6,60%) và 0–2 ngày (6,73%); tương quan giữa delivery_days và event_score_mean gần bằng 0 (r = +0.0020; N = 29.834). Điều này chỉ ra rủi ro hủy nằm ở khâu xác nhận đơn & minh bạch cam kết giao hàng theo vùng/kênh hơn là độ dài thời gian giao đơn thuần.

---

## 3. Hai Hành động đề xuất (Điều chỉnh Ưu đãi & Thông tin giao hàng)

### Hành động 1 (Điều chỉnh Ưu đãi): Đặt trần chiết khấu động & chuyển ưu đãi sang voucher đạt ngưỡng trên APP

- **Đối tượng áp dụng:** Đơn hàng có mức giảm giá > 8% (17.417 đơn/năm), ưu tiên kênh SOCIAL, ngành HOME và tệp khách REGULAR trong mùa cao điểm Q4.
- **Cách thực hiện:** Áp trần chiết khấu trực tiếp <= 8% theo nhóm hàng; chuyển ngân sách giảm giá sâu sang voucher độc quyền trên APP kèm ngưỡng đơn tối thiểu (>= 1,1 triệu VNĐ gần mức AOV); cắt giảm đẩy promo_index dàn trải (r = -0.0110) và triển khai gói giữ chân khách REGULAR cho ngành HOME.
- **KPI theo dõi:** Biên lợi nhuận gộp quay về >= 33,5%; Tỷ lệ hủy nhóm giảm giá cao giảm từ 7,81% xuống <= 6,0%; AOV duy trì >= 1,13 triệu VNĐ; Tỷ trọng doanh thu kênh APP tăng >= +3 điểm %.
- **Giới hạn & Rủi ro cần kiểm soát:** Dữ liệu 2025 mang tính quan sát (chưa có thử nghiệm A/B ngẫu nhiên để đo chính xác độ co giãn cầu theo giá); việc cắt giảm chiết khấu sâu đột ngột có thể làm chậm tăng trưởng tệp khách NEW nếu đối thủ vẫn trợ giá mạnh.

### Hành động 2 (Điều chỉnh Thông tin giao hàng): Minh bạch hóa cam kết giao hàng (ETA) & xác nhận sớm đơn SOCIAL / miền TRUNG

- **Đối tượng áp dụng:** Đơn đặt qua kênh SOCIAL (15.084 đơn, hủy 8,46%), khu vực miền TRUNG (14.871 đơn, hủy 7,21%) và nhóm khung giao dự kiến 3–4 ngày (tỷ lệ hủy cao nhất 7,25%).
- **Cách thực hiện:** Hiển thị khung ngày giao dự kiến sát thực tế theo từng zone_id ngay tại bước thanh toán (tránh cam kết mơ hồ ở mốc 3–4 ngày); kích hoạt xác nhận tự động qua Zalo/SMS/OTP trong 2 giờ đầu cho đơn SOCIAL/COD giá trị cao; gửi thông báo trạng thái vận chuyển chủ động thay vì để khách phải tự mở yêu cầu hỗ trợ.
- **KPI theo dõi:** Tỷ lệ hủy kênh SOCIAL giảm từ 8,46% xuống <= 6,5%; Tỷ lệ hủy miền TRUNG giảm từ 7,21% xuống <= 6,3%; Tỷ lệ hủy toàn sàn Q4 giảm về <= 6,5%; Tỷ lệ giao đúng hạn SLA >= 95%.
- **Giới hạn & Rủi ro cần kiểm soát:** Bộ dữ liệu hiện tại mới có số ngày giao dự kiến (delivery_days — pre-order) và số sự kiện hậu mãi (event_count — post-order), chưa có thời gian giao thực tế (actual delivery time) và mã lý do hủy chi tiết của khách; cần bổ sung 2 trường này và thí điểm A/B tại 2–3 zone miền TRUNG trước khi nhân rộng.

---

## 4. Bảng phân công phần việc của các thành viên

| Thành viên / Vai trò | Hạng mục phụ trách chính | Sản phẩm bàn giao (Artifacts) | Tỷ trọng | Trạng thái |
| :--- | :--- | :--- | :---: | :---: |
| **Thành viên 1 (Nhóm trưởng / Orchestrator)** | Thiết kế kiến trúc Agent 4 giai đoạn – 3 Chốt kiểm tra (HITL), điều phối Localhost (:3000 & :8501), tổng hợp báo cáo điều hành | `app.py, index.html, Báo cáo tổng hợp` | 25% | **Hoàn thành** |
| **Thành viên 2 (Data Engineer — Skill 1)** | Xây dựng data_prep: gắn lineage, làm sạch zero-imputation, đối soát 48.480 dòng, chống fan-out events.csv (79.125 → 45.120) | `prep_de04.py, clean/quarantine/duplicates.csv, quality_report.json` | 25% | **Hoàn thành** |
| **Thành viên 3 (Data Analyst — Skill 2 & 3)** | Thực hiện EDA (ddof=1, Tukey 1.5×IQR, tương quan Pearson), tính KPI 12 tháng & kiểm toán độc lập 5 KPI bằng csv + Decimal | `eda.py, kpi.py, monthly_unit_kpi.csv, run_8_tests_de04.py` | 25% | **Hoàn thành** |
| **Thành viên 4 (BI & Diagnostics — Skill 4 & Slide)** | Phân tích đóng góp Q3→Q4 (4 chiều), tách yếu tố hủy Pre/Post-order, đề xuất 2 hành động, dựng biểu đồ & Slide chuẩn RikkeiEdu | `diag.py, 4 biểu đồ EDA web, Slide thuyết trình (.pptx)` | 25% | **Hoàn thành** |

---
*Báo cáo được xuất ngày 07/12/2026. Bạn có thể thay tên thật của từng thành viên vào mục 4 trước khi nộp.*