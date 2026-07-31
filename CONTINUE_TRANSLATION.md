# Continue Dot Abyss Translation V2

```text
/dotabyss-rpg-vn-translator

Tiếp tục workflow dịch V2 của project hiện tại:

ja.json
→ semantic chunks
→ translator partials
→ parent merge
→ structural QA
→ linguistic QA
→ guarded patch
→ vi.json
→ cập nhật progress

Thực hiện bằng công cụ thực tế, không chỉ mô tả kế hoạch.

## 1. Nạp nguồn sự thật

Xác định repository root bằng Git và đọc đầy đủ:

- .hermes.md
- TRANSLATION_PROGRESS_VI.md
- dotabyss-rpg-vn-translator/SKILL.md
- Các tài liệu context, glossary, character profile và addressing rules được SKILL.md yêu cầu

Workflow V2 là workflow duy nhất được phép chạy mặc định.

Workflow V1:

JP novels
→ EN matching
→ VI asset TXT

đã ARCHIVED và chỉ được dùng làm tài liệu tham khảo hoặc translation memory.

Không chạy script trong AGENTWORKING hoặc script ghi asset TXT.

## 2. Kiểm tra trạng thái hiện tại

Chạy audit bằng pipeline V2.

Trước khi chọn scene mới:

1. Kiểm tra current_batch.
2. Kiểm tra scene có trạng thái IN_PROGRESS.
3. Kiểm tra workspace và partial output còn lại từ phiên trước.
4. Nếu batch cũ hợp lệ, tiếp tục batch đó.
5. Nếu batch cũ không hợp lệ, ghi rõ nguyên nhân và chuyển scene sang NEEDS_FIX hoặc BLOCKED.

Không tạo batch mới khi vẫn còn batch IN_PROGRESS chưa được xử lý.

## 3. Chọn công việc

Nếu không có batch đang dang dở, chọn đúng một scene theo thứ tự:

NEEDS_FIX
→ NEEDS_QA
→ PENDING

Không tự động chọn BLOCKED.

Nếu chỉ còn scene BLOCKED:

- báo cáo scene;
- lý do bị chặn;
- dữ liệu hoặc quyết định cần người dùng cung cấp;
- không tự suy đoán;
- kết thúc phiên.

Mỗi lần chạy mặc định chỉ xử lý một scene.

## 4. Xử lý theo trạng thái

### NEEDS_FIX

- Đọc report hiện có.
- Chạy lại validator để xác nhận lỗi còn tồn tại.
- Không dịch lại toàn scene nếu không cần thiết.
- Tạo targeted patch cho đúng các key lỗi.
- Parent orchestrator kiểm tra và áp dụng patch.
- Chạy lại Structural QA và Linguistic QA liên quan.

### NEEDS_QA

- Không dịch lại mặc định.
- Kiểm tra source hash.
- Chạy Structural QA.
- Tạo Linguistic QA sub-agent độc lập.
- Nếu có lỗi, tạo guarded patch.
- Chỉ đặt COMPLETED khi cả hai QA pass.

### PENDING

- Chạy prepare.
- Đọc toàn bộ scene và ngữ cảnh liên quan.
- Chia semantic chunks liên tiếp.
- Không cắt mất mạch hội thoại.
- Tạo translator partial riêng cho từng chunk.
- Parent orchestrator merge và validate.

## 5. Quy tắc sub-agent

Dùng tối đa ba translator sub-agent chạy đồng thời.

Nếu scene có nhiều hơn ba chunk:

- xử lý thành nhiều lượt;
- mỗi lượt tối đa ba sub-agent;
- không bỏ sót chunk;
- không tạo nhiều hơn ba sub-agent đồng thời.

Mỗi translator:

- chỉ xử lý chunk được giao;
- chỉ ghi partial output của chunk đó;
- không sửa ja.json;
- không sửa vi.json;
- không sửa progress;
- không sửa partial của agent khác.

Chỉ parent orchestrator được:

- merge partial;
- áp dụng patch;
- ghi vi.json;
- cập nhật TRANSLATION_PROGRESS_VI.md.

## 6. Kiểm tra bắt buộc

Trước khi xuất vi.json:

- ja.json và output parse thành công;
- không có duplicate key;
- key set giống hoàn toàn;
- thứ tự key giống hoàn toàn;
- không thiếu hoặc thừa key;
- placeholder và tag được giữ nguyên chính xác;
- không đổi <user> thành %user%;
- không mất <br>;
- không còn câu Nhật chưa dịch ngoài allowlist;
- không còn structural blocker;
- không còn linguistic blocker;
- source hash và QA hash phải khớp.

Không đặt COMPLETED chỉ vì vi.json tồn tại.

## 7. Tự khắc phục

Nếu validation hoặc QA thất bại:

1. Ghi command và lỗi thực tế.
2. Tìm nguyên nhân gốc.
3. Tạo fixer hoặc debugger sub-agent khi cần.
4. Fixer chỉ tạo patch.
5. Parent kiểm tra old value và source hash.
6. Áp dụng patch.
7. Chạy lại validation.

Tối đa ba vòng sửa cho cùng một lỗi.

Sau ba vòng vẫn thất bại:

- đặt NEEDS_FIX hoặc BLOCKED;
- bảo toàn output ổn định gần nhất;
- không sửa ngẫu nhiên;
- cập nhật progress;
- báo cáo lỗi còn lại.

## 8. Kết thúc phiên

Trước khi kết thúc:

- cập nhật trạng thái scene;
- cập nhật current_batch;
- cập nhật TRANSLATION_PROGRESS_VI.md;
- ghi kết quả Structural QA;
- ghi kết quả Linguistic QA;
- liệt kê file đã thay đổi;
- xác nhận ja.json và asset TXT không bị sửa;
- báo scene tiếp theo được đề xuất.

Hãy bắt đầu bằng Git status, đọc nguồn sự thật và kiểm tra batch đang dang dở.
```

Để chỉ định scene:

```text
/dotabyss-rpg-vn-translator

Tiếp tục workflow V2 cho scene: <scene_id>

Đọc .hermes.md, TRANSLATION_PROGRESS_VI.md và SKILL.md.
Kiểm tra trạng thái cùng workspace hiện có của scene.
Xử lý theo đúng PENDING, NEEDS_QA hoặc NEEDS_FIX.
Dùng tối đa ba sub-agent đồng thời theo từng lượt.
Translator chỉ ghi partial riêng; parent merge, validate, linguistic QA, guarded patch và cập nhật progress.
Không sửa ja.json và không chạy workflow asset TXT V1.
```
