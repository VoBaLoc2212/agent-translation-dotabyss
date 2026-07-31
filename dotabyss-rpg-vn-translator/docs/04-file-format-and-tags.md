# 04. Định dạng file, tag và placeholder

## Phạm vi hiện hành: JSON của workflow V2

Nguồn và output V2:

```text
dotabyss-translation-main/translations/novels/<scene_id>/ja.json
dotabyss-translation-main/translations/novels/<scene_id>/vi.json
```

Phần kỹ thuật là bất biến. **Không dịch key JSON; chỉ dịch string value được xác định là văn bản hiển thị.**

## Bất biến cấu trúc JSON

`vi.json` phải bảo toàn so với `ja.json`:

- toàn bộ key và key path;
- thứ tự key khi pipeline yêu cầu so thứ tự;
- cấu trúc object và array;
- thứ tự và độ dài array;
- kiểu value;
- number, boolean và null;
- key/ID kỹ thuật nằm trong value nếu đã được xác định là bất biến.

Không quét tiếng Nhật trên toàn file để kết luận lỗi: key tiếng Nhật là hợp lệ và phải giữ nguyên. Chỉ quét phần **value bản dịch**, sau đó review thủ công các trường hợp tên riêng, tiếng tượng thanh hoặc nội dung được chủ ý giữ lại.

## Tag và placeholder

Giữ nguyên chính xác số lượng và cú pháp của các thành phần như:

```text
<br>
<size=80%>
<size\=80%>
<line-height=...>
<align=...>
<color=...>
<b>
<i>
<user>
%s
%d
{0}
{name}
{{variable}}
${variable}
\n
\r\n
\t
%%
```

Không dịch tên tag, tự thêm/bớt tag, đổi `=` và `\=`, hoặc sửa escape để file “đẹp hơn”. Placeholder chỉ được đổi vị trí khi ngữ pháp bắt buộc **và** cơ chế placeholder đã được xác nhận hỗ trợ; nếu chưa chắc, giữ nguyên thứ tự và ghi QA note.

## Escape và xuống dòng

Phân biệt:

- newline thật trong file;
- chuỗi escape JSON như `\n`;
- tag hiển thị như `<br>`.

Không tự chuyển đổi giữa ba dạng này. Khi serialize, phải dùng JSON serializer và kiểm tra parse lại; không ghép JSON bằng thao tác thay chuỗi mù quáng.

## Encoding và thay đổi ngoài ý muốn

- Giữ UTF-8/BOM và newline theo quy ước hiện có khi có thể.
- Không normalize Unicode trên toàn file.
- Không tạo whitespace churn hoặc reorder key hàng loạt.
- Diff cuối chỉ được thay đổi value thuộc phạm vi dịch.

## Structural QA tối thiểu cho V2

Với mỗi scene:

1. `ja.json` và `vi.json` đều parse thành công.
2. Key path và thứ tự key khớp hoàn toàn.
3. Kiểu value, cấu trúc array và độ dài array không đổi.
4. Tag, placeholder và escape sequence tương ứng được bảo toàn.
5. Không thiếu, thừa, trùng hoặc rỗng value ngoài chủ ý có ghi log.
6. Không còn marker nội bộ hoặc lời giải thích trong value.
7. Không còn tiếng Nhật sót không chủ ý trong value.
8. Diff không chạm key hoặc file ngoài phạm vi.

Structural QA PASS không đồng nghĩa Linguistic QA PASS; scene phải vượt qua cả hai cổng.

## Phụ lục lịch sử: asset TXT của V1

> **ARCHIVED — chỉ áp dụng khi người dùng yêu cầu rõ workflow V1.** Nội dung phần này không phải quy tắc format mặc định của V2.

Asset TXT V1 dùng dấu phẩy ASCII `,` làm delimiter mà không quote field. Khi xử lý V1:

- giữ nguyên dấu phẩy delimiter;
- đổi dấu phẩy trong lời dịch thành `‚` (U+201A);
- so số delimiter từng dòng;
- không dùng Find/Replace mù quáng.

Quy tắc `,`/`‚` này **không áp dụng cho string value JSON của V2**. Trong V2, dùng dấu câu tiếng Việt tự nhiên và để JSON serializer escape nội dung đúng chuẩn.
