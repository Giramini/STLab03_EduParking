# STLab03 - Unit Testing & Assertions (EduParking)

Sinh vien: Tran Minh Tri - MSSV 23110119. Mon: Software Testing.

Bai tap unit test bang Python + pytest cho ung dung EduParking (bai giu xe chay trong bo nho), gom:
12 requirement, bang test data, bo unit test, Test Report v1/v2, defect report, regression, coverage va mutant.

## Cau truc

| Duong dan | Noi dung |
|---|---|
| `23110119_TranMinhTri_STLab03.ipynb` | Notebook da chay, con output (chay duoc tren Google Colab) |
| `parking_app_v1.py` | Ban goc co loi (bang chung cho report v1) |
| `parking_app.py` | Ban v2 da sua 4 defect |
| `test_parking_functions.py` | Test REQ-01 den REQ-05 (ham thuan) |
| `test_parking_lot.py` | Test REQ-06 den REQ-12 (lop `ParkingLot`, co `setup_method`) |
| `test_report.py` | Chay pytest va xuat Excel, HTML, CSV, XML, bieu do |
| `reports/v1`, `reports/v2` | Test Report truoc va sau khi sua loi |
| `reports/extra/demo_missing_req` | Report minh chung cho Problem Solving 3.7 |
| `demo_*.py`, `test_weak_cap.py` | Vi du minh chung cho Phan 3 va Phan 4 |

## Chay lai

```bash
pip install -r requirements.txt
pytest test_parking_functions.py test_parking_lot.py          # chay tren parking_app.py (v2): 87 passed
pytest -p no:cacheprovider --cov=parking_app --cov-branch test_parking_functions.py test_parking_lot.py
```

De tao lai report tu dau, chay notebook tu tren xuong tren Colab (notebook tu tao `parking_app.py` ban v1,
xuat `reports/v1`, ap dung ban sua, roi xuat `reports/v2`).

## Ket qua

| Phien ban | Test | PASS | FAIL | Pass rate | req_covered | Line / Branch coverage |
|---|---|---|---|---|---|---|
| v1 (chua sua) | 87 | 78 | 9 | 89.7% | 12/12 | 100% / 100% |
| v2 (da sua) | 87 | 87 | 0 | 100% | 12/12 | 100% / 100% |

Loai test: 20 positive, 29 negative, 38 edge.

## Defect

| ID | REQ | Mo ta | Severity |
|---|---|---|---|
| DEF-01 | REQ-02 | `parked_hours`: dung 60 phut bi tinh 2 gio (khong lam tron len dung) | Major |
| DEF-02 | REQ-06 | `can_enter`: no dung 100.000d van duoc vao (`<=` thay vi `<`) | Major |
| DEF-03 | REQ-09 | `check_in`: `occupied` tang truoc khi kiem tra `ALREADY_INSIDE` | Critical |
| DEF-04 | REQ-12 | `check_out`: phu thu mat ve khong vao doanh thu | Critical |

## Mutant (tren v2)

9 mutant: 8 bi killed; 1 mutant tuong duong (`min(fee, cap)` doi thanh `min(cap, fee)`) con song vi hanh vi khong doi.
