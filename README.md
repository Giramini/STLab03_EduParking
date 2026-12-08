# STLab03 - Unit Testing & Assertions (EduParking)

| Mục | Nội dung |
|---|---|
| Sinh viên | Trần Minh Trí |
| MSSV | 23110119 |
| Lớp | 23TTH1B |
| Môn học | Software Testing |
| Bài tập | STLab03 - Unit Testing & Assertions (Assignment) |
| Công cụ | Python, pytest, pytest-cov, pytest-html, Google Colab, VS Code |
| Repository | https://github.com/Giramini/STLab03_EduParking |

## 1. Giới thiệu

EduParking là ứng dụng quản lý bãi giữ xe của trường, chạy trong bộ nhớ: xe vào (check-in), xe ra (check-out) và trả phí theo số giờ gửi

Bài tập đi theo quy trình: Requirement → Test data → Unit test → Test Report v1 → Defect report → Sửa lỗi → Test Report v2 (regression) → Coverage và mutant

Nguyên tắc đã tuân thủ:

- Expected được tính tay từ requirement, không lấy từ output của ứng dụng
- Không sửa expected cho khớp với kết quả ứng dụng
- Report v1 chạy trên mã nguồn gốc chưa sửa; hai file test giữ nguyên giữa v1 và v2
- Chưa dùng mock và pytest fixture (thuộc Bài 7), chỉ dùng `setup_method` / `teardown_method`

## 2. Thành phần của ứng dụng

| Loại | Hàm / phương thức | Requirement |
|---|---|---|
| Hàm thuần | `is_valid_plate(plate)` | REQ-01 |
| Hàm thuần | `parked_hours(time_in, time_out)` | REQ-02 |
| Hàm thuần | `parking_fee(vehicle, hours)` | REQ-03, REQ-04 |
| Hàm thuần | `occupancy_rate(occupied, capacity)` | REQ-05 |
| Lớp có state | `ParkingLot.can_enter(plate)` | REQ-06 |
| Lớp có state | `ParkingLot.check_in(plate, vehicle, time_in)` | REQ-04, 06, 07, 08, 09 |
| Lớp có state | `ParkingLot.check_out(plate, time_out, lost_ticket=False)` | REQ-10, 11, 12 |

State được kiểm tra trong test: `occupied`, `inside`, `debts`, `blacklist`, `revenue`

## 3. Danh sách 12 requirement

| REQ | Acceptance criterion |
|---|---|
| REQ-01 | Biển số đúng dạng NNL-NNNNN (2 số, 1 chữ hoa, gạch nối, 5 số), ví dụ 59A-12345 |
| REQ-02 | Giờ gửi làm tròn LÊN theo giờ, tối thiểu 1 giờ; đúng 60 phút tính 1 giờ; giờ ra trước giờ vào báo INVALID_TIME |
| REQ-03 | MOTORBIKE: 5.000đ cho 4 giờ đầu, thêm 2.000đ/giờ, tối đa 30.000đ; số giờ < 1 báo INVALID_HOURS |
| REQ-04 | CAR: 20.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 200.000đ; loại xe khác báo INVALID_VEHICLE (cả khi check-in) |
| REQ-05 | Tỉ lệ lấp đầy = số xe / sức chứa × 100; sức chứa ≤ 0 báo INVALID_CAPACITY |
| REQ-06 | Được vào khi biển số hợp lệ, không trong danh sách đen, nợ DƯỚI 100.000đ; ngược lại check-in báo NOT_ALLOWED |
| REQ-07 | Check-in thành công: ghi nhận xe, số xe trong bãi tăng 1 |
| REQ-08 | Bãi đầy báo LOT_FULL; dữ liệu không đổi |
| REQ-09 | Xe đang ở trong bãi check-in lại báo ALREADY_INSIDE; số xe không đổi |
| REQ-10 | Check-out: trả về phí, số xe giảm 1, xóa xe khỏi bãi, doanh thu CỘNG DỒN |
| REQ-11 | Check-out xe không có trong bãi báo NOT_INSIDE |
| REQ-12 | Mất vé: cộng phụ thu 50.000đ vào phí VÀ vào doanh thu |

Thứ tự kiểm tra khi check-in: đủ điều kiện vào → loại xe hợp lệ → bãi còn chỗ → xe chưa ở trong bãi

## 4. Cấu trúc repository

