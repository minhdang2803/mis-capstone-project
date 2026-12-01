# Dàn ý mở rộng Chương 2 (tổng quan tài liệu) — cập nhật 01/12/2026

Quy trình giữ từ phiên 09/11: mỗi mục phải xác nhận nơi xuất bản thật; không tin BibTeX hay snippet.
Cột "Xác minh" ghi nguồn đã dùng để xác nhận tên bài, tác giả, nơi xuất bản, năm. **Nội dung các bài
mới được đọc ở mức tóm tắt/metadata**; đọc toàn văn trước khi viết nhận định chi tiết hay trích số liệu.

## Cấu trúc đề xuất

| Mục | Câu hỏi phải trả lời | Gắn với kết quả RQ1 |
|---|---|---|
| 2.x.1 Định tuyến tránh ngập không dùng LLM | Đường cơ sở phi-LLM làm gì, cần dữ liệu gì? Đóng góp của LLM nằm ở đâu? | Các hệ này cần **bản đồ ngập có sẵn** (mô hình thủy lực, cảm biến); hệ của luận văn lấy vùng ngập **từ tin tức**. Reasoning + Reflector chính là phần "định tuyến trên vùng cấm" quen thuộc (trần 38/42). |
| 2.x.2 Ngập và giao thông ở TP.HCM | Bối cảnh địa phương, vì sao bài toán đáng làm | Danh mục điểm ngập, triều cường; tin tức là nguồn dữ liệu ngập kịp thời nhất cho người đi đường. |
| 2.x.3 Tác tử LLM dùng công cụ, đa tác tử | B2 (một tác tử + công cụ) dựa trên khung nào? Tách vai khác gì? | B2 theo kiểu ReAct; B2+ thêm công cụ kiểm tra. |
| 2.x.4 Giới hạn tự kiểm định của LLM; bộ kiểm định ngoài | Vì sao Reflector kiểm bằng hình học thay vì bằng LLM | **Lập luận trung tâm:** B2 9,5% → B2+ 61,9% khi có công cụ kiểm tra hình học; Proposed 83,3% khi việc kiểm tra và sửa nằm ngoài LLM. Khớp với kết quả LLM-Modulo và Stechly et al. |
| 2.x.5 Trích xuất địa danh từ văn bản (geoparsing) | Perception làm gì, lỗi thường gặp | Hai ca #7, #39: địa điểm phi tên đường (nhóm E). |
| 2.x.6 Hệ hỗ trợ ra quyết định (DSS) và khoa học thiết kế | Khung MIS; vì sao luận văn là một artefact được đánh giá | Hệ né ngập là một DSS không gian; RQ1 đánh giá artefact theo khoa học thiết kế (nhóm F). |
| 2.x.0 LLM trong giao thông (mở đầu) | LLM đã được dùng thế nào trong ITS | Zheng et al. (nhóm G) — **xem cảnh báo trích dẫn**. |

## Tài liệu đã xác minh

### Nhóm A — Định tuyến tránh ngập không dùng LLM

| # | Tài liệu | Xác minh | Dùng để nói gì (theo tóm tắt) |
|---|---|---|---|
| A1 | Li, B., Hou, J., Wang, X., Ma, Y., Li, D., & Wang, T. (2023). High-resolution flood numerical model and Dijkstra algorithm based risk avoidance routes planning. *Water Resources Management, 37*(8), 3243–3258. https://doi.org/10.1007/s11269-023-03500-5 | Crossref | Mô hình thủy động lực 2D + trọng số đoạn đường + Dijkstra. Dạng chuẩn của "routing trên bản đồ ngập mô phỏng". |
| A2 | Ogawa, K., Inoue, T., Hiramatsu, Y., & Mishra, J. (2023). A route search system to avoid the danger to life in dynamic inundation. *Water, 15*(7), 1417. https://doi.org/10.3390/w15071417 | Crossref | Chi phí ảo tăng gần biên vùng ngập để Dijkstra tránh xa — gần với ý "vùng cấm + biên an toàn" của Reflector. |
| A3 | He, K., Pregnolato, M., Carhart, N., Neal, J., & De Risi, R. (2024). Functionality assessment of road network combining flood roadworthiness and graph topology. *Transportation Research Part D, 135*, 104354. https://doi.org/10.1016/j.trd.2024.104354 | Crossref | Kết hợp độ sâu ngập, loại xe và cấu trúc đồ thị; khả năng đi qua phụ thuộc loại phương tiện. |
| A4 | Morelli, A., & Cunha, A. (2021). Measuring urban road network vulnerability to extreme events: An application for urban floods. *Transportation Research Part D, 93*, 102770. https://doi.org/10.1016/j.trd.2021.102770 | Crossref | Đo mức dễ tổn thương của mạng đường khi ngập. |
| A5 | de Faria, V., de Queiroz, A., Sankarasubramanian, A., & Ranjithan, R. (2026). Routing optimization framework for exploring time-varying urban road network vulnerability under floods. *Journal of Infrastructure Systems, 32*(2), 04026004. https://doi.org/10.1061/jitse4.iseng-2788 | Crossref | Định tuyến theo thời gian trên ước tính ngập từ mô hình nước mưa (Wilmington, NC). Bài rất mới — tốt để chứng tỏ tổng quan cập nhật. |

