# Roblox story shorts with Muse and Concat

A guide for making vertical narrated Roblox story shorts in the style of “In this town, ...”. It supports **short AI-generated video clips assembled into one longer narrated edit with Concat**, or the original **Roblox Studio scene-rendering workflow**. Muse prepares the story, generates the spoken narration audio when its speech tool is available, plans the clip sequence and returns the final export for review.

For longer AI-generated videos, keep each clip within the actual generation limit (10 seconds is only a planning default), continue from the previous clip where the app supports **Extend**, and generate one full-length narration audio track. The included assembler uses Concat's built-in MCP interface to place the ordered clips and narration on a timeline and export one MP4. This is normal post-production; it does not bypass account, product or safety restrictions. Continuity planning and editing can reduce visible joins, but mismatched source clips may still need to be regenerated.

Muse's personal-agent workspace and the creator's device are separate. Meta's official video help documents generation/editing in Meta AI and Vibes, including a 10-second limit for video edits and an Extend action for generated videos; availability varies by product surface and region. Muse must check whether its current workspace has video and speech-generation tools; it must not claim to have created a clip or narration file unless that file exists. If a generation tool is unavailable, Muse should say so and provide the prompts or narration script rather than claim a narrated final export. The local Roblox Studio route remains available for real Roblox-rendered footage.

## What this guide gives you

- **A story-first workflow:** script and voice timing drive the visual beats; technical segment boundaries do not create arbitrary scene changes.
- **Continuity across clips:** a reusable character/world/camera bible, per-segment starting and ending states, reference-frame guidance and join checks.
- **A Concat-powered final-video workflow:** `scripts/concat_assemble.py` combines ordered clips with Muse's full-length narration audio, saves a Concat project and verifies the exported MP4.
- **A legacy FFmpeg stitcher:** `scripts/stitch_clips.py` remains available as a secondary local option; the primary workflow uses Concat.
- **The existing Roblox Studio workflow:** place building, characters, directing, frame rendering, captions and video QA.

The repository is production guidance plus a small assembly script, not a ready-made set of characters, maps or Muse credentials. Your stories, assets and style remain yours.

## What you need

For the AI-clip path:
- A video-generation/Extend control in the Muse or Meta AI surface you use. If that feature is not available in the workspace/account, use Muse to prepare prompts; do not assume a hidden API.
- A speech-generation capability available to Muse so it can create the narration audio file itself. Save one full-length spoken narration track in the workspace before assembly.
- Concat 0.2.13 or newer, Python 3, and the ordered clips plus narration file in Muse's workspace. On Ubuntu/Debian Linux, install the tested Concat release with `scripts/install_concat.sh`.

For the Roblox Studio path:
- A local computer with Roblox Studio, a saved place, Python 3.10+ and ffmpeg. Roblox officially supports Windows and macOS; the original Studio/MCP examples here were tested on Windows.
- Enable and run the Studio MCP client locally if using that option; Muse's cloud workspace cannot directly control your local Studio window.

## Use it with Muse

Muse's skills are built into the product rather than installed from a third-party `SKILL.md`. Make this repository available in Muse's workspace, then ask Muse to read `SKILL.md`, `references/long_video_stitching.md` and (for Roblox rendering) `references/muse_workflow.md` before starting.

Ask Muse to confirm which video and speech-generation controls are actually available. For a finished narrated video, Muse must generate a complete narration audio file itself, save it beside the generated clips, and then run `scripts/concat_assemble.py`; that script starts Concat's built-in MCP server in headless mode, so a separate MCP connector is not needed. If Concat is missing on Ubuntu/Debian, run `scripts/install_concat.sh` first. Never use hidden/private generation endpoints or expose local Studio MCP to the internet.

## How production works

**AI-clip route:**

1. Approve the script, total target duration, aspect ratio and one continuous voice track.
2. Plan segments at natural action handoffs; each stays within the UI's per-generation cap (10 seconds by default), and the final segment may be shorter.
3. Generate sequentially. Prefer Extend from the approved prior clip; if unavailable, use its last frame as the next clip's image reference where supported, plus the same continuity notes.
4. Check every boundary before generating the next clip. Fix a mismatch at its source rather than hiding it with a heavy transition.
5. Have Muse generate one full-length spoken narration audio file. Run the Concat assembler on the ordered clips and narration, then inspect the final video and audio on a phone-sized screen.

Example:

```bash
./scripts/install_concat.sh   # Ubuntu/Debian only; one-time setup if Concat is not installed
python3 scripts/concat_assemble.py --clips-dir clips \
  --narration output/narration.wav --output output/final.mp4
```

The clips directory is read in natural filename order (`clip_2` before `clip_10`); alternatively, pass clip paths explicitly in story order. The assembler defaults to 1080×1920 at 30 fps, uses straight cuts, saves a Concat project beside the MP4 and refuses to replace an existing export unless `--overwrite` is given. The narration must fit within the assembled video duration; add footage or regenerate a shorter voice track rather than leaving the voice over a blank ending.

**Roblox Studio route:** Muse prepares the scene plan and local code; the creator renders the first place in Studio, returns the preview for approval, then renders the remaining places and assembles the result. See `references/muse_workflow.md` and `references/pipeline.md`.

## Good to know

- Meta AI/Vibes features may differ by region. The documented 10-second cap is for video editing; always follow the actual generation/Extend UI's current limit.
- To request an exact final runtime, add `--target-duration <seconds>` to the stitcher command; leave enough footage for the transitions and plan the last beat so trimming does not cut it short.
- A smooth edit depends on matching action, character identity, framing and audio—not merely concatenating files. See `references/long_video_stitching.md` for the continuity procedure.
- Concat assembly is local. The assembler does not generate footage or speech, repair inconsistent characters or guarantee a seamless result if the input clips do not match. Muse must create the narration audio before calling it.
- Concat is downloaded from the [official GitHub releases](https://github.com/jub0t/Concat/releases) and is not bundled in this repository. The assembler uses its documented [MCP interface](https://github.com/jub0t/Concat/blob/main/docs/MCP.md). Concat is AGPL-3.0-or-later; this guide remains MIT-licensed.
- For Studio viewport capture, Studio must remain visible; a covered window can produce empty frames.
- Creator Store models can contain scripts. Strip untrusted scripts before use; do not upload places or assets without consent.

## What’s inside

| File | What it is |
|---|---|
| `SKILL.md` | Muse workflow, approval gates and reference navigation |
| `references/long_video_stitching.md` | Segment planning, continuity prompts, Extend/reference-frame workflow and join QA |
| `scripts/concat_assemble.py` | Concat MCP client that joins clips, adds narration, exports and verifies an MP4 |
| `scripts/install_concat.sh` | Checksum-verified installer for Concat on Ubuntu/Debian Linux |
| `scripts/stitch_clips.py` | Secondary local FFmpeg stitcher for short ordered clips |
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
