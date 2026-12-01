# Roblox story shorts with Muse and local video tools

A guide for making vertical narrated Roblox story shorts in the style of “In this town, ...”. It now supports two rendering paths: **Muse/Meta AI short-video clips joined into a longer edit when those video controls are available**, or the original **Roblox Studio scene-rendering workflow**. The story, continuity plan, voice and final quality check stay central either way.

For long AI-generated videos, plan a sequence of clips no longer than **10 seconds each** (or the stricter limit shown by the user's actual generation screen), continue from the previous clip where the app supports **Extend**, then assemble the results with the included FFmpeg helper. This works within each generation's limits; it does not bypass account, product or safety restrictions. Continuity planning and editing can reduce visible joins, but mismatched source clips may still need to be regenerated.

Muse's personal-agent workspace and the creator's device are separate. Meta's official video help documents generation/editing in Meta AI and Vibes, including a 10-second limit for video edits and an Extend action for generated videos; availability varies by product surface and region. The Muse agent itself may not expose video generation in every account. If it cannot generate clips directly, Muse can prepare the segment prompts and the creator can generate them in the available UI. The local Roblox Studio route remains available for real Roblox-rendered footage.

## What this guide gives you

- **A story-first workflow:** script and voice timing drive the visual beats; technical segment boundaries do not create arbitrary scene changes.
- **Continuity across clips:** a reusable character/world/camera bible, per-segment starting and ending states, reference-frame guidance and join checks.
- **A local clip stitcher:** `scripts/stitch_clips.py` normalizes ordered clips and joins them with a subtle transition or a match-action cut, then adds one continuous audio mix if supplied.
- **The existing Roblox Studio workflow:** place building, characters, directing, frame rendering, captions and video QA.

The repository is production guidance plus a small assembly script, not a ready-made set of characters, maps or Muse credentials. Your stories, assets and style remain yours.

## What you need

For the AI-clip path:
- A video-generation/Extend control in the Muse or Meta AI surface you use. If that feature is not available in your account or region, use Muse to prepare prompts and generate through a supported UI; do not assume an API.
- Python 3 and FFmpeg/ffprobe on the computer where you will assemble the clips.
- Downloaded clips in the intended order. One full-length narration/music mix is recommended for steady audio across joins.

For the Roblox Studio path:
- A local computer with Roblox Studio, a saved place, Python 3.10+ and ffmpeg. Roblox officially supports Windows and macOS; the original Studio/MCP examples here were tested on Windows.
- Enable and run the Studio MCP client locally if using that option; Muse's cloud workspace cannot directly control your local Studio window.

## Use it with Muse

Muse's skills are built into the product rather than installed from a third-party `SKILL.md`. Make this repository available by attaching its files or placing them in Muse's workspace, then ask Muse to read `SKILL.md`, `references/long_video_stitching.md` and (for Roblox rendering) `references/muse_workflow.md` before starting.

Ask Muse to confirm which video controls are actually available. It should use the visible Extend function when present; otherwise generate each short clip from a prompt that references the previous ending frame/state. Muse should provide the exact ordered outputs, a local run command and expected checks. Never use hidden/private endpoints or expose local Studio MCP to the internet.

## How production works

**AI-clip route:**

1. Approve the script, total target duration, aspect ratio and one continuous voice track.
2. Plan segments at natural action handoffs; each stays within the UI's per-generation cap (10 seconds by default), and the final segment may be shorter.
3. Generate sequentially. Prefer Extend from the approved prior clip; if unavailable, use its last frame as the next clip's image reference where supported, plus the same continuity notes.
4. Check every boundary before generating the next clip. Fix a mismatch at its source rather than hiding it with a heavy transition.
5. Run `scripts/stitch_clips.py` on the ordered clips, then inspect the final video and audio on a phone-sized screen.

Example:

```bash
python3 scripts/stitch_clips.py clips/clip_001.mp4 clips/clip_002.mp4 clips/clip_003.mp4 \
  --output output/final.mp4 --transition 0.3 --audio audio/full_mix.wav
```

Use `--transition 0` for a deliberate match-on-action cut. A crossfade can soften a small mismatch but may create ghosting if motion or character position does not match.

**Roblox Studio route:** Muse prepares the scene plan and local code; the creator renders the first place in Studio, returns the preview for approval, then renders the remaining places and assembles the result. See `references/muse_workflow.md` and `references/pipeline.md`.

## Good to know

- Meta AI/Vibes features may differ by region. The documented 10-second cap is for video editing; always follow the actual generation/Extend UI's current limit.
- To request an exact final runtime, add `--target-duration <seconds>` to the stitcher command; leave enough footage for the transitions and plan the last beat so trimming does not cut it short.
- A smooth edit depends on matching action, character identity, framing and audio—not merely concatenating files. See `references/long_video_stitching.md` for the continuity procedure.
- FFmpeg assembly is local. The stitcher does not generate footage, repair inconsistent characters or guarantee a seamless result if the input clips do not match.
- For Studio viewport capture, Studio must remain visible; a covered window can produce empty frames.
- Creator Store models can contain scripts. Strip untrusted scripts before use; do not upload places or assets without consent.

## What’s inside

| File | What it is |
|---|---|
| `SKILL.md` | Muse workflow, approval gates and reference navigation |
| `references/long_video_stitching.md` | Segment planning, continuity prompts, Extend/reference-frame workflow and join QA |
| `scripts/stitch_clips.py` | Local FFmpeg stitcher for short ordered clips |
| `references/muse_workflow.md` | Muse/cloud and local-computer boundary for Roblox Studio |
| `references/styles.md` | Style menu and tested defaults |
| `references/viral_patterns.md` | Story, hook, places, camera, look, cast, faces, captions and sound patterns |
| `references/story.md` | Story structure, writing rules and hook checks |
| `references/directing.md` | How to stage each sentence without changing the story |
| `references/camera_and_shots.md` | Shot sizes, camera moves, framing and collision rules |
| `references/world_and_light.md` | Safe place-building, background life, mood lighting and colour |
| `references/characters_and_faces.md` | Character building, faces and accessory checks |
| `references/animation_and_effects.md` | Acting, animation, effects and comic stickers |
| `references/pipeline.md` | Local Studio pipeline, rendering, voice, assembly and QA traps |
| `references/troubleshooting.md` | Known failures, causes and fixes |
| `references/craft.md` | Film-craft research and sources |

## Fair play

- Use original stories and characters; do not copy another channel's characters, videos or look one-to-one.
- Use only footage, images, music and sound you have rights to.
- Strip scripts from Creator Store models before use.
- Nothing is uploaded to Roblox or a third-party generation service without your consent.

## License

MIT (see `LICENSE`). Roblox and Roblox Studio are trademarks of Roblox Corporation; this project is not affiliated with Roblox.
