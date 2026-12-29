# AGENTS.md — quy ước cho agent trên nhánh học `claude/ai-eng-study`

Claude Code đọc tệp này qua `CLAUDE.md`. Nhánh này là bản học tập: code, dữ liệu, kết quả và tài liệu
kỹ thuật của hệ thống né ngập đa tác tử tại TP.HCM. Quy trình luận văn (đóng băng, held-out, hộp thư
giữa các agent) nằm ở nhánh `rq1_luanvan_final` và các nhánh `claude/*` khác, không áp dụng ở đây.

## Dự án

Perception (Gemini, structured output) → Reasoning (OSRM) → Reflector (kiểm tra hình học, không LLM),
nối bằng LangGraph. Tài liệu bắt đầu ở `docs/README.md`; cách chạy ở `README.md`.

## Lệnh hay dùng

- Python của dự án: `.venv/bin/python`.
- Test: `.venv/bin/python -m pytest -q` (198 passed, 2 skipped; 2 test cần khóa Gemini tự skip).
- OSRM: `docker compose up -d osrm` → `http://localhost:5001`.
- Benchmark: `tests/run_rq1_experiment.py --scenarios ... --out data/<tên_mới>.csv`.

## Luật

1. **Gọi Gemini API** (khóa trong `.env`, khoảng 500 lượt/ngày): báo người dùng số lượt ước tính và chờ
   đồng ý trước khi chạy. Mỗi kịch bản: Proposed và B1+ 1 lượt, B2 khoảng 3, B2+ khoảng 8.
2. **Không sửa hay ghi đè kết quả đã có** (`data/results_*.csv`, `data/*_summary.json` và các JSON kết
   quả khác). Lần chạy mới ghi ra tệp mới bằng `--out`.
3. **Push, merge, xóa nhánh, viết lại lịch sử git** chỉ khi người dùng đồng ý rõ ràng.
4. Không dùng `--dangerously-skip-permissions` hay cờ bỏ qua bước xin quyền.
5. Không bao giờ commit `.env` hay khóa API.

## Self-Learned Rules

- RULE [2026-11-11]: Never call `./venv/bin/python`. Always use `.venv/bin/python`. Reason: `venv/` is a stale environment whose interpreter link is broken; the project environment is `.venv/`.
- RULE [2026-11-11]: Never leave glob patterns unquoted in zsh (`--include=*.py`). Always quote them (`--include='*.py'`). Reason: zsh aborts with "no matches found" instead of passing the pattern on.
- RULE [2026-11-11]: Never start an unquoted shell word with `=` in zsh (e.g. `echo =====`). Always quote it. Reason: zsh expands `=word` to a command path and aborts with "not found".
