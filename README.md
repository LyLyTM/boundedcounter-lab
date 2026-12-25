# boundedcounter-lab

Bài toán tới được của một bộ đếm bị chặn (bounded one-counter
reachability): census exact ở quy mô nhỏ về liên thông mạnh, thành phần
liên thông mạnh (SCC), đường kính, độ cao vòng detour tối thiểu và các
ablation bỏ cận.

**English summary.** Exact small-scale census for bounded one-counter
reachability: given `B`, `x, y in [0, B]` and transitions in `[-B, B]`,
can `y` be reached from `x` without leaving `[0, B]`? Headline: strong
connectivity of the transition graph is almost, but not exactly,
characterised by "both signs present, gcd 1, and min positive step plus
min negative step at most `B + 1`" — the criterion is necessary in the
full census up to `B = 8` and its count has a closed Möbius formula, but
it has false positives from `B = 3` on (the boundary traps parity
classes). Shortest witnesses can already be exponential in the binary
input size with two transitions. Pure standard library; 19 unit tests;
benchmark of 10 tables in about 44 seconds.

## Nguồn và phạm vi

- Bài báo: Weijun Chen, Bo Fu, Yuxi Fu, Henry Sinclair-Banks, Chengfeng
  Xue, Yangluo Zheng, *Reachability with One Bounded Counter is
  PSPACE-Complete with One State*, arXiv:2612.41091 (nộp 24/12/2026),
  https://arxiv.org/abs/2612.41091
- Chỉ đọc abstract. Khẳng định của tác giả (chưa tái lập): bài toán trên
  là PSPACE-complete khi mọi đầu vào mã hoá nhị phân, cải thiện cận dưới
  PSPACE cho bounded one-counter automata của Fearnley–Jurdziński (2013)
  và giải quyết bài toán mở của Haase–Ouaknine–Worrell (2015); hệ quả là
  reachability trong 2-VAS cũng PSPACE-complete, khép lại hướng nghiên
  cứu VAS chiều thấp (1-VAS là NP-complete; 2026 đã biết PSPACE-hard cho
  `d >= 3` và thuộc PSPACE cho `d <= 5`).
- Lab này **không** tái lập chứng minh PSPACE-hard, phép rút gọn hay mã
  hoá 2-VAS gốc. Định nghĩa bài toán definable trọn từ abstract, nên lab
  tính exact các đại lượng cấu trúc ở quy mô census được: tập tới được,
  khoảng cách/chứng cứ ngắn nhất, SCC, đường kính, và đo cái giá của hai
  cận `[0, B]` bằng ablation.

## Quy ước (abstract không cố định, lab tự chốt và ghi rõ)

- Tập bước chuyển là một **tập** con của `[-B, B]` (bước 0 vô hại, census
  bỏ bước 0); đồ thị có hướng trên các đỉnh `0..B`, cạnh `v -> v + t`
  khi còn trong `[0, B]`.
- "Liên thông mạnh" nghĩa là mọi cặp có thứ tự `(x, y)` đều tới được.
- `a` = bước dương nhỏ nhất, `b` = trị tuyệt đối của bước âm nhỏ nhất.
- Độ cao detour tối thiểu của `(T, x, y)`: `B'` nhỏ nhất `>= max(x, y)`
  sao cho `y` tới được từ `x` trong `[0, B']` (đơn điệu theo `B'` nên
  tìm kiếm nhị phân được; bước chuyển lớn hơn `B'` đơn giản là không
  bao giờ kích hoạt).
- Tập tới được tính bằng BFS bitmask (số nguyên Python), census là
  exact, không lấy mẫu, trừ bảng ngẫu nhiên có seed ghi rõ.

## Phát hiện chính (số liệu từ `benchmarks/bench.py`)