Điểm chung để nêu trong chương: cả năm công trình **giả định đã có bản đồ ngập** (mô phỏng thủy lực,
dữ liệu cảm biến). Khoảng trống mà luận văn lấp là lấy vùng ngập **từ tin tức tiếng Việt** khi không có
bản đồ như vậy — đó là phần cần LLM. Phần định tuyến quanh vùng cấm thì không cần LLM, và hệ của luận
văn cũng không dùng LLM cho phần đó.

### Nhóm B — Ngập và giao thông tại TP.HCM

| # | Tài liệu | Xác minh |
|---|---|---|
| B1 | Duy, P. N., Chapman, L., & Tight, M. (2019). Resilient transport systems to reduce urban vulnerability to floods in emerging-coastal cities: A case study of Ho Chi Minh City, Vietnam. *Travel Behaviour and Society, 15*, 28–43. https://doi.org/10.1016/j.tbs.2018.11.001 | Crossref |
| B2 | Nguyễn Thị Thanh Hương (2022). Status quo and traffic management measures dealing with flooded roads due to adverse weather for District 9 in Thu Duc City. *Transport and Communications Science Journal, 73*(5), 486–501. https://doi.org/10.47869/tcsj.73.5.4 | Crossref (tên tác giả đầy đủ cần đối chiếu trang bài) |

### Nhóm C — Tác tử LLM dùng công cụ

| # | Tài liệu | Xác minh |
|---|---|---|
| C1 | Yao, S., Zhao, J., Yu, D., Du, N., … (2023). ReAct: Synergizing reasoning and acting in language models. *ICLR 2023*. arXiv:2210.03629 | Semantic Scholar (venue ICLR, khóa DBLP `conf/iclr/YaoZYDSN023`); nguồn chỉ trả 4 tác giả đầu — lấy đủ danh sách tác giả trên OpenReview trước khi trích |
| C2 | Shinn, N., Cassano, F., Gopinath, A., Narasimhan, K., & Yao, S. (2023). Reflexion: Language agents with verbal reinforcement learning. *NeurIPS 2023*. | Trang kỷ yếu NeurIPS 2023 |

Dùng để nói: B2 là một tác tử kiểu ReAct (suy luận xen gọi công cụ). Reflexion là "phản tư bằng lời"
của chính LLM — đối lập trực tiếp với Reflector phản tư bằng hình học.

### Nhóm D — Giới hạn tự kiểm định của LLM và bộ kiểm định ngoài (lập luận trung tâm)

| # | Tài liệu | Xác minh |
|---|---|---|
| D1 | Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A., Song, X., & Zhou, D. (2024). Large language models cannot self-correct reasoning yet. *ICLR 2024*. | Trang kỷ yếu ICLR 2024 |
| D2 | Kambhampati, S., Valmeekam, K., Guan, L., Verma, M., Stechly, K., Bhambri, S., Saldyt, L. P., & Murthy, A. B. (2024). Position: LLMs can't plan, but can help planning in LLM-Modulo frameworks. *Proceedings of the 41st ICML*, PMLR 235, 22895–22907. | Trang PMLR v235 |
| D3 | Stechly, K., Valmeekam, K., & Kambhampati, S. (2025). On the self-verification limitations of large language models on reasoning and planning tasks. *ICLR 2025*. | Trang kỷ yếu ICLR 2025 |

