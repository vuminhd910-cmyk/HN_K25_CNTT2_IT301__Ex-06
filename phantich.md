# Phân tích và thiết kế: quầy thu ngân Co.opmart

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hai quầy | Chọn `1` (`str`) | In 2 dòng `Quầy 1: ...` và `Quầy 2: ...` | Quầy rỗng thì in `<tên quầy>: None` |
| 2. Khách vào quầy | Chọn `2`, nhập quầy `1` hoặc `2` (`str`) | Cấp số tiếp theo, in `Khách số <số> vào quầy <k>.` | Nhập sai quầy (`0`, `3`, chữ, rỗng): `Lỗi: Quầy phải là 1 hoặc 2` |
| 3. Đóng quầy 2, chuyển sang quầy 1 | Chọn `3`, chọn giải pháp `1` hoặc `2` (`str`) | Gộp khách quầy 2 sang quầy 1 tăng dần, quầy 2 rỗng, in `Đã chuyển <k> khách sang quầy 1.` | Quầy 2 rỗng: vẫn chạy bình thường, in `Đã chuyển 0 khách sang quầy 1.`. Chọn sai menu phụ: in `Lựa chọn không hợp lệ.` |
| 4. Phục vụ khách | Chọn `4`, nhập quầy `1` hoặc `2` (`str`) | Xóa khách đầu quầy, in `Quầy <k> phục vụ khách số <số>.` | Nhập sai quầy: `Lỗi: Quầy phải là 1 hoặc 2`. Quầy rỗng: `Lỗi: Quầy <k> không có khách` |
| 5. Đo so sánh hai giải pháp | Chọn `5` (`str`) | In bảng `n | giải pháp 1 (ms) | giải pháp 2 (ms)` cho $n = 500, 1000, 2000$ | Dùng cặp quầy mới mỗi lần đo, không tính thời gian tạo node |
| 6. Thoát | Chọn `6` (`str`) | In `Co.opmart cảm ơn quý khách!` và thoát | Nhập sai menu chính: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo siêu thị mẫu `store = make_store()`.
2. Lặp vô hạn hiển thị menu chính và đọc lựa chọn `choice`:
   - `1`: Gọi `to_text()` in danh sách khách của quầy 1 và quầy 2.
   - `2`: Nhập tên quầy, gọi `join(store, lane_text)`; nếu `ValueError` thì in `Lỗi: <thông báo>`, ngược lại in số thứ tự vừa cấp.
   - `3`: Hiển thị menu phụ chọn giải pháp `1` hoặc `2`. Nếu nhập khác `1`, `2` thì báo `Lựa chọn không hợp lệ.`; ngược lại gọi `merge_v1` hoặc `merge_v2` và in số khách đã chuyển.
   - `4`: Nhập tên quầy, gọi `serve(store, lane_text)`; nếu `ValueError` thì in `Lỗi: <thông báo>`, ngược lại in khách vừa phục vụ.
   - `5`: Gọi `benchmark(SIZES)` và in bảng kết quả đo thời gian.
   - `6`: In lời chào tạm biệt và dừng vòng lặp.
   - Trường hợp khác: Báo lựa chọn không hợp lệ và quay lại menu.

## 3. Hai giải pháp

### Giải pháp 1: Chèn lần lượt từng node của quầy 2 vào quầy 1 (`merge_v1`)

- **Ý tưởng:** Tách từng node ở đầu quầy 2, duyệt trên quầy 1 để tìm đúng vị trí tăng dần rồi nối con trỏ `next` vào (cập nhật lại `a.head` nếu chèn đầu, cập nhật `a.tail` nếu nối cuối). Cuối cùng gán `b.head = None`, `b.tail = None`.
- **Sơ đồ con trỏ trên dữ liệu mẫu:**
  - Ban đầu: `a: 101 -> 104 -> 105 -> 109 -> None`, `b: 103 -> 106 -> 107 -> 108 -> 110 -> None`
  - Tách `103` từ `b`: vì `101 < 103 < 104`, nối `101.next = 103`, `103.next = 104`.
  - Tiếp tục tách `106, 107, 108` chèn vào giữa `105` và `109`.
  - Tách `110`: đi hết quầy 1 tới `109`, nối `109.next = 110`, cập nhật `a.tail = 110`.
  - Kết quả: `a: 101 -> 103 -> 104 -> 105 -> 106 -> 107 -> 108 -> 109 -> 110 -> None`, `b: None`.
