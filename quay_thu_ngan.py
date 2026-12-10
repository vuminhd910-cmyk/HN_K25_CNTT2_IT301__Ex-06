## 2. Triển khai `quay_thu_ngan.py`


"""Nghiệp vụ gộp hàng chờ khi đóng quầy thu ngân ở siêu thị Co.opmart.

Khách lấy số thứ tự đến (số nguyên tăng dần) rồi vào quầy 1 hoặc 2; mỗi quầy là danh sách liên kết đơn có head, tail,
khách đứng theo số tăng dần. Đóng quầy 2 thì chuyển khách sang quầy 1, giữ thứ tự theo số.
Không dùng list Python để lưu hàng chờ.
"""
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class Lane:
    """Danh sách liên kết đơn có head, tail."""

    def __init__(self):
        self.head = None
        self.tail = None

    def add_last(self, value):
        """Có sẵn. Thêm value sau tail."""
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def remove_first(self):
        """Có sẵn. Lấy giá trị ở head; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        return value

    def to_text(self):
        """Có sẵn. Chuỗi dạng "101 -> 104 -> None"."""
        parts, current = [], self.head
        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return " -> ".join(parts + ["None"])


class Store:
    """Có sẵn. Hai quầy và số thứ tự sẽ cấp tiếp theo."""

    def __init__(self):
        self.lanes = (Lane(), Lane())
        self.next_number = 101


def make_store():
    """Có sẵn. Siêu thị mẫu: số 101 đến 110 đã vào hai quầy."""
    store = Store()
    for number, lane in [(101, 0), (102, 1), (103, 1), (104, 0), (105, 0), (106, 1), (107, 1), (108, 1), (109, 0), (110, 1)]:
        store.lanes[lane].add_last(number)
    store.next_number = 111
    store.lanes[1].remove_first()                # khách 102 đã được phục vụ trước đó
    return store


def make_big_lanes(n):
    """Có sẵn. Hai quầy giả lập, mỗi quầy n khách: quầy 1 số chẵn, quầy 2 số lẻ."""
    a, b = Lane(), Lane()
    for k in range(n):
        a.add_last(2 * k)
        b.add_last(2 * k + 1)
    return a, b


def lane_index(text):
    """Có sẵn. "1" -> 0, "2" -> 1; sai báo ValueError("Quầy phải là 1 hoặc 2")."""
    text = text.strip()
    if text not in ("1", "2"):
        raise ValueError("Quầy phải là 1 hoặc 2")
    return int(text) - 1


def join(store, lane_text):
    """Cấp số tiếp theo cho khách vào quầy lane_text, trả về số đó."""
    idx = lane_index(lane_text)
    ticket = store.next_number
    store.next_number += 1
    store.lanes[idx].add_last(ticket)
    return ticket


def serve(store, lane_text):
    """Quầy lane_text phục vụ khách đầu hàng, trả về số; quầy trống báo ValueError("Quầy <k> không có khách")."""
    idx = lane_index(lane_text)
    lane = store.lanes[idx]
    if lane.head is None:
        raise ValueError(f"Quầy {idx + 1} không có khách")
    return lane.remove_first()


def merge_v1(a, b):
    """Giải pháp 1. Chuyển mọi node của b sang a để a tăng dần theo số; b thành rỗng; không tạo node mới, không dùng list;
    head, tail của cả hai đúng. Trả về số khách đã chuyển."""
    moved = 0
    if b.head is None:
        b.tail = None
        return 0

    if a.head is None:
        curr = b.head
        while curr is not None:
            moved += 1
            a.tail = curr
            curr = curr.next
        a.head = b.head
        b.head = None
        b.tail = None
        return moved

    curr_b = b.head
    b.head = None
    b.tail = None

    while curr_b is not None:
        next_b = curr_b.next
        curr_b.next = None
        moved += 1

        # Bẫy 1: nhỏ hơn head hiện tại của quầy 1 thì chèn vào đầu
        if curr_b.value < a.head.value:
            curr_b.next = a.head
            a.head = curr_b
        else:
            prev = a.head
            while prev.next is not None and prev.next.value <= curr_b.value:
                prev = prev.next
            curr_b.next = prev.next
            prev.next = curr_b
            # Cập nhật tail nếu nối vào cuối
            if curr_b.next is None:
                a.tail = curr_b

        curr_b = next_b

    return moved


def merge_v2(a, b):
    """Giải pháp 2: cùng kết quả, cách làm khác, nhanh hơn rõ rệt; hai quầy 100.000 khách mỗi quầy trong 1 giây."""
    p1 = a.head
    p2 = b.head
    a.head = None
    a.tail = None
    b.head = None
    b.tail = None

    merged_head = None
    merged_tail = None
    moved = 0

    while p1 is not None and p2 is not None:
        if p1.value <= p2.value:
            chosen = p1
            p1 = p1.next
        else:
            chosen = p2
            p2 = p2.next
            moved += 1

        chosen.next = None
        if merged_head is None:
            merged_head = chosen
            merged_tail = chosen
        else:
            merged_tail.next = chosen
            merged_tail = chosen

    if p1 is not None:
        if merged_head is None:
            merged_head = p1
            merged_tail = p1
        else:
            merged_tail.next = p1
        while merged_tail.next is not None:
            merged_tail = merged_tail.next

    if p2 is not None:
        if merged_head is None:
            merged_head = p2
            merged_tail = p2
            moved += 1
        else:
            merged_tail.next = p2
        while merged_tail.next is not None:
            merged_tail = merged_tail.next
            moved += 1

    a.head = merged_head
    a.tail = merged_tail
    return moved


def benchmark(sizes, number=1):
    """Với từng n: đo (ms) mỗi giải pháp trên một cặp make_big_lanes(n) mới (thời gian tạo không tính). Trả về list bộ (n, ms 1, ms 2)."""
    results = []
    for n in sizes:
        # Đo giải pháp 1 trên các cặp quầy mới tạo sẵn
        pairs_v1 = [make_big_lanes(n) for _ in range(number)]
        t1 = timeit.default_timer()
        for lane_a, lane_b in pairs_v1:
            merge_v1(lane_a, lane_b)
        ms1 = (timeit.default_timer() - t1) * 1000.0

        # Đo giải pháp 2 trên các cặp quầy mới tạo sẵn
        pairs_v2 = [make_big_lanes(n) for _ in range(number)]
        t2 = timeit.default_timer()
        for lane_a, lane_b in pairs_v2:
            merge_v2(lane_a, lane_b)
        ms2 = (timeit.default_timer() - t2) * 1000.0

        results.append((n, ms1, ms2))
    return results 