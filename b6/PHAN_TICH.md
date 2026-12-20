# PHÂN TÍCH - Hasaki Cart Merge CLI

## Thiết kế và I/O

Giỏ hàng được lưu bằng `dict[str, int]`: khóa là SKU viết hoa, giá trị là số lượng. Giỏ ban đầu là `SRM0101: 2`, `TONER22: 1`. Các hàm nghiệp vụ nhận/trả dữ liệu hoặc ném `ValueError`; không đọc bàn phím và không in ra màn hình. `main.py` xử lý nhập/xuất và hiện lỗi rồi tiếp tục menu.

| Chức năng | Input | Output thường | Lỗi / trường hợp biên |
|---|---|---|---|
| 1. Xem giỏ | Lựa chọn `1` | In các cặp SKU và số lượng theo thứ tự khóa | Giỏ rỗng in `Giỏ hàng trống.` |
| 2. Thêm | Một dòng `SKU xSỐ` | Chuẩn hóa SKU viết hoa, cộng số lượng; in tổng mới | SKU viết thường vẫn gộp vào khóa cũ, không đổi vị trí. Dòng sai in `Dòng sản phẩm sai dạng: <dòng>`. Nếu tổng > 50 in `Mỗi sản phẩm tối đa 50 cái: <SKU>` và giữ số cũ |
| 3. Bỏ | SKU | Xóa SKU khỏi giỏ | Nếu không tồn tại in `Giỏ không có <SKU>` |
| 4. Dán nhiều dòng | Nhiều dòng phân cách bởi `;` | Thêm tất cả, gộp SKU lặp lại và giữ thứ tự lần đầu | Phân tích và kiểm tra toàn bộ trên bản sao trước. Chỉ cần một dòng sai hoặc tổng vượt 50 thì báo lỗi và giỏ thật không thay đổi |
| 5. Đo bộ nhớ | Lựa chọn `5` | In `sys.getsizeof` của list, set, dict tại n = 1.000, 10.000, 100.000 | Chỉ tính vùng chứa container, không tính các chuỗi SKU |
| 6. Thoát | Lựa chọn `6` | Dừng vòng lặp | Lựa chọn khác in `Lựa chọn không hợp lệ.` và menu tiếp tục |

SKU hợp lệ gồm 4-10 chữ cái/chữ số ASCII; không phân biệt hoa thường. Số lượng trên một dòng là số nguyên từ 1 đến 50. Thiếu `x`, SKU ngắn, ký tự lạ, dòng rỗng, số lượng 0, 51 hoặc thập phân đều bị từ chối. Khoảng trắng xung quanh và quanh dấu `x` được chấp nhận.

## Luồng xử lý

1. Khởi tạo dict giỏ hàng bằng hai sản phẩm ban đầu.
2. Lặp menu đến khi lựa chọn 6 (hoặc kết thúc đầu vào).
3. Thêm một dòng: kiểm tra mẫu và số lượng, chuẩn hóa SKU, tính tổng; chỉ cập nhật dict nếu tổng không quá 50.
4. Dán nhiều dòng: tách bằng `;`, phân tích hết, sau đó áp dụng lần lượt lên dict tạm để kiểm tra tổng trùng lặp. Nếu tất cả hợp lệ mới cập nhật dict thật.
5. In lỗi nghiệp vụ, không kết thúc chương trình; tiếp tục menu.

## Lựa chọn dict và độ phức tạp

Với dict, tìm SKU và cập nhật số lượng trùng lặp có thời gian trung bình O(1); thêm khóa mới trung bình O(1) amortized. Python dict giữ thứ tự chèn: cập nhật khóa có sẵn không đổi thứ tự, khóa mới được thêm vào cuối. Xóa rồi thêm lại sẽ đưa khóa đó xuống cuối.

Với list các cặp `(SKU, so_luong)`, mỗi lần thêm phải quét tối đa k dòng để tìm SKU, tốn O(k); một loạt n dòng có thể tốn O(n²) khi giỏ lớn dần. Dict đổi lại cần bộ nhớ lớn hơn và có thể có trường hợp xấu O(k) nếu va chạm hash bất thường, nhưng với SKU thông thường thì phù hợp hơn cho giỏ sỉ. Bộ nhớ chuỗi SKU không nằm trong bảng đo dưới đây.

## Số đo bộ nhớ trên máy hiện tại

Đo bằng `sys.getsizeof` trên CPython 3.14.2; list được xây bằng append, set và dict chứa cùng n SKU duy nhất. So sánh theo `bộ_nhớ_set / bộ_nhớ_list` và `bộ_nhớ_dict / bộ_nhớ_list`.

| n | list (byte) | set (byte) | dict (byte) | set/list | dict/list |
|---:|---:|---:|---:|---:|---:|
| 1.000 | 8.856 | 32.984 | 26.032 | 3,72x | 2,94x |
| 10.000 | 85.176 | 524.504 | 207.616 | 6,16x | 2,44x |
| 100.000 | 800.984 | 4.194.520 | 3.844.864 | 5,24x | 4,80x |

Dict tốn bộ nhớ ít hơn set ở cả ba mức, nhưng nhiều hơn list. Với yêu cầu tra cứu và gộp trùng nhanh, chi phí bộ nhớ này đáng chấp nhận: dict tránh quét tuần tự O(k) trên mỗi lần thêm và giữ thứ tự sản phẩm; đổi lại tăng tốc đáng kể cho giỏ sỉ.