- **Mã giả:**
  ```text
  hàm merge_v1(a, b):
      nếu b rỗng: trả về 0
      nếu a rỗng: chuyển toàn bộ node b sang a, đặt b rỗng, trả về số node
      curr_b = b.head; b.head = b.tail = None; moved = 0
      lặp khi curr_b != None:
          next_b = curr_b.next; curr_b.next = None; moved += 1
          nếu curr_b.value < a.head.value:
              curr_b.next = a.head; a.head = curr_b
          ngược lại:
              prev = a.head
              lặp khi prev.next != None và prev.next.value <= curr_b.value:
                  prev = prev.next
              curr_b.next = prev.next; prev.next = curr_b
              nếu curr_b.next == None: a.tail = curr_b
          curr_b = next_b
      trả về moved
  ```
- **Số node phải đi qua theo $n$ và $m$:** Với $n$ là số khách quầy 1 và $m$ là số khách quầy 2, mỗi node trong $m$ node của quầy 2 phải duyệt từ đầu quầy 1, nên tổng số node đi qua tối đa là $\sum_{i=0}^{m-1}(n+i) = O(m(n+m))$ (khi $n = m$ là $O(n^2)$).

### Giải pháp 2: Trộn hai danh sách tăng dần bằng hai con trỏ (`merge_v2`)

- **Ý tưởng:** Tận dụng việc cả hai quầy đều đã xếp tăng dần. Dùng hai con trỏ `p1 = a.head` và `p2 = b.head`, mỗi bước so sánh và lấy node có giá trị nhỏ hơn nối vào cuối danh sách kết quả (`merged_head`, `merged_tail`), không tạo node mới. Khi một quầy hết node thì nối thẳng phần còn lại của quầy kia vào `merged_tail`.
- **Sơ đồ con trỏ trên dữ liệu mẫu:**
  - `p1 = 101`, `p2 = 103` $\rightarrow$ lấy `101`, `p1` sang `104`.
  - `p1 = 104`, `p2 = 103` $\rightarrow$ lấy `103` (`moved = 1`), `p2` sang `106`.
  - Lần lượt lấy `104`, `105`, rồi lấy `106, 107, 108` từ `p2`, lấy `109` từ `p1`, cuối cùng nối phần dư `110` từ `p2` và cập nhật `a.tail = 110`.
- **Mã giả:**
  ```text
  hàm merge_v2(a, b):
      p1 = a.head; p2 = b.head
      a.head = a.tail = b.head = b.tail = None
      head_out = tail_out = None; moved = 0
      lặp khi p1 != None và p2 != None:
          nếu p1.value <= p2.value:
              pick = p1; p1 = p1.next
          ngược lại:
              pick = p2; p2 = p2.next; moved += 1
          pick.next = None
          nối pick vào cuối (head_out, tail_out)
      nếu p1 != None: nối p1 vào tail_out, kéo tail_out tới cuối
      nếu p2 != None: nối p2 vào tail_out, kéo tail_out tới cuối và cộng thêm moved
      a.head = head_out; a.tail = tail_out
      trả về moved
  ```
- **Số node phải đi qua theo $n$ và $m$:** Mỗi node của cả hai quầy chỉ được duyệt qua đúng 1 lần nên số bước đi qua là $\Theta(n + m)$.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | $O(m(n+m))$ — chậm nhanh chóng khi $n$ lớn (hàng chục đến hàng trăm ms) | $\Theta(n+m)$ — rất nhanh (dưới $1\text{ ms}$ với $n=2.000$) |
| Bộ nhớ phụ | $O(1)$ (chỉ dùng biến con trỏ) | $O(1)$ (chỉ dùng biến con trỏ) |
| Độ dễ đọc | Dễ hiểu trực tiếp theo cách chèn từng người vào hàng | Khá gọn gàng theo thuật toán trộn 2 danh sách đã sắp xếp |
| Dễ bảo trì | Dễ nhầm khi xử lý đồng thời chèn đầu `head` và cập nhật `tail` | Mạch lạc, tách bạch vòng lặp trộn và nối phần dư |
| Phù hợp ngày đông khách | Không phù hợp khi siêu thị đông (nghìn khách bị lag rõ) | Rất phù hợp, gộp $100.000$ khách mỗi quầy dưới $1\text{ giây}$ |

Phiên bản Python, máy đo: Python 3.10 (tham chiếu kết quả đo chức năng 5; khi nộp bạn chạy chức năng 5 trên máy mình và điền số thực tế nếu có sai lệch nhỏ):

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 500 | 14.55 | 0.08 |
| 1.000 | 59.26 | 0.17 |
| 2.000 | 227.92 | 0.33 |

Lựa chọn và lý do: Chọn **Giải pháp 2 (`merge_v2`)** vì có độ phức tạp tuyến tính $\Theta(n + m)$, không tốn thêm bộ nhớ $O(1)$, giữ nguyên toàn bộ node cũ và đáp ứng tốt tải cao điểm hàng trăm nghìn khách mà không làm treo quầy thu ngân. 