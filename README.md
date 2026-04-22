# AI Meeting Assistant (Real-time, Multi-machine Web)

Bạn có thể dùng máy của bạn làm **server tổng**; nhiều máy client khác cùng gửi transcript chunk về để xử lý tập trung.

## Kiến trúc

- **Server tổng (FastAPI)**
  - Nhận request từ nhiều máy qua HTTP `POST /process`
  - Trả kết quả JSON chuẩn cho từng request
  - Push realtime qua WebSocket `/ws/{client_id}`
- **Client máy con**
  - Gửi `client_id`, `context`, `text`
  - Nhận `clean_text`, `translated_text`, `confidence`
- **Dashboard web**
  - Giao diện test nhanh tại `/dashboard`

## Tính năng chính

- Bám sát prompt gốc (4 bước strict order + strict JSON)
- Context memory 5 câu gần nhất
- Realtime pre-clean (filler + duplicated words)
- JSON extraction resilient khi model lẫn text ngoài JSON
- Schema validation fail-fast
- Streaming helper `process_stream`
- Multi-client web mode (HTTP + WebSocket)

## Cấu trúc

```text
.
├── pyproject.toml
├── README.md
├── src/
│   └── meeting_assistant/
│       ├── __init__.py
│       ├── cli.py
│       ├── processor.py
│       ├── prompt.py
│       ├── schema.py
│       ├── utils.py
│       ├── web_server.py
│       └── static/
│           └── index.html
└── tests/
    ├── test_processor_utils.py
    └── test_schema.py
```

## Cài đặt

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Chạy server tổng

```bash
export OPENAI_API_KEY="your_key"
meeting-assistant serve --host 0.0.0.0 --port 8000
```

Mở dashboard test nhanh:

- `http://<ip-server>:8000/dashboard`

## API cho máy client

### 1) HTTP xử lý chunk

`POST /process`

Body:

```json
{
  "client_id": "client-a",
  "context": "We discussed the Q3 rollout timeline.",
  "text": "uh we should maybe move it to next friday because qa not done"
}
```

Response:

```json
{
  "clean_text": "We should move it to next Friday because QA is not done.",
  "translated_text": "Chúng ta nên chuyển sang thứ Sáu tuần tới vì QA chưa xong.",
  "confidence": 0.84,
  "client_id": "client-a"
}
```

### 2) WebSocket realtime

- Connect: `ws://<ip-server>:8000/ws/<client_id>`
- Server sẽ push event `processed` khi có chunk mới được xử lý.

## CLI process (single chunk)

```bash
meeting-assistant process \
  --context "We discussed the Q3 rollout timeline." \
  --text "uh we should maybe move it to next friday because qa not done"
```

Hoặc đọc từ stdin:

```bash
echo "um we we need to ship this this by friday" | meeting-assistant process --stdin
```
