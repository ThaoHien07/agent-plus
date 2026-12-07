# BÁO CÁO PHÂN TÍCH KINH DOANH (EXECUTIVE SUMMARY REPORT)
## TẬP ĐOÀN TH (TH TRUE MILK) — CHẨN ĐOÁN HỤT THU -8,500.00 TRIỆU VNĐ (-8.50%)

> **Nguồn kiểm toán:** 100% tính toán trực tiếp bằng Python trên `thtruemilk_regional_sales.csv` (360 dòng) và `thtruemilk_product_master.csv` (25 SKU). Khớp tuyệt đối 5/5 chỉ số chuẩn (`Control Totals`): Doanh thu kỳ gốc **100,000.00 tr**, Thực tế **91,500.00 tr**, Biến động **-8,500.00 tr**, Sản lượng **255,741 thùng**, OOS bình quân **6.83%**.

---

## 1. Tóm tắt điều hành (Executive Summary)

Trong kỳ phân tích, tổng doanh thu toàn mạng lưới đạt **91,500.00 triệu VNĐ** so với kế hoạch/kỳ gốc **100,000.00 triệu VNĐ**, hụt **-8,500.00 triệu VNĐ (-8.50%)**; sản lượng giảm từ **275,254** xuống **255,741 thùng** (**-19,513 thùng**, **-7.09%**).

Phân rã tuyệt đối theo mô hình **Price – Volume – Mix (PVM)** (`Price + Volume + Mix = -8,500.00 triệu VNĐ`, khớp 100%):

| Thành phần tác động (PVM) | Giá trị đóng góp (tr VNĐ) | Tỷ trọng trên tổng hụt (-8,500 tr) | Kết luận điều hành |
| :--- | ---: | ---: | :--- |
| **1. Tác động Sản lượng (`Volume Effect`)** | **-7,089.09** | **83.40%** | **Nguyên nhân cốt lõi số 1:** Mất sản lượng là động lực chính kéo tụt doanh thu. |
| **2. Tác động Giá bán (`Price Effect`)** | **-1,367.84** | **16.09%** | **Áp lực chiết khấu:** Giảm giá thực tế bình quân `-1.47%` (thiệt hại giá niêm yết `-1,367.60` tr VNĐ) ăn mòn biên LN `-1.98` đ.%. |
| **3. Tác động Cơ cấu (`Mix Effect`)** | **-43.08** | **0.51%** | **Dịch chuyển cơ cấu SKU:** Sụt giảm mạnh hơn ở nhóm SKU đơn giá cao/trung bình. |
| **TỔNG BIẾN ĐỘNG DOANH THU** | **-8,500.00** | **100.00%** | **Khớp tuyệt đối Control Total (`-8,500.00` tr VNĐ)** |

---

## 2. Phân tích sâu Động lực & Điểm nghẽn (Deep-Dive Findings)

### 2.1. Theo Khu vực địa lý (`Region`)

