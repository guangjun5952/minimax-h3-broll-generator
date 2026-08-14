# Talking-head video input and automatic editing

## Input decision

Ask first whether the source is a transcript or a talking-head video. Do not ask again when the request already contains one.

For a video input:

1. Verify that the file exists and contains a video stream and an audio stream.
2. Run `scripts/transcribe_video.py` and save `timestamped-transcript.json` beside the project plan.
3. Review uncertain names, English terms, numbers, and product terminology with the user.
4. Merge adjacent ASR segments only when they form one semantic beat. Preserve the first start and last end exactly.
5. Route and prompt normally, then wait for explicit generation approval.
6. After generation QA, run `scripts/assemble_edit.py` to insert B-roll by timestamp.

## Transcription command

```bash
python3 scripts/transcribe_video.py talking-head.mp4 \
  --output timestamped-transcript.json \
  --language zh \
  --backend auto
```

`auto` tries CPU-compatible `openai_whisper` first, then `faster_whisper`, and finally `mlx_whisper`. The selected backend and model are recorded in the output. Model downloads may require network access on first use. If no backend is installed, stop and report the three supported options; do not fabricate timestamps.

Install the isolated local transcription runtime once when no backend is available:

```bash
bash scripts/setup_transcription.sh
```

`transcribe_video.py` automatically re-launches through the skill-local `.venv` afterward; it does not modify the system Python environment.

## Schema 1.6 source contract

```json
"source": {
  "input_mode": "talking_head_video",
  "video_path": "/absolute/path/talking-head.mp4",
  "transcript_path": "/absolute/path/timestamped-transcript.json",
  "transcription_backend": "openai_whisper",
  "timebase": "seconds"
},
"audio_policy": {
  "generated_audio": "sfx_only",
  "music": "forbidden",
  "dialogue": "forbidden",
  "preserve_source_speech": true,
  "sfx_gain_db": -18
},
"edit": {
  "enabled": true,
  "broll_mode": "fullscreen_replace",
  "transition_sec": 0.12,
  "output_name": "final-cut.mp4"
}
```

Every generated segment in a talking-head project must contain numeric `start_sec` and `end_sec`, with `start_sec < end_sec`. Do not insert B-roll outside that range.

## Assembly command

```bash
python3 scripts/assemble_edit.py broll-plan.json \
  --source talking-head.mp4 \
  --generated-dir generated-broll \
  --output final-cut.mp4 \
  --generated-audio sfx_only
```

The editor keeps the source speech track, replaces only the approved timestamped picture ranges, and mixes generated foley at a restrained level. It writes `edit-manifest.json` next to the output.

Use `--generated-audio mute` when a generated clip contains music or when audio QA is uncertain. This is the deterministic fallback: preserve the source speech and mute the generated clip completely.

## Audio policy

- Never add a music track.
- Never use generated speech, dialogue, singing, or voice-over.
- Every H3 prompt must request only named action-synchronous foley and restrained environmental sound.
- Listen to each render before mixing. If any music is audible, reject the render or mute its audio.
- Keep the original speaking track at full level. Default generated SFX gain is `-18 dB`.

## Edit QA

- Final duration matches the source within one frame.
- Source speech remains continuous and synchronized.
- Every inserted shot starts and ends at its approved timestamps.
- No B-roll appears over an `A_ROLL` segment.
- No music, generated dialogue, or unintended voice is audible.
- Text renders pass visual/OCR review before assembly.