Dùng để nói (theo tóm tắt): LLM tự phê bình có thể làm kết quả **tệ đi**; cùng bộ sinh đó cải thiện đều
khi có **bộ kiểm định ngoài đúng đắn (sound)**. LLM-Modulo đề xuất đúng kiến trúc "LLM sinh, bộ kiểm
định ngoài kiểm". Đây là chỗ dựa lý thuyết cho việc định khung lại đóng góp thành "tách kiểm tra và sửa
lộ trình ra khỏi LLM", và giải thích vì sao B2+ (có công cụ kiểm tra hình học) vượt xa B2.

### Nhóm E — Trích xuất địa danh từ văn bản (geoparsing)

| # | Tài liệu | Xác minh |
|---|---|---|
| E1 | Hu, Y., Mai, G., Cundy, C., Choi, K., Lao, N., Liu, W., Lakhanpal, G., Zhou, R. Z., & Joseph, K. (2023). Geo-knowledge-guided GPT models improve the extraction of location descriptions from disaster-related social media messages. *International Journal of Geographical Information Science, 37*(11), 2289–2318. https://doi.org/10.1080/13658816.2023.2266495 | Crossref |
| E2 | Hu, X., Zhou, Z., Li, H., Hu, Y., Gu, F., Kersten, J., Fan, H., & Klan, F. (2023). Location reference recognition from texts: A survey and comparison. *ACM Computing Surveys, 56*(5), 1–37. https://doi.org/10.1145/3625819 | Crossref |
| E3 | Gritta, M., Pilehvar, M. T., Limsopatham, N., & Collier, N. (2018). What's missing in geographical parsing? *Language Resources and Evaluation, 52*(2), 603–623. https://doi.org/10.1007/s10579-017-9385-8 | Crossref (bản in 06/2018; trực tuyến 03/2017) |

Dùng để nói: E1 là tiền lệ gần nhất — LLM trích mô tả vị trí từ tin nhắn thảm họa, và **kiến thức địa
lý đưa vào prompt** giúp tăng độ chính xác; Perception của luận văn làm tương tự với danh mục điểm ngập.
E2, E3 cho thấy địa danh phi tên đường (chợ, trường, khu dân cư) là loại khó — đúng loại lỗi ở #7, #39.

### Nhóm F — DSS và khoa học thiết kế (khung MIS)

| # | Tài liệu | Xác minh |
|---|---|---|
| F1 | Sprague, R. H. (1980). A framework for the development of decision support systems. *MIS Quarterly, 4*(4), 1–26. https://doi.org/10.2307/248957 | Crossref |
| F2 | Shim, J. P., Warkentin, M., Courtney, J. F., Power, D. J., Sharda, R., & Carlsson, C. (2002). Past, present, and future of decision support technology. *Decision Support Systems, 33*(2), 111–126. https://doi.org/10.1016/S0167-9236(01)00139-7 | Crossref |
| F3 | Keenan, P. B., & Jankowski, P. (2019). Spatial decision support systems: Three decades on. *Decision Support Systems, 116*, 64–76. https://doi.org/10.1016/j.dss.2018.10.010 | Crossref |
| F4 | Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. *MIS Quarterly, 28*(1), 75–106. https://doi.org/10.2307/25148625 | Crossref (Crossref ghi trang 75–106; nhiều nơi trích 75–105 — đối chiếu bản PDF) |

Dùng để nói: hệ né ngập là một **DSS không gian** (F1–F3): dữ liệu (tin tức) → mô hình (định tuyến) →
giao diện đề xuất lộ trình. RQ1 là bước **đánh giá artefact** trong khoa học thiết kế (F4): so với
baseline, trên bộ held-out, có giao thức đăng ký trước.

### Nhóm G — LLM trong giao thông thông minh

| # | Tài liệu | Xác minh |
|---|---|---|
| **G0 — chọn dùng** | Wandelt, S., Zheng, C., Wang, S., Liu, Y., & Sun, X. (2024). Large language models for intelligent transportation: A review of the state of the art and challenges. *Applied Sciences, 14*(17), 7455. https://doi.org/10.3390/app14177455 | Crossref (bài tạp chí, 151 tài liệu tham khảo, 86 lượt trích tính đến 02/12/2026) |
| G1 | Zheng, O., Abdel-Aty, M., Wang, D., Wang, Z., & Ding, S. (2023). ChatGPT is on the horizon: Could a large language model be suitable for intelligent traffic safety research and applications? *arXiv preprint* arXiv:2303.05382 (v3, 05/09/2023). | arXiv API; DBLP ghi là CoRR |
| G2 | Xu, H., Yuan, J., Zhou, A., Xu, G., Li, W., Ban, X. (J.), & Ye, X. (2025). Generative artificial intelligence–powered multi-agent paradigm for smart urban mobility. In *Urban Human Mobility* (pp. 123–137). CRC Press. https://doi.org/10.1201/9781003503262-14 | Crossref (chương sách). Crossref không ghi tên biên tập viên — lấy từ trang CRC Press để trích APA đủ "In X (Eds.)". |