1. **Census liên thông mạnh và một tiêu chuẩn suýt đúng.** Số tập bước
   chuyển liên thông mạnh tại `B = 1..8` là
   `1, 8, 41, 204, 880, 3796, 15649, 63996` trên `2^(2B)` tập — tại
   `B = 8` đã là 63.996/65.536 (97,7%). Tiêu chuẩn ứng viên "có cả hai
   dấu, `gcd = 1`, và `a + b <= B + 1`" là **cần** trong toàn bộ census
   (0 trường hợp liên thông mạnh mà vi phạm) nhưng **không đủ**: số
   dương tính giả tại `B = 3..8` là `2, 0, 23, 8, 111, 76`. Điều kiện
   `a + b <= B + 1` chịu lực thật: nếu `a + b >= B + 2` thì đỉnh
   `B - a + 1 <= v <= b - 1` không có cạnh ra nào (bước dương nào cũng
   vượt `B`, bước âm nào cũng xuống dưới 0) — ví dụ `B = 3`,
   `T = {+3, -2}` có đỉnh 1 là sink dù `gcd = 1` và đủ hai dấu; tiêu
   chuẩn ngây thơ "hai dấu + gcd 1" có tới 794 dương tính giả tại
   `B = 8`.
2. **Dương tính giả nhỏ nhất là bẫy chẵn/lẻ ở biên.** `B = 3`,
   `T = {-2, +2, +3}` thỏa tiêu chuẩn nhưng SCC tách đúng hai lớp
   `{0, 2}` và `{1, 3}`: từ lớp lẻ không quay về lớp chẵn được vì bước
   `-2` giữ nguyên chẵn/lẻ còn bước `+3` chỉ kích hoạt tại 0. Đối xứng
   gương `{-3, -2, +2}` là dương tính giả còn lại tại `B = 3`. Số tập
   thỏa tiêu chuẩn có dạng đóng bằng nghịch đảo Möbius trên ước chung
   (cố định hai cực tiểu `a, b`, đếm tập con mà mọi phần tử chia hết
   cho `d | gcd(a, b)`), khớp census tại mọi `B <= 8`:
   `1, 8, 43, 204, 903, 3804, 15760, 64072`.
3. **SCC gần như luôn là một khối.** Phân phối số SCC tại `B = 7`:
   1 khối có 15.649 tập, 2 khối 127, 3 khối 139, 4 khối 46, 5 khối 66,
   6 khối 17, 7 khối 33, 8 khối (mọi đỉnh cô lập) 307. Tập tới được
   thường không lấp đầy lớp đồng dư modulo `g = gcd(T)`: số cặp
   `(T, x)` mà tập tới được nhỏ hơn hẳn lớp `{y : y = x mod g}` tại
   `B = 8` là 11.123/589.815 (1,9%), giảm dần theo `B` (tại `B = 3` là
   54/252 = 21,4%).
4. **Chứng cứ ngắn nhất đã mũ theo số bit đầu vào.** Đường kính tối đa
   trên mọi tập bước chuyển bằng đúng `B` tại mọi `B <= 7` trong census,
   và không cần bước `±1`: cặp `{+2, -(B-1)}` liên thông mạnh với đường
   kính đúng `B` tại `B = 20, 30, 50, 100` (quét mọi cặp `a, b >= 2`
   nguyên tố cùng nhau). Với `B = 2^k - 1`, họ `{+1, -B}` có
   đường kính `B = 2^k - 1` và họ `{+2, -(B-1)}` có đường kính
   `(B-1)/2` (kiểm `k = 2..10`): chứng cứ ngắn nhất dài mũ theo độ dài
   nhị phân của đầu vào ngay cả với hai bước chuyển — tính khó của bài
   toán không nằm ở độ dài chứng cứ đơn thuần. Phân phối đường kính tại
   `B = 7`: `{0:1, 1:59, 2:5423, 3:7157, 4:1737, 5:1234, 6:250, 7:523}`.
5. **Độ cao detour: cận trên là tài nguyên thật.** Với `|T| <= 3` trong
   `[-5, 5]`, `x, y in [0, 5]` (6.336 ca): 3.942 ca không cần detour
   (độ cao tối thiểu bằng `max(x, y)`), phần thừa phân phối
   `1:350, 2:322, 3:236, 4:154, 5:64, 6:18, 7:6`, và 1.244 ca không có
   độ cao nào `<= 40` (cản gcd hoặc sai hướng một phía). Thừa tối đa 7:
   `T = {+4, -5}`, `0 -> 1` cần `B' = 8`, chứng cứ
   `0, 4, 8, 3, 7, 2, 6, 1` — phải leo lên gấp tám lần đích mới xuống
   được. Ví dụ nhỏ: `{+3, -2}`, `0 -> 2` cần `B' = 4` (`0, 3, 1, 4, 2`).
