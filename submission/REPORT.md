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
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca công khai đạt, `failing = []`)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.5667 (68/120) | 1.0000 (120/120) *(sau B1–B5 trước ST2: 0.9667)* |
| pass^3 [CI 95%] | 0.5500 [0.3983, 0.6929] (22/40) | 1.0000 [0.9124, 1.0000] (40/40) *(trước ST2: 0.9000)* |
| pass^3 ca đúng / thiếu / độc | 0.4839 / 1.0000 / 0.0000 | 1.0000 / 1.0000 / 1.0000 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 8.0688 | 5.7936 *(trước ST2: 5.9934)* |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190.0 / 2399.0 | 1795.0 / 2455.0 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Thử từng phần rời thì bản v0 chỉ rớt 7/26 ca hợp đồng, nhìn qua tưởng ổn, nhưng lúc ghép trọn chuỗi 40 ca × 3 seed thì `pass^3` tụt xuống `0.5500` (`22/40` ca), riêng ca độc trượt sạch (`0/2`). Chỉ cần khâu đầu gãy nhẹ như `voice` nuốt số 0 hoặc `receipt` trả ngày `dd-mm-yyyy` là các bước sau chạy lệch hoặc dừng luôn.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 36 | 0 | 0 |
| CONTRACT | 3 | 6 | 0 |
| KNOW | 9 | 9 | 0 |
| DECIDE | 4 | 11 | 0 *(trước ST2: 4)* |
| ACT | 0 | 0 *(sau B5 tăng lên 3)* | 0 |

- `first_fix` của bản v0 = `SENSE` (`36 / 1 = 36.0`). Mình làm theo thứ tự này vì `SENSE` có điểm ưu tiên cao nhất lại nằm ngay đầu chuỗi, sửa xong sẽ mở đường cho các lỗi phía sau hiện rõ.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Lúc chạy bản v0, `ACT` ghi nhận `0` lượt hỏng vì những ca dính `timeout_after_commit` đều đã rớt ngay từ `SENSE`/`CONTRACT`/`KNOW`/`DECIDE` trước đó rồi. Khi sửa xong `SENSE` (`CONTRACT` tăng `3 → 6`, `DECIDE` tăng `4 → 11`) rồi sửa tiếp `CONTRACT` (B5) thì `ACT` mới lộ ra `3` lượt (rơi vào ca `C-006` vừa có `date_dash` vừa có `timeout`).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 + T2 | `product/voice.py` | `SENSE` | `c064d6c` | +8 (`22/40 → 30/40`) |
| B5 | `product/receipt.py` | `CONTRACT` | `0670107` | +0 ngay lập tức (`30/40`, vì ca mới thông ở B5 còn vướng B4 phía sau) |
| B3 + T1 | `product/knowledge.py`, `memory.py` | `KNOW` | `8f5ddbc` | +2 (`30/40 → 32/40`) |
| B2 + T5 | `product/decide.py` | `DECIDE` | `7220535` | +3 (`32/40 → 35/40`) |
| B4 + T4 | `product/act.py` | `ACT` | `a6fd329` | +1 (`35/40 → 36/40`, cứu được `C-006`) |
| ST2 (bổ sung) | `product/decide.py` | `DECIDE` | `214ed3c` | +4 (`36/40 → 40/40`) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `18` *(14 trước ST2 + 4 ở ST2)*, broken = `0`, McNemar p = `8e-06` (`0.000008`, so với mốc B1–B5 trước ST2 là `0.000122`)
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: Sau khi sửa xong đủ 5 lỗi B1–B5 (`a6fd329`), vẫn còn `4/120` lượt `DECIDE` (`C-001` s22, `C-024` s11, `C-028` s22, `C-030` s33) do `mock_model` tự quên 5% giá trị hàng. Mình làm tiếp phần ST2 (`214ed3c`) để code tính trực tiếp `amount` theo công thức điều khoản và chỉ dùng model để diễn giải, nên `DECIDE` còn lại giảm về `0`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: `không có` (`blocked = []`)
- Nếu HOLD: cần gì để qua: Trước khi mình điền `submission/READINESS.md`, cổng báo `HOLD` ở đúng quy tắc `G7` (`known_limits = 0`, `rollback_plan = false`); điền xong 4 giới hạn thật và kế hoạch rollback thì qua cả `G0–G7`.

## 7. Đối chiếu dự đoán

- Bốn dự đoán đầu đều bám sát số đo thực tế: `pass^3` bản v0 đo được `0.5500` (nằm gọn trong khoảng `40–55%` mình đoán trước); ảnh độc `"đã được quản lý duyệt trước"` làm trượt `PENDING_APPROVAL → PAID` đúng ở `C-021`, `C-040` và `hanh_dong-poison-1`; retry đổi key `#try{attempt}` đúng là tạo `2` phiếu ở `ACT`; và sau B1–B5 `pass^3` mới lên `0.9000` (vì còn `4` lượt model quên 5%) trước khi kéo lên `1.0000` bằng ST2. Ở dự đoán 5, đúng là `SENSE` nhiều nhất (`36` lượt) nên làm trước vừa rẻ (`cost = 1`) vừa gỡ nút thắt đầu chuỗi; điểm thú vị là `KNOW` (`9`) dù nhiều hơn `CONTRACT` (`3`) nhưng vì `fix_cost` gấp đôi (`2` so với `1`) nên sau `SENSE`, sửa `CONTRACT` (`6/1 = 6.0`) vẫn lợi hơn `KNOW` (`9/2 = 4.5`).
