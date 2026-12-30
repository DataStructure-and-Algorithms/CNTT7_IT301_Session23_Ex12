# Phân tích và thiết kế: phiếu phản biện tự động

## 1. Input / Output

| Hàm | Đầu vào | Đầu ra trong trường hợp thường và các bẫy |
|---|---|---|
| `table_step(func, table)` | Hàm nhận `(sales, k)` và bảng các cặp `((sales, k), expected)` | Trả danh sách số dòng 1-based có kết quả khác `expected` hoặc hàm phát sinh lỗi. Mỗi lần gọi dùng `list(sales)`, nên bản A không thể làm đổi `TABLE`. Bắt cả bẫy hàm lỗi và tiếp tục các dòng sau. |
| `compare_step(func, brute, cases)` | Hàm cần phản biện, hàm chuẩn và danh sách `(sales, k)` | Trả số bộ có kết quả khác chuẩn; ngoại lệ từ lời gọi cũng tính là một bộ sai. Bản sao được đưa cho cả hai hàm để bảo vệ `cases`. |
| `side_effect_step(func, table)` | Hàm cần phản biện và bảng biên | Trả số dòng mà list đối số bị thay đổi sau khi gọi, kể cả khi hàm ném lỗi. So sánh list trước/sau trên một bản sao riêng. |
| `decide(failed_rows, wrong, total, changed_rows)` | Dòng biên sai, số bộ đối chiếu sai, tổng bộ, dòng có tác dụng phụ | Trả `loại bỏ` nếu `wrong > total / 2`; nếu chưa quá nửa mà có lỗi biên hoặc tác dụng phụ thì trả `sửa`; chỉ trả `giữ` khi cả ba sạch. |
| `review(name, func, brute, table, cases)` | Tên, hàm, chuẩn, bảng biên, bộ đối chiếu | Trả đúng năm dòng báo cáo: tiêu đề, kết quả B2, kết quả B3, tác dụng phụ, quyết định. |

Với bảng rỗng, B2 có `0/0` dòng đạt và không có dòng lỗi. Với `cases` rỗng, B3 có `sai 0/0`; `decide([], 0, 0, [])` vẫn là `giữ`. Ngoại lệ không làm dừng cả phiếu. Các helper không làm hỏng bảng hay dữ liệu đầu vào.

## 2. Bước 1: đọc hiểu bốn bản AI

| Bản | Từng dòng làm gì | Dự đoán vấp ở bước nào | Kết quả phiếu |
|---|---|---|---|
| A | Gọi `sales.sort(reverse=True)` để sắp xếp ngay list nhận vào; trả lát cắt `sales[:k]`. | B2 và B3 có thể cho kết quả đúng, nhưng B4 bắt tác dụng phụ: list bị đổi. | `sửa`, vì dữ liệu đầu vào bị thay đổi ở các dòng có ít nhất hai phần tử không vốn giảm dần (bảng ghi 4, 5, 6). Sửa đề xuất: dùng `sorted(sales, reverse=True)[:k]`. |
| B | Tạo `rest` làm bản sao; lặp `k` lần, lấy `max`, thêm vào kết quả rồi xóa một phần tử khỏi `rest`. | B2 dòng 5 và các bộ đối chiếu có `k > len(sales)` gây `ValueError` khi `rest` đã rỗng. B3 ghi lỗi như một bộ sai; không có tác dụng phụ trên list gốc. | `sửa`, vì 54/200 bộ sai, chưa quá nửa. Sửa đề xuất: giới hạn số vòng lặp ở `min(k, len(rest))` (hoặc trả mọi phần tử nếu `k` lớn hơn độ dài). |
| C | Sắp xếp tăng dần rồi lấy `[-k:]`. | B2 các dòng 4–6: thứ tự trả về bị ngược, `k` lớn hơn độ dài trả thiếu, `k=0` trả tất cả. B3 sai 128/200; không đổi list đầu vào. | `loại bỏ`, vì sai hơn nửa số bộ đối chiếu. |
| D | Tạo list đã sắp giảm dần mới, rồi lấy `[:k]`. | Không vấp B2, B3 hay kiểm tra tác dụng phụ. | `giữ`, kết quả sạch ở cả ba bước. |

## 3. Bản C: dòng 3 của bảng và lát cắt `[-0:]`

Ở dòng 3, `sales` là `[5, 5, 5]`, nên sắp tăng dần vẫn là `[5, 5, 5]`; lấy hai phần tử cuối được `[5, 5]`, đúng với expected. Dòng này không thể phát hiện việc thứ tự đang tăng dần vì các phần tử bằng nhau.

Trong Python, `-0` bằng `0`. Vì vậy `sorted(sales)[-0:]` chính là `sorted(sales)[0:]`, trả về toàn bộ list đã sắp tăng dần. Với dòng 6 (`k=0`), kết quả phải là `[]` nhưng C trả mọi phần tử. Khi `k` lớn hơn số phần tử, lát cắt `[-k:]` cũng chỉ lấy tối đa độ dài list, trong khi yêu cầu trả tất cả theo thứ tự giảm dần.

## 4. Giải thuật `side_effect_step` và lưu đồ

Với mỗi dòng bảng, lần lượt:

1. Sao chép `sales` thành list đối số độc lập; lưu thêm một list `before` làm ảnh chụp trước lời gọi.
2. Gọi `func(argument, k)` trong `try`. Nếu hàm ném ngoại lệ, bỏ qua ngoại lệ để vẫn hoàn tất phép kiểm tra tác dụng phụ.
3. So sánh `argument` với `before` sau lời gọi. Nếu khác, thêm số dòng 1-based vào kết quả.
4. Trả danh sách số dòng đã đổi.

Lưu đồ: `Bắt đầu → còn dòng? → tạo argument và before → gọi hàm (bắt ngoại lệ) → argument khác before? → ghi số dòng nếu có → sang dòng kế → trả danh sách`. Cần chụp list trước lời gọi và so sánh cả khi lỗi, vì một hàm có thể xóa phần tử rồi mới báo lỗi. Bản sao ở từng dòng cũng đảm bảo phép đo không làm thay đổi `TABLE`.

## 5. Nhật ký giữ – sửa – loại bỏ

| Bản | Phần mã | Quyết định | Bằng chứng từ phiếu | Dòng sửa đề xuất |
|---|---|---|---|---|
| A | `sales.sort(reverse=True)` rồi `sales[:k]` | sửa | B2 đạt 6/6; B3 sai 0/200; tác dụng phụ tại dòng 4, 5, 6. | Dòng sắp xếp tại chỗ đổi thành `sorted(sales, reverse=True)[:k]`. |
| B | Vòng lặp `for _ in range(k)` lấy max và `remove` | sửa | B2 không đạt dòng 5; B3 sai 54/200; không tác dụng phụ. | Dòng 19, giới hạn vòng lặp để không lấy max từ list rỗng, ví dụ `for _ in range(min(k, len(rest))):`. |
| C | `return sorted(sales)[-k:]` | loại bỏ | B2 không đạt dòng 4, 5, 6; B3 sai 128/200; không tác dụng phụ. | Không sửa bản này; thay bằng bản đúng khác. |
| D | `return sorted(sales, reverse=True)[:k]` | giữ | B2 đạt 6/6; B3 sai 0/200; không tác dụng phụ. | Không cần. |
