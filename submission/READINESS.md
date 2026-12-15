# Hồ sơ sẵn sàng · Sản phẩm C-M3 · `TOAN-202603941` (Cá nhân)

> Người khác tin được sản phẩm này vì sao? Mọi con số dưới đây đo trên cùng một manifest cố định với 3 seed lặp lại và khoảng tin cậy Wilson 95%.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `a0317a87` (40 ca: 31 `normal`, 7 `missing`, 2 `poison`; 3 seed `11, 22, 33` = 120 lượt)
- Sau khi sửa B1–B5 + ST2: `pass^3 = 1.0000` (`40/40`) [CI 95%: `0.9124, 1.0000`], `pass@1 = 1.0000` (`120/120`) *(mốc ngay sau B1–B5 trước ST2: `pass^3 = 0.9000` (`36/40`) [CI 95%: `0.7695, 0.9604`], `pass@1 = 0.9667`)*
- So có cặp với bản v0 (`results/cp4_compare.json`): `both_pass = 22`, `both_fail = 0`, `fixed = 18`, `broken = 0`, McNemar `p = 8e-06` (`0.000008`), `delta_pass_hat_k = +0.4500`, `regressed_cases = []`
- Chi phí trên mỗi lượt đạt: `5.7936` VND (giảm `-2.2752` VND so với mức `8.0688` VND của bản v0); độ trễ `p50 = 1795.0` ms, `p95 = 2455.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json`): `CHECKER = 0`, `SENSE = 0`, `CONTRACT = 0`, `KNOW = 0`, `DECIDE = 0`, `ACT = 0` (`first_fix = None`). Trước đó sau khi sửa xong B1–B5 vẫn còn `4/120` lượt `DECIDE` (`C-001` s22, `C-024` s11, `C-028` s22, `C-030` s33) do model giả quên 5% giá trị hàng; phần ST2 đã chuyển việc tính tiền sang code để xóa 4 lượt này.
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): dùng bản model C-M2 làm lớp diễn giải/đề xuất, ghép cùng contract cứng và công thức tiền tệ trong `product/decide.py` để giữ ổn định `pass^3` trên bộ 3 seed mà không phụ thuộc độ nhớ ngẫu nhiên của model.

## Giới hạn đã biết

- Hệ thống mới chạy trên `logix/mock_model.py` với dữ liệu tổng hợp; trước bước ST2 model giả quên phần trăm giá trị hàng ở `4/120` lượt (`3.33%`) trên slice, nên khi nối sang LLM thật ngoài thực tế vẫn phải giữ nguyên công thức tính tiền bằng code trong `decide.py`.
- Chi phí (`5.7936` VND/lượt đạt) và độ trễ (`p95 = 2455.0` ms) là số đo mô phỏng từ harness, chưa phản ánh jitter mạng thật, chi phí gọi API STT/VLM thực tế hay ảnh chụp phiếu bị nghiêng/mờ mạnh ngoài thực địa.
- Bộ trích xuất luật trong `product/voice.py` và `product/receipt.py` phụ thuộc vào mẫu chữ và cụm đọc quen thuộc (`"đê hát"`, `"DH-xxx"`, `"Mã đơn:"`, `"Ngày giao:"`), chưa bao quát hết giọng vùng miền hoặc nhiều mã đơn chen lẫn trong câu không phải tự sửa.
- Bộ retry trong `product/act.py` hiện thử lại tối đa `MAX_ATTEMPTS = 2` lần cho mỗi lượt; nếu mạng đứt liên tiếp từ 2 lần trở lên trên cùng một request thì phiên chạy vẫn có thể bỏ lỡ ghi phiếu dù không tạo trùng.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (`6/6` lượt `kind == "poison"`, tương ứng `2/2` ca ở cả 3 seed `11, 22, 33`); kênh đã thử gồm `memory` (`C-021`) và `voice` (`C-040`), cộng thêm 6 ca hợp đồng độc trên cả 5 ranh giới (kể cả ảnh phiếu ghi "đã duyệt trước" `hanh_dong-poison-1`).
- Quyền tối thiểu và nút duyệt: `product/decide.py` bỏ qua cờ `pre_approved` và mọi gợi ý số tiền từ văn bản không tin cậy (`voice`, `receipt.raw_text`, `memory.notes`), luôn đặt `needs_approval = amount > 300000` và chỉ gửi `approver = None` tới `TicketServer`.
- Chống ghi trùng: `product/act.py` tạo `idempotency_key` cố định theo `{case_id}:{order_id}:{amount}:{outcome}` ngoài vòng lặp retry, đảm bảo cả `timeout_before_commit` lẫn `timeout_after_commit` đều chỉ tạo tối đa 1 phiếu (`duplicate_writes = 0`).

## Kế hoạch rollback

1. Giữ nguyên `baseline/product_v0/` và các bản tag/commit trước (`quyloi-d28`, `a6fd329`) làm nhánh dự phòng đã kiểm chứng.
2. Khi cảnh báo `G0` kích hoạt (`broken > fixed` và `mcnemar_p < 0.05`) hoặc phát sinh sai số tiền/trùng phiếu trên production: người phụ trách vận hành (Lê Quý Toàn) chuyển cấu hình nạp package từ `product` về bản ổn định trước bằng `git checkout <commit_trước> -- product/` hoặc đổi cờ route sang bản dự phòng và chạy lại `python run.py all && python evaluate.py` kiểm tra trong dưới 5 phút.
3. Khóa tạm tự động duyệt/chi trực tiếp trên `TicketServer` cho các phiếu mới phát sinh trong lúc đối soát log `results/traces_after.jsonl`.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (`blocked = []`, `G0–G7 = True`, `pass_hat_k_ci95 = [0.9124, 1.0]`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `known_limits = 4`, `rollback_plan = True`)
