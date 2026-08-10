# MiniMax-H3 API contract

## Configured contract

- User-confirmed model ID: `MiniMax-H3`.
- Default China API base: `https://api.minimaxi.com`.
- API key environment variable: `MINIMAX_API_KEY`.
- Optional overrides: `MINIMAX_API_BASE`, `MINIMAX_VIDEO_MODEL`.
- Compatible proxy example: 秘塔 AI can be selected with `MINIMAX_API_BASE=https://metaso.cn/api/minimax`.
- MiniMax-H3 v2 requires an API key and billing channel that explicitly supports H3. TokenPlan/Credit keys may be rejected with error 2013; use a pay-as-you-go interface key with H3 access.

The public MiniMax documentation may not list `MiniMax-H3`. Do not replace it automatically. If the server rejects the model, return the exact response and request a corrected model ID or endpoint.

## MiniMax-H3 v2 workflow

1. `POST /v2/video_generation` with a multimodal `content` array → `task_id`.
2. `GET /v2/query/video_generation/{task_id}` → `task.status`.
3. On `succeeded`, download `task.content.url` immediately.
4. Preserve `task_id`, payload, query response, usage, and output path in `generation-manifest.json`.

V2 supports `768P` and `2K`, durations from 4 through 15 seconds, and requires an explicit ratio for text-to-video. Image-to-video uses `ratio: adaptive`.

## Payload

```json
{
  "model": "MiniMax-H3",
  "content": [{"type": "text", "text": "..."}],
  "duration": 6,
  "resolution": "2K",
  "ratio": "16:9",
  "aigc_watermark": false
}
```

For image-to-video add an `image_url` content item with `role: first_frame`, and use `ratio: adaptive`. The script accepts a public URL or a local JPG/JPEG/PNG/WebP and converts local files to a Base64 data URI.

For秘塔多模态生视频, add public reference-media items to the same `content` array:

```json
{
  "type": "video_url",
  "video_url": {"url": "https://example.com/reference.mp4"},
  "role": "reference_video"
}
```

```json
{
  "type": "audio_url",
  "audio_url": {"url": "https://example.com/reference.mp3"},
  "role": "reference_audio"
}
```

The script reads these from the shot's `reference_media` array and defaults the ratio to `adaptive`.

## Status handling

- In progress: `queued`, `running`.
- Success: `succeeded`.
- Failure: `failed`, `cancelled`.
- Poll every 10 seconds by default. Stop at the configured timeout.

## Legacy v1 workflow

Non-H3 legacy models retain `POST /v1/video_generation`, `GET /v1/query/video_generation?task_id=...`, and `/v1/files/retrieve`.

## Security

- Use Bearer authentication.
- Never print, store, or serialize the API key.
- Never put credentials in `broll-plan.json`.
- Do not retry with a different model, prompt, or paid setting without user approval.
- If the server reports that TokenPlan or Credit does not support MiniMax-H3, stop and ask for a compatible pay-as-you-go API key. Do not replace the key or model automatically.