```
STLab03_EduParking/
├── 23110119_TranMinhTri_STLab03.ipynb   # Notebook đã chạy, còn output (chạy được trên Google Colab)
├── parking_app_v1.py                    # Bản gốc có lỗi (bằng chứng cho report v1)
├── parking_app.py                       # Bản v2 đã sửa 4 defect
├── test_parking_functions.py            # Test REQ-01 đến REQ-05 (hàm thuần)
├── test_parking_lot.py                  # Test REQ-06 đến REQ-12 (lớp ParkingLot, có setup_method)
├── test_report.py                       # Chạy pytest và xuất Excel, HTML, CSV, XML, biểu đồ
├── demo_setup_count.py                  # Đếm số lần setup/teardown chạy
├── demo_order.py                        # Minh chứng test phụ thuộc thứ tự (Problem Solving 3.4)
├── demo_interview_a.py ... _d.py        # Code interview A, B, C, D: bản lỗi và bản đã sửa
├── test_weak_cap.py                     # Bộ test yếu để mutant "bỏ mức trần" sống (3.8)
├── reports/
│   ├── v1/                              # Test Report trên code chưa sửa
│   ├── v2/                              # Test Report sau khi sửa (regression)
│   └── extra/demo_missing_req/          # Report minh chứng cho Problem Solving 3.7
├── requirements.txt
├── .gitignore
└── README.md
```

## 5. Tổ chức bộ test

Mỗi requirement có một lớp test riêng, đặt tên `TestReqNN...` để report tự map test sang REQ. Tên hàm bắt đầu bằng `test_positive_`, `test_negative_` hoặc `test_edge_` để report tự phân loại

| File | Lớp test | REQ |
|---|---|---|
| `test_parking_functions.py` | `TestReq01PlateFormat` | REQ-01 |
| | `TestReq02ParkedHours` | REQ-02 |
| | `TestReq03MotorbikeFee` | REQ-03 |
| | `TestReq04CarFee` | REQ-04 |
| | `TestReq05OccupancyRate` | REQ-05 |
| `test_parking_lot.py` | `TestReq06CanEnter` | REQ-06 |
| | `TestReq04VehicleOnCheckIn` | REQ-04 (khi check-in) |
| | `TestReq07CheckInSuccess` | REQ-07 |
| | `TestReq08LotFull` | REQ-08 |
| | `TestReq09AlreadyInside` | REQ-09 |
| | `TestReq10CheckOut` | REQ-10 |
| | `TestReq11CheckOutNotInside` | REQ-11 |
| | `TestReq12LostTicket` | REQ-12 |

Kỹ thuật đã dùng:

- **AAA (Arrange - Act - Assert)**: mỗi test chỉ có một hành động cần kiểm
- **Đủ bốn loại assertion**: equality (`==`), boolean (`assert x`, `is True/False`), số thực (`pytest.approx`), ngoại lệ (`pytest.raises(..., match=...)`)
- **setup_method / teardown_method**: lớp cha `LotCase` tạo một `ParkingLot(2)` mới cho mỗi test nên các test độc lập, không phụ thuộc thứ tự chạy
- **parametrize**: 13 hàm dùng `@pytest.mark.parametrize`, mỗi bộ dữ liệu là một test riêng có ID riêng
- **Kiểm tra state**: với REQ-08, 09, 10, 12, test kiểm cả giá trị trả về/ngoại lệ lẫn `occupied`, `inside`, `revenue` sau thao tác
- **Boundary Value Analysis**: kiểm quanh các biên 59/60/61 phút, 4/5 giờ, 16/17 giờ, nợ 99.999/100.000/100.001

Số lượng: 87 test thực thi (49 hàm thuần, 38 lớp có state), gồm 20 positive, 29 negative, 38 edge

## 6. Cài đặt và chạy

Yêu cầu: Python 3.10 trở lên

```bash
git clone https://github.com/Giramini/STLab03_EduParking.git
cd STLab03_EduParking
pip install -r requirements.txt
```

Chạy toàn bộ test trên `parking_app.py` (bản v2), kết quả mong đợi 87 passed:

```bash
pytest test_parking_functions.py test_parking_lot.py
```

Xem chi tiết từng test:

```bash
pytest -v test_parking_functions.py test_parking_lot.py
```

Đo coverage (line và branch):

```bash
pytest -p no:cacheprovider --cov=parking_app --cov-branch --cov-report=term-missing test_parking_functions.py test_parking_lot.py
```

Chạy riêng một nhóm test, ví dụ biên nợ 100.000đ:

```bash
pytest -v -k "edge_debt_around_100000" test_parking_lot.py
```

Xem `setup_method` chạy bao nhiêu lần (bằng số test được thu thập):

```bash
pytest --collect-only -q test_parking_lot.py
```

Chạy lại trên bản v1 để thấy lỗi: đổi tên tạm `parking_app_v1.py` thành `parking_app.py` (nhớ sao lưu bản v2), rồi chạy lệnh pytest ở trên, kết quả mong đợi 78 passed, 9 failed

