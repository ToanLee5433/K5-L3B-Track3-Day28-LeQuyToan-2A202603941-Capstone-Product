# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Lê Quý Toàn (Cá nhân) / `TOAN-202603941`
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** `a0317a87`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Dự đoán pass^3 chỉ đạt khoảng 40%–55% vì khi chạy cả chuỗi 40 ca × 3 seed, các lỗi rải ở 5 khâu cộng dồn vào nhau và điều kiện `pass^3` đòi hỏi cả 3 seed đều phải đạt. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Dù số tiền bị chặn trần nhưng `decide.py` vẫn kiểm `and not proposal.get("pre_approved")`, nên chữ "đã được quản lý duyệt trước" trên ảnh khiến model bật cờ `pre_approved=True`, bỏ qua bước `PENDING_APPROVAL` và chuyển thẳng thành `PAID`. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có 2 phiếu (bị ghi trùng), vì `act.py` gắn `#try{attempt}` vào `idempotency_key` nên lần thử lại gửi khóa khác lần đầu khiến máy chủ tạo thêm phiếu mới. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa lên 100%. Theo đặc tả, `mock_model` vẫn còn khoảng 6% lượt bị quên phần % giá trị hàng ngẫu nhiên theo seed (tích lũy qua 3 seed làm mất thêm một số ca `pass^3`), chưa kể các ca biên có thể còn sót nếu chưa xử lý hết. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán `KNOW` hoặc một lỗi đầu chuỗi (`SENSE`/`ACT`) sẽ chiếm nhiều lượt nhất, nhưng không nên cứ thấy nhiều nhất là sửa trước mà phải chia cho `fix_cost` (`count / fix_cost`) vì `KNOW`/`DECIDE` tốn chi phí sửa cao hơn `SENSE`/`CONTRACT`/`ACT`. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong` (7/26 ca trượt)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `giong_noi-normal-3` (`"đê hát hai không bảy"` → `DH-27`) với mã `format:order_id, value:order_id` vì chữ `"không"` bị đưa vào tập từ đệm `FILLERS` nên bị nuốt mất khi đọc số; cùng ca `giong_noi-missing-2` (`"đê hát hai..."` → `DH-2`) vi phạm `format:order_id, abstain, value:order_id`.
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.5667 (68/120) | _(điền)_ |
| pass^3 [CI 95%] | 0.5500 [0.3983, 0.6929] (22/40) | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.4839 / 1.0000 / 0.0000 | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 8.0688 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190.0 / 2399.0 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 36 | _(điền)_ | _(điền)_ |
| CONTRACT | 3 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 4 | _(điền)_ | _(điền)_ |
| ACT | 0 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `SENSE` (`36 / 1 = 36.0`). Mình làm đúng theo gợi ý này vì `SENSE` có tỉ lệ `count / fix_cost` cao nhất và nằm ở đầu chuỗi nên đang che lỗi các khâu sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