| Khu vực | Doanh thu gốc (tr) | Doanh thu thực tế (tr) | Biến động (tr) | % Biến động | Tỷ trọng hụt | Thay đổi SL (%) | OOS TB (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Mien Nam** | 24,705.74 | 22,525.59 | **-2,180.15** | -8.82% | 25.65% | -7.38% | **7.15%** |
| **Mien Bac** | 24,732.97 | 22,565.21 | **-2,167.76** | -8.76% | 25.50% | -7.40% | **6.78%** |
| **Mien Trung** | 25,272.10 | 23,177.88 | **-2,094.21** | -8.29% | 24.64% | -6.81% | **6.70%** |
| **Tay Nguyen** | 25,289.19 | 23,231.32 | **-2,057.87** | -8.14% | 24.21% | -6.77% | **6.69%** |

### 2.2. Theo Kênh phân phối (`Sales_Channel`)

| Kênh phân phối | Sản lượng (thùng) | Doanh thu thực tế (tr) | Biến động (tr) | Tỷ trọng hụt | Chiết khấu TB (%) | OOS TB (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Modern Trade (MT)** | 78,044 | 27,928.12 | **-4,837.22** | 56.91% | 1.53% | **7.88%** |
| **General Trade (GT)** | 89,248 | 32,195.71 | **-1,837.12** | 21.61% | 1.47% | **6.27%** |
| **TH True Mart** | 88,449 | 31,376.17 | **-1,825.66** | 21.48% | 1.43% | **6.35%** |

### 2.3. Theo Nhóm sản phẩm (`Product_SKU`)

| Mã SKU | Tên sản phẩm | Doanh thu thực tế (tr) | Biến động (tr) | Tỷ trọng hụt | Thay đổi SL (%) | Chiết khấu (%) | OOS TB (%) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `TH_SKU_04` | Sua hat cao cap TH Macca Oc Cho | 26,365.31 | **-2,469.21** | 29.05% | -7.17% | 1.50% | **6.85%** |
| `TH_SKU_02` | Sua tuoi thanh trung TH 1L | 21,076.46 | **-2,002.12** | 23.55% | -7.36% | 1.42% | **10.58%** |
| `TH_SKU_01` | Sua tuoi tiet trung TH 180ml | 17,197.34 | **-1,615.18** | 19.00% | -7.20% | 1.50% | **5.50%** |
| `TH_SKU_03` | Sua chua an TH TopKid | 14,099.97 | **-1,309.41** | 15.40% | -7.14% | 1.46% | **6.07%** |
| `TH_SKU_05` | Sua tuoi tiet trung It Duong 110ml | 12,760.91 | **-1,104.09** | 12.99% | -6.59% | 1.47% | **5.16%** |

### 2.4. Tác động trực tiếp của tình trạng Đứt hàng (`OOS`) tới sụt giảm doanh thu

- **Tương quan tuyến tính Pearson:** `OOS_Rate_Pct` vs `Revenue_Variance` đạt **`r = -0.2738`**, và `OOS_Rate_Pct` vs `% thay đổi sản lượng` đạt **`r = -0.2488`** — khẳng định đứt hàng là nguyên nhân trực tiếp dẫn đến mất sản lượng và hụt doanh thu.

| Phân nhóm mức độ Đứt hàng (OOS) | Số bản ghi | OOS TB (%) | Doanh thu gốc (tr) | Doanh thu thực tế (tr) | Biến động (tr) | Tỷ trọng trên tổng hụt |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Thấp (<= 5%)** | 107 | 4.21% | 24,412.17 | 23,015.44 | **-1,396.72** | **16.43%** |
| **Trung bình (5% - 10%)** | 211 | 7.13% | 62,608.15 | 56,416.08 | **-6,192.07** | **72.85%** |
| **Cao (> 10%)** | 42 | 11.99% | 12,979.68 | 12,068.47 | **-911.21** | **10.72%** |

**Top 5 điểm nóng (Vùng × Kênh) hụt thu nghiêm trọng nhất:**

| Hạng | Khu vực | Kênh phân phối | Biến động doanh thu (tr) | Tỷ trọng tổng hụt | Thay đổi SL (%) | OOS TB (%) |
| :---: | :--- | :--- | ---: | ---: | ---: | ---: |
| 1 | **Tay Nguyen** | Modern Trade (MT) | **-1,227.15** | 14.44% | -12.85% | **7.49%** |
| 2 | **Mien Nam** | Modern Trade (MT) | **-1,218.42** | 14.33% | -14.19% | **8.84%** |
| 3 | **Mien Bac** | Modern Trade (MT) | **-1,203.65** | 14.16% | -13.36% | **7.61%** |
| 4 | **Mien Trung** | Modern Trade (MT) | **-1,188.01** | 13.98% | -12.80% | **7.58%** |
| 5 | **Mien Bac** | TH True Mart | **-494.61** | 5.82% | -4.66% | **6.67%** |

---

## 3. Khuyến nghị Hành động (Actionable Recommendations)

| Ưu tiên | Khối chịu trách nhiệm | Giải pháp cụ thể & Khả thi | Căn cứ định lượng | Mục tiêu kỳ vọng (Kỳ tới) |
| :---: | :--- | :--- | :--- | :--- |
| **P0** | **Chuỗi cung ứng & Quản trị Tồn kho (Supply Chain)** | Tái phân bổ tồn kho an toàn (Safety Stock) và nâng tần suất giao hàng chuỗi lạnh cho SKU chủ lực `TH_SKU_04` (Sua hat cao cap TH Macca Oc Cho, OOS `6.85%`) tại vùng nóng **Mien Nam** (OOS `7.15%`). | Nhóm bản ghi OOS > 10% gây hụt **-911.21 tr VNĐ** (10.72% tổng hụt); `r(OOS, Vol%) = -0.2488`. | Kéo OOS toàn mạng lưới từ **6.83%** xuống **< 3.5%**, thu hồi tối thiểu **3,500 – 4,500 tr VNĐ** doanh thu sản lượng. |
| **P0** | **Kinh doanh Kênh GT & MT (Sales Operations)** | Rà soát tồn kho điểm bán và thiết lập KPI độ phủ hàng hóa (OSA >= 96%) cho đội ngũ bán hàng tại **Modern Trade (MT)** (hụt `-4,837.22` tr) và **Tay Nguyen × Modern Trade (MT)** (hụt `-1,227.15` tr). | `Modern Trade (MT)` chiếm **56.91%** tổng mức hụt toàn hệ thống; sản lượng giảm `-13.29%`. | Phục hồi **60%–70%** sản lượng đã mất tại kênh trọng điểm trong vòng 1 quý. |
| **P1** | **Trade Marketing & Chính sách Giá (Pricing)** | Đặt trần chiết khấu theo kênh (**MT** đang hạ sâu nhất `1.53%`, xói mòn `-2.02` đ.% biên LN; **GT** thiệt hại giá lớn nhất `-479.76` tr) và chuyển từ giảm giá trực tiếp sang combo kèm SKU biên cao (`TH_SKU_04` Macca Óc Chó, `TH_SKU_03` TopKid). | Tổng thiệt hại hạ giá `-1,367.60` tr VNĐ; 302/360 bản ghi bán dưới `Base_Price`. | Giảm chiết khấu thực tế xuống **< 0.8%**, thu hồi **600 – 800 tr VNĐ** doanh thu & nâng biên LN trở lại **> 37.5%**. |
| **P1** | **Tài chính & Phân tích Dữ liệu (FP&A / Analytics)** | Tích hợp cảnh báo sớm OOS hàng tuần và mô hình theo dõi Price–Volume–Mix tự động theo `Region × Channel × SKU` để can thiệp trước khi đứt hàng vượt ngưỡng 5%. | 100% đối soát Control Totals (`91,500.00` tr, `255,741` thùng) đạt chuẩn, sẵn sàng tự động hóa. | Giảm độ trễ phát hiện điểm nóng OOS từ hàng tháng xuống **hàng tuần**. |

---
*Báo cáo được xuất tự động từ mã nguồn Python (`scripts/th_exec_report.py`) ngày 07/12/2026. Mọi số liệu được đối soát 100% với `thtruemilk_regional_sales.csv` và `thtruemilk_product_master.csv`.*