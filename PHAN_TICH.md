# Phân tích và thiết kế: bảng test cho hàm lọc hàng sắp hết

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| --- | --- | --- | --- |
| `groups_of` | `case`: `((stock, threshold), expected)` | `list[str]` tên các nhóm biên theo thứ tự `GROUPS` | Bẫy 1: một dòng có thể thuộc nhiều nhóm (trả về đủ các nhóm theo thứ tự `GROUPS`) hoặc không thuộc nhóm nào (`[]`) |
| `missing_groups` | `cases`: `list` các `case` | `list[str]` các nhóm trong `GROUPS` chưa xuất hiện trong `cases` | Bảng rỗng `[]` trả về đủ cả 5 nhóm trong `GROUPS` |
| `first_kill` | `cases`: `list` các `case`, `func`: hàm cần kiểm thử | `int` (từ 1) là chỉ số dòng đầu tiên làm `func` trả khác `expected`, hoặc `None` nếu đạt cả | Bẫy 2: `func` báo lỗi vẫn trả về `idx` của dòng đó; Bẫy 3: truyền `list(stock)` để `func` sửa dữ liệu không làm hỏng `cases` |
| `table_report` | `cases`, `reference`, `buggy` | `list[str]` các dòng báo cáo (tổng số dòng + bản đúng, nhóm còn thiếu, từng bản lỗi) | Bẫy 4: nếu `reference` sai ở dòng `k`, dòng 1 ghi `sai ở dòng k` thay vì `đạt cả`; nếu không thiếu nhóm ghi `không` |

## 2. Bốn bản lỗi

| Bản lỗi | Dòng lệnh sai | Nhóm biên | Dữ liệu nhỏ nhất làm lộ lỗi | Kết quả sai / kết quả đúng |
| --- | --- | --- | --- | --- |
| 1 (`low_stock_v1`) | `if quantity <= threshold` | `một phần tử`, `không tồn tại` | `([("SP01", 5)], 5)` | Sai: `["SP01"]` / Đúng: `[]` |
| 2 (`low_stock_v2`) | `return [code for code, quantity in stock if quantity < threshold]` (không `sorted`) | `đã xếp hoặc đảo ngược` | `([("SP02", 0), ("SP01", 0)], 3)` | Sai: `["SP02", "SP01"]` / Đúng: `["SP01", "SP02"]` |
| 3 (`low_stock_v3`) | `if min(quantity for code, quantity in stock) >= threshold:` | `rỗng` | `([], 5)` | Sai: báo `ValueError` / Đúng: `[]` |
| 4 (`low_stock_v4`) | `if 0 < quantity < threshold` (bỏ qua tồn bằng 0) | `có trùng`, `đã xếp hoặc đảo ngược` | `([("SP01", 0)], 3)` | Sai: `[]` / Đúng: `["SP01"]` |

## 3. Thiết kế bảng CASES

| Dòng | stock, threshold | Kết quả mong đợi (tính tay) | Nhóm biên | Bắt bản lỗi |
| --- | --- | --- | --- | --- |
| 1 | `([], 5)` | `[]` | `rỗng` | Bản lỗi 3 (`ValueError`) |
| 2 | `([("SP01", 5)], 5)` | `[]` | `một phần tử`, `không tồn tại` | Bản lỗi 1 (`["SP01"]`) |
| 3 | `([("SP02", 0), ("SP01", 0)], 3)` | `["SP01", "SP02"]` | `có trùng`, `đã xếp hoặc đảo ngược` | Bản lỗi 2 (`["SP02", "SP01"]`), Bản lỗi 4 (`[]`) |
| 4 | `([("SP01", 2), ("SP02", 2)], 5)` | `["SP01", "SP02"]` | `có trùng`, `đã xếp hoặc đảo ngược` | — |
| 5 | `([("SP01", 8), ("SP02", 10)], 5)` | `[]` | `đã xếp hoặc đảo ngược`, `không tồn tại` | — |

## 4. Giải thuật first_kill và lưu đồ

**Giải thuật từng bước:**

- **B1:** Duyệt từng dòng `((stock, threshold), expected)` trong `cases` với chỉ số `idx` bắt đầu từ `1`. Nếu hết bảng thì trả về `None`.
- **B2:** Tạo bản sao `list(stock)` và gọi `func(list(stock), threshold)` trong khối `try ... except`.
- **B3:** Nếu `func` ném ngoại lệ (`Exception`), trả về `idx` ngay lập tức.
- **B4:** Nếu kết quả trả về `actual != expected`, trả về `idx` ngay lập tức.
- **B5:** Ngược lại, quay lại **B1** xét dòng tiếp theo.

```mermaid
flowchart TD
    A["B1: Lấy dòng tiếp theo (idx từ 1)"] --> B{"Hết bảng?"}
    B -- "Có" --> C["Trả về None"]
    B -- "Không" --> D["B2: Gọi func(list(stock), threshold)"]
    D --> E{"B3: Có lỗi?"}
    E -- "Có" --> F["Trả về idx"]
    E -- "Không" --> G{"B4: actual != expected?"}
    G -- "Có" --> F
    G -- "Không" --> A
```
