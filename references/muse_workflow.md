# Muse and local video workflows: setup and handoff

Use this reference whenever Muse prepares a Roblox story short. Muse's cloud workspace and the creator's device are separate. Choose the video route based on controls actually available in the user's account; see `long_video_stitching.md` for clip continuity and stitching.

## What runs where

- **Muse workspace:** story/script, visual plan, prompt pack, continuity bible, segment manifest, code authoring and checks on files returned by the creator.
- **Video-capable Muse/Meta AI UI (if available):** generation or extension of short clips. The user may need to operate the app/site and download each accepted clip; do not assume Muse's agent VM can access every native app control.
- **Creator's computer:** local FFmpeg stitching, full-length voice/music mix and final MP4 review. The same computer can also run Roblox Studio, `StudioMCP`, viewport capture and the original frame-render pipeline.
- **Actual output:** either generated short clips joined by the local stitcher, or local Roblox Studio renders. Muse must not claim a clip was generated, downloaded, rendered or inspected unless the file/evidence is actually accessible.

Meta's official help currently documents a 10-second maximum for video editing in Meta AI/Vibes and an Extend action for previously generated videos. Product features can vary by region and surface, and the Muse personal agent is distinct from Meta AI/Vibes and the Muse Video research model. Check the signed-in UI for its actual per-operation cap. Plan at most 10 seconds per generation unless the UI imposes a stricter limit; do not use hidden APIs, exceed operation caps or evade usage/safety restrictions.

Meta describes the Muse agent's computer as an isolated Linux workspace. Roblox Studio is officially supported on Windows and macOS, not Linux. Muse's built-in skills are part of the product; Meta's help page says users do not install them separately. Make this repository available by attachment or workspace copy and ask Muse to read `SKILL.md` and the relevant reference files; do not claim the repo is installed as a built-in Muse skill.

## Choose a route

1. **Short AI clips:** If the user's account exposes a video-generation/Extend control, use `long_video_stitching.md`, generate within the visible cap, download the accepted clips, and run `scripts/stitch_clips.py` locally. If no generation control is exposed to Muse, provide the prompt pack and exact save/naming instructions for the user to operate the UI.
2. **Roblox Studio:** If the user wants actual Roblox scenes or has no video-generation control, use the local Studio workflow below. Muse prepares story, plan and code; the creator runs Studio-dependent steps locally and returns the preview.
3. **Do not mix paths silently.** Agree on which look/source is wanted. The AI-clip route may create Roblox-inspired visuals but does not produce real Roblox Studio footage.

## AI-clip handoff

1. Agree on target runtime/aspect ratio and create one approved script and one continuous voice/music mix when possible.
2. Prepare a continuity bible and a chronological segment manifest. Each clip must stay within the UI's actual operation limit; use the preceding accepted clip's Extend control when present, otherwise its last frame/state as the next reference.
3. After the user approves the script and first look, generate the remaining planned segments sequentially without asking for approval at every join. Record each filename, actual duration and prompt/version; inspect each boundary and stop only if the UI requires user action or continuity fails. If generation requires manual UI steps, give the user the full ordered prompt pack instead of making them decide at every segment.
4. Return a folder/bundle with clips in an explicit order (`clip_001.mp4`, `clip_002.mp4`, ...), segment manifest, continuous audio mix (if used) and `HANDOFF.md` containing the exact stitch command.
5. Run the local stitcher, review each join and check audio sync. If a join is visibly wrong, regenerate the offending source segment before trying a stronger transition.
6. Deliver the final MP4 plus the kept source clips and note any limitations. The stitcher reduces editing friction; it cannot guarantee continuity when generations disagree.

## One-time Roblox Studio setup

1. Confirm a local computer with Roblox Studio, a saved place, Python 3.10+ and ffmpeg. The original Studio/MCP examples were tested on Windows; do not claim identical validation on macOS.
2. Identify the local project folder and file-transfer method. Do not assume a shared filesystem. If no direct transfer is available, provide a compact bundle or full file contents and exact copy instructions.
3. Keep canonical project files (`TOOLS.md`, plans and generated scripts) in Muse's workspace and a synchronized copy locally. Include local commands, versions, inputs, outputs and measured times.
4. Include a `HANDOFF.md` with each local run: files to copy, place file and prerequisites, exact command/action, expected outputs, success checks and recovery steps.
5. Ask the creator to run a short two-sentence Studio test. Review returned logs and images before treating the setup as ready.

## Roblox Studio per-video handoff

1. Muse creates the approved script, voice timing and place-1 plan (5–15 seconds) and gives exact local run steps.
2. The creator runs the bundle on their computer with the correct saved Studio place open; if Studio MCP is used, its client runs locally and selects the Studio window by place-file name.
3. Ask for the actual preview/contact sheet and logs. Check framing, faces, continuity, camera collisions, timing and visual quality only from returned evidence.
4. Wait for approval of place 1, then prepare the remaining places, assemble and request final video/quality evidence.

## Safe execution

- Do not use hidden/private generation endpoints or bypass per-operation, account or safety restrictions.
- Do not expose the local Studio MCP port or HTTP bridge to the internet. Keep optional local bridges on loopback.
- Ask before uploading a user's image/place/asset to a generation service or Roblox.
- Strip scripts and executable objects from downloaded Creator Store models before use.

## Official references

- [Muse](https://muse.ai/) — personal agent and secure workspace.
- [How Muse works with skills](https://www.meta.com/help/2797651547267109/) — built-in skills and file-based inputs.
- [Edit a video on Meta AI and Vibes](https://www.meta.com/help/artificial-intelligence/996454095987249/) — video-edit cap and Extend option.
- [Roblox Studio setup](https://create.roblox.com/docs/studio/setup) — supported local operating systems.
- [Roblox Studio MCP setup](https://create.roblox.com/docs/studio/mcp) — local Studio connection.