6. **Ablation bỏ cận.** Bỏ cả hai cận (trên các số nguyên) bài toán sụp
   thành điều kiện gcd; số ca "không cận nói có, có cận nói không" tại
   `B = 7` là 17.980/1.048.576 (1,7%) — hai cận hiếm khi quyết định ở
   quy mô census nhưng quyết định thật (mục 5). Đóng đối xứng
   `T ∪ (-T)` cũng không luôn liên thông mạnh: tại `B = 8` có
   64.956/65.536 tập mà bản đóng đối xứng liên thông mạnh (thiếu là do
   `gcd > 1` hoặc bước nhỏ nhất quá lớn so với `B`). Một phía dương:
   tập tới được từ 0 đúng bằng nửa nhóm sinh bởi các bước, khe là khe
   Frobenius — `{3,5}` khe `{1,2,4,7}`, `{4,6,9}` khe
   `{1,2,3,5,7,11}`, `{6,10,15}` số Frobenius 29; công thức cặp
   `f(a,b) = ab - a - b` và genus `(a-1)(b-1)/2` khớp 34/34 cặp nguyên
   tố cùng nhau `2 <= a < b <= 12`.
7. **Hộp hai bộ đếm (2-VAS bị chặn) và mẫu ngẫu nhiên.** Bước hoán đổi
   `(1,-1), (-1,1)` giữ nguyên tổng hai tọa độ: từ tâm hộp `B = 10` chỉ
   tới được 11/121 ô. Bước `(2,-1), (-1,2)` tăng tổng đúng 1 mỗi bước
   (đồ thị là DAG theo tổng): từ `(0,1)` tại `B = 20` tới được 147/441
   ô dù hình chiếu lên từng tọa độ phủ đủ 21/21 giá trị — hình chiếu
   một chiều không quyết định được bài toán hai chiều. Họ bước hỗn hợp
   `(2,0), (-1,1), (0,-2), (1,1), (-1,-1)` từ `(0,0)` tới 61/121 ô tại
   `B = 10`. Mẫu ngẫu nhiên có seed (200 mẫu mỗi ô): `B = 100, |T| = 3`
   có 91/200 tập liên thông mạnh, mật độ tới được trung bình 0,571,
   đường kính trung bình 25,44; `|T| = 6` nâng lên 178/200 và mật độ
   0,938.

## Chạy

```bash
python3 -m unittest discover -s tests   # 19 test
python3 -m benchmarks.bench             # 10 bảng, khoảng 44 giây
```

## Cấu trúc

- `boundedcounter/core.py` — BFS bitmask tập tới được/khoảng cách, chứng
  cứ ngắn nhất, SCC, đường kính, tiêu chuẩn liên thông mạnh + dạng đóng
  Möbius, khe nửa nhóm Frobenius (Dijkstra modulo phần tử sinh nhỏ
  nhất), độ cao detour tối thiểu (tìm kiếm nhị phân), hộp 2-VAS.
- `tests/test_boundedcounter.py` — 19 test, gồm census liên thông mạnh
  `B <= 7` đối chiếu dạng đóng và phản ví dụ bẫy chẵn/lẻ.
- `benchmarks/bench.py` — 10 bảng số liệu trong README.

## Giới hạn và hướng tiếp

- Chưa đọc toàn văn: phép rút gọn PSPACE-hard, mã hoá 2-VAS và cấu trúc
  họ bước chuyển cực trị của bài báo chưa được đối chiếu.
- Tiêu chuẩn liên thông mạnh mới là điều kiện cần có dương tính giả;
  đặc trưng exact (điều kiện biên nào giết bẫy chẵn/lẻ) là câu hỏi mở
  của lab, cùng với dạng đóng cho số tập liên thông mạnh thật.
- Độ cao detour mới quét `|T| <= 3` trong `[-5, 5]`; họ cần detour thừa
  lớn theo `max|t|` và quan hệ với chứng cứ mũ chưa được phân loại.
- Hộp 2-VAS mới là vài họ bước; census họ bước hai chiều nhỏ và so sánh
  với reachability 2-VAS không chặn cần toàn văn.

## Giấy phép

MIT — xem `LICENSE`.