Tạo lại Test Report: chạy notebook từ trên xuống trên Google Colab. Notebook tự ghi `parking_app.py` bản v1, xuất `reports/v1`, áp dụng bản sửa, rồi xuất `reports/v2`. Hàm dùng để xuất report:

```python
from test_report import build_report
build_report("EduParking v2", "parking_app", TESTS, REQUIREMENTS, "reports/v2")
```

## 7. Test Report

Mỗi thư mục `reports/v1`, `reports/v2` gồm:

| File | Nội dung |
|---|---|
| `test_report.xlsx` | Summary, Traceability, Execution details |
| `dashboard.html` | Tổng hợp số liệu, bảng traceability theo REQ, biểu đồ |
| `pytest_report.html` | Report chi tiết do pytest-html sinh ra |
| `test_execution.csv` | Từng test: test_id, REQ, loại, tên, trạng thái, thời gian, thông điệp lỗi |
| `junit.xml` | Kết quả thô của pytest |
| `coverage.json` | Số liệu line và branch coverage |
| `chart.png` | Biểu đồ PASS/FAIL theo REQ và số test theo loại |
| `pytest_log.txt` | Output gốc khi chạy pytest |

Cách tính trong Summary:

- `pass_rate_%` = 100 × số PASS / số test thực thi
- `req_covered` = số REQ có ít nhất một test được map / tổng số REQ
- FAIL: test có phần tử `failure` trong junit.xml (assertion sai)
- BLOCKED: test có `error` hoặc `skipped` (không chạy được tới assertion)

## 8. Kết quả

| Phiên bản | Test | PASS | FAIL | BLOCKED | Pass rate | req_covered | Line / Branch coverage |
|---|---|---|---|---|---|---|---|
| v1 (chưa sửa) | 87 | 78 | 9 | 0 | 89,7% | 12/12 | 100% / 100% |
| v2 (đã sửa) | 87 | 87 | 0 | 0 | 100% | 12/12 | 100% / 100% |

Regression: chạy lại toàn bộ 87 test chứ không chỉ 9 test từng FAIL; không có test nào chuyển từ PASS sang FAIL

## 9. Defect tìm được

| ID | REQ | Hàm | Mô tả | Nguyên nhân | Cách sửa | Severity |
|---|---|---|---|---|---|---|
| DEF-01 | REQ-02 | `parked_hours` | Đúng 60 phút bị tính 2 giờ | `minutes // 60 + 1` cộng thêm 1 cả khi chia hết | `max(1, math.ceil(seconds / 3600))` | Major |
| DEF-02 | REQ-06 | `can_enter` | Nợ đúng 100.000đ vẫn được vào | Dùng `<=` thay vì `<` | Đổi thành `< DEBT_LIMIT` | Major |
| DEF-03 | REQ-09 | `check_in` | Check-in trùng biển làm `occupied` tăng | `occupied += 1` chạy trước khi kiểm tra ALREADY_INSIDE | Kiểm tra trùng trước, tăng `occupied` sau | Critical |
| DEF-04 | REQ-12 | `check_out` | Phụ thu mất vé không vào doanh thu | `revenue += fee` chạy trước `fee += LOST_TICKET` | Cộng phụ thu trước, cộng doanh thu sau | Critical |

9 test FAIL ở v1 ứng với 4 defect: DEF-01 gây 3 FAIL, DEF-02 gây 2 FAIL, DEF-03 gây 1 FAIL, DEF-04 gây 3 FAIL

## 10. Mutant testing (trên v2)

| Mutant | Kết quả |
|---|---|
| M1: bỏ `max(0, ...)` khi tính giờ thêm | killed |
| M2: bỏ mức trần | killed |
| M3: chấp nhận sức chứa 0 | killed |
| M4: cho vào dư 1 xe khi bãi đầy | killed |
| M5: phụ thu mất vé 50.000 → 30.000 | killed |
| M6: check-out giảm 2 xe | killed |
| M7: nợ bằng hạn mức lại được vào | killed |
| M8: gói đầu xe máy 4 giờ → 5 giờ | killed |
| M9: `min(fee, cap)` → `min(cap, fee)` | sống (mutant tương đương) |

Kết quả: 8/9 mutant bị killed; mutant còn sống là mutant tương đương vì `min(a, b) = min(b, a)` nên hành vi không đổi

## 11. Giả định cần BA/PO xác nhận

- Phụ thu mất vé được cộng SAU khi áp mức trần (CAR 21 giờ + mất vé = 250.000đ)
- Biển số chữ thường không được chuẩn hóa, check-in báo NOT_ALLOWED
- Mức trần tính theo lượt gửi, không tính theo ngày

## 12. Tài liệu nộp kèm

- Report PDF: `23110119_TranMinhTri_STLab03.pdf`
- Notebook: `23110119_TranMinhTri_STLab03.ipynb` (đã chạy, còn output)