**G2 đã có trong report MIS** dưới dạng bản arXiv: Xu et al. (2024), arXiv:2409.00494 — đúng tên, đúng 7
tác giả. Bản đã xuất bản là chương sách CRC Press 2025, tên đổi nhẹ ("GenAI-powered" → "Generative
Artificial Intelligence–Powered", bỏ phần phụ đề). Report MIS đã nộp **không cần sửa** (bản arXiv có thật
và là bản đã đọc); chương RQ1 luận văn **nên trích bản chương sách**, và đối chiếu lại câu mô tả "tác tử
truy xuất…" với bản chương sách vì nội dung có thể khác bản preprint.

**Quyết định 02/12/2026 (sếp giao Claude chọn): thay "Zheng et al. (2024)" của đề cương bằng G0, trích là
"Wandelt et al. (2024)".** Lý do: tên bài gần trùng tên trong đề cương ("…for Intelligent Transportation
Systems: A Survey"), cùng năm 2024, là bài tổng quan, có tác giả Zheng (thứ hai) — nhiều khả năng đề cương
ghi nhầm tác giả đầu và tạp chí; G0 đã bình duyệt, còn G1 chỉ là preprint và không tìm thấy bài LLM nào của
nhóm Zheng–Abdel-Aty đã xuất bản. Theo tóm tắt, G0 tổng quan hơn 130 công trình chia năm nhóm (xe tự lái, an
toàn, du lịch, giao thông, khác) — dùng mở đầu mục 2.x.0, trước Han et al. và Xu et al. Đọc toàn văn trước
khi viết nhận định về khoảng trống mà bài nêu. G1 chỉ thêm nếu thầy muốn đúng bài của nhóm UCF.

Sếp nhớ bài trong đề cương là "bài GenAI gì đó" (02/12/2026) — tức nhiều khả năng đề cương đã gán nhầm
tên tác giả/tên bài: bài GenAI là của **Xu et al.**, không phải Zheng et al. Kiểm lại dòng tham khảo
trong đề cương trước khi quyết định có giữ Zheng không.

**Cảnh báo trích dẫn — cần sửa trong luận văn.** Đề cương trích bài này là "Zheng et al. (2024). *Large
Language Models for Intelligent Transportation Systems: A Survey*. IEEE T-ITS". Kiểm ngày 02/12/2026:

- arXiv 2303.05382 có đúng 5 tác giả này, nhưng tên bài là "ChatGPT is on the horizon…", và bản mới nhất
  ghi "Submitted to Nature – Machine Intelligence". Không có `journal_ref` hay DOI tạp chí.
- Crossref không có bài nào của nhóm này trong IEEE T-ITS (ISSN 1524-9050) với tên trên hay tên "survey".
- arXiv 2409.00494 mà nguồn dẫn kèm là bài **khác** (Xu, Yuan, Zhou… "GenAI-powered multi-agent paradigm
  for smart urban mobility"), không phải bản của Zheng.
- Trang IEEE Xplore 10502127 không mở được bằng truy cập tự động. **Cần mở bằng trình duyệt** để xem đó
  là bài gì.

Cho đến khi trang IEEE cho thấy khác, trích G1 như bản arXiv 2023. Không kết luận "chưa từng xuất bản"
(bài học MAS4POI): chỉ nói "chưa tìm thấy bản đã xuất bản".

## Chưa xác minh hoặc đã loại
- **AutoGen (Wu et al.):** Semantic Scholar giới hạn lượt truy vấn, DBLP chặn truy cập tự động — chưa
  xác minh nơi xuất bản. Chỉ thêm nếu cần cho mục đa tác tử.
- **Dong, Robson, Barr & Dawson (EGU 2020):** chỉ là tóm tắt hội nghị (DOI 10.5194/egusphere-egu2020-5194)
  — không dùng làm nguồn chính.
- Nhóm geoparsing (2.x.5) và DSS (2.x.6): chưa tìm.
