# Long videos from short Muse/Meta AI clips

Use this workflow when the user's video-generation tool limits each operation to about 10 seconds. It keeps each generation within the visible limit and edits the allowed clips into one longer video; it does not bypass account, safety or rate limits.

Meta's official help documents a 10-second maximum for **video editing** and an **Extend** action for previously generated videos. That is not a universal generation limit: features vary by region and product surface, and the Muse personal agent is not the same thing as Meta AI/Vibes. Check the signed-in UI. Plan each generated segment at or below the lower of 10 seconds and the limit actually shown.

## Plan one continuous story

1. Set the target runtime, aspect ratio, frame rate, language and final audio approach.
2. Finish and approve the complete script before generating clips. Create one narration/music mix for the whole video when possible; this avoids a voice or soundtrack reset at every boundary.
3. Break the story into short action beats. Keep each generated segment within the tool's cap; the last can be shorter. Put boundaries at natural motion handoffs, pauses or completed mini-actions—not mid-sentence or mid-gesture.
4. Do not create a scene change just because a segment ended. Continue the same shot/action/environment unless the story itself calls for a real transition.
5. Account for edit overlaps. With clip durations `d_i`, `N` clips and a crossfade of `x` seconds, available final time is `sum(d_i) - x × (N - 1)`. To cover target `T` using max-length clips `M`, use at least `ceil((T - x) / (M - x))` clips when `T > x`; leave a little extra source footage, then pass `--target-duration T` to trim to the exact requested runtime. For match cuts (`x=0`), use `ceil(T/M)`.

## Keep a continuity bible and segment manifest

Write these once and reuse them verbatim unless the story intentionally changes them:

- **Identity:** character names, face, body, outfit, hair, colors, props and relative height. Keep the cast small.
- **World:** exact location, time of day, weather, background objects and left/right screen layout.
- **Image look:** style, palette, contrast, lighting direction/intensity, camera/lens, framing, crop and aspect ratio.
- **Motion:** positions, facing, gaze, prop ownership, movement direction/speed and the exact start/end state of each segment.
- **Audio:** the whole voice/music mix and the time range each segment covers. Prefer laying one continuous audio mix across the final video.

For each segment, record its index, global start/end time, intended duration, script words, action, opening state, ending/bridge state, continuation method (Extend or image reference), exact prompt, filename, status and continuity notes. Use explicit names such as `clip_001.mp4`, `clip_002.mp4`; never sort by file modification time.

## Generate sequentially, not independently

**Preferred: use the visible Extend/continue control.** Generate segment 1, confirm the story/look, then continue from that accepted clip. After the initial look is approved, process the remaining planned segments in order without pausing for approval at every join. Inspect each result; stop only if the UI requires user action, the continuity check fails, or a user decision is genuinely needed. Save each returned version.

**Fallback: continue from a reference frame.** If Extend is unavailable, export the previous clip's last clean frame and use it as the next segment's image reference where supported. Describe its exact end state and continue the same movement. Repeat the same continuity bible, aspect ratio and style settings. If neither continuation nor reference-frame input is available, provide the complete ordered prompt pack for the user; prompt-only continuity is less reliable.

Do not assume a fixed seed or hidden API exists. Use a seed only if the visible product exposes one. Generate candidates only for the current segment, select a good continuation, then proceed.

## Prompt template

Use a stable base plus the segment-specific action. Copy the base text unchanged between clips:

> **Continuation of the same video, segment [N] of [TOTAL].** Match the reference clip/frame exactly: same [character identity, face, body, outfit], same [location, props and screen positions], same [lighting, palette, lens, aspect ratio and framing]. Begin from the exact end state of the previous segment: [position, facing, gaze, prop state and motion phase]. Continue the same [camera movement/action] smoothly and at the same speed; do not reset, jump to a new scene, change wardrobe, add/remove characters or change time of day. In this segment only: [one clear action beat, with start and finish]. End in this bridge state: [specific composition/action that can continue into the next clip]. No title card, fade to black or end-card unless requested. [Audio instruction: use no new dialogue/music, or specify the exact short diegetic effect if required.]

Avoid asking every segment to re-introduce the character, re-establish the location or resolve the whole story. Keep motion simple at joins; whip pans, rapid movement, crowds and fast lighting changes make matching harder. Mark any real scene transition in the manifest instead of letting it happen accidentally at a duration boundary.

## Check each boundary before moving on

Compare the last 0.5–1 second of clip A with the first 0.5–1 second of clip B. Check identity and character count; clothing and props; pose, gaze, screen position and movement direction; camera angle, scale and horizon; lighting, palette and background; and that narration/music does not restart, repeat a word or drop out.

If a mismatch is visible, regenerate B using A's accepted ending frame/state as reference. Do not wait until the full video is assembled to discover continuity failures. A crossfade can hide a small exposure change but may ghost or double moving faces; fix the source or use a match-on-action cut instead.

## Assemble with the included stitcher

Put clips in story order and run from the repository root; the output folder is created automatically:

```bash
python3 scripts/stitch_clips.py clips/clip_001.mp4 clips/clip_002.mp4 clips/clip_003.mp4 \
  --output output/final.mp4 --transition 0.3 --audio audio/full_mix.wav --target-duration 27
```

The helper checks the default 10-second per-clip cap, normalizes output to 1080×1920 at 30 fps by default, encodes a standard MP4 and adds a short transition. Use `--width`, `--height` and `--fps` for another delivery format. Use `--target-duration` to trim surplus footage to the requested runtime; plan the final beat so it does not cut a sentence or action. If available footage is shorter than requested, the helper errors rather than inventing frames. Use `--transition 0` for a deliberate match-on-action cut. A nonzero transition is useful only when clip ends visually match. The full-length `--audio` file should contain the complete narration/music mix so it does not restart per clip. Without `--audio`, the helper joins clip audio when all inputs have compatible audio streams.

Keep segment timing in the manifest and align narration to the final joined timeline. Do not add time by freezing or duplicating a frame unless it is an intentional story hold.

## Final quality pass

Watch the MP4 from beginning to end, preferably on a phone-sized screen. Review every join frame-by-frame if needed. Check requested runtime, aspect ratio, audio sync/loudness, captions, the first 1.5 seconds, repeated frames and sudden changes. Keep all approved source clips and save revisions to new filenames. If a join still feels like two separate clips, regenerate the offending segment rather than adding more transitions.

## Official references

- [Edit a video on Meta AI and Vibes](https://www.meta.com/help/artificial-intelligence/996454095987249/) — Meta documents a 10-second maximum for video edits and an Extend option; feature availability varies.
- [Edit images or animate images with Meta AI and Vibes](https://www.meta.com/help/artificial-intelligence/517678174532704/) — Meta's image-to-video workflow.
- [Muse](https://muse.ai/) — the personal-agent product; do not assume it exposes every Meta AI/Vibes video control.
