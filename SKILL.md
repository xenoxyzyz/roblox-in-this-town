---
name: roblox-in-this-town
description: Plan and produce narrated vertical Roblox story shorts with Muse. Use video-capable tools to create short clips within the actual UI limit, have Muse generate one full-length spoken narration audio track, then assemble and export the final video through the Concat editor MCP workflow, or use the creator's local Roblox Studio rendering workflow. Includes continuity planning, prompt chaining, voice and quality checks; do not claim unsupported tools or API access.
---

# Roblox story shorts with Muse and Concat

This skill guides Muse through story development and two video paths: short AI-generated clips assembled with Muse-generated spoken narration in Concat, or real Roblox scene rendering in the creator's local Studio. Muse prepares the plan, narration audio and prompts/code; use `references/long_video_stitching.md` for the segmented AI-clip path and `references/muse_workflow.md` plus `references/pipeline.md` for local Studio.

## Principles

1. **The story is king.** Use `references/viral_patterns.md` to sharpen, not replace, the user's idea.
2. **The voice is the clock.** Script → one continuous voice track → word timings → visual beats.
3. **A technical clip boundary is not a story beat.** Never introduce a new scene, character, camera or music merely because a generation reached its duration cap. Continue the same action across boundaries unless the story calls for a real transition.
4. **Continuity before stitching.** Reuse the same character/world/camera notes, prefer the product's visible Extend control, and check each clip's ending against the next beginning. A crossfade cannot repair different faces, positions or action.
5. **Sequential continuity.** Approve the story and first look, then generate in order and inspect every join; do not pause for routine approval at every segment. For the Roblox path, prepare and approve place 1 before the rest.
6. **Respect generation limits.** Keep every generation at or below the limit shown in the actual UI; use 10 seconds as the planning default only when the current tool allows it. Segment-and-edit is ordinary post-production, not a way to evade account, safety or rate limits.
7. **Be honest about tools and review.** Use only video controls available to the user. Do not invent APIs, claim a clip was generated without evidence, or say a final video was visually checked if it was not accessible.
8. **Protect the user's work.** Ask before uploading any user asset to a third-party tool or Roblox. Strip untrusted scripts from Creator Store models.

## Fixed foundation and free style

Keep these layers apart:

1. **Technical foundation:** image/video generation constraints, continuity, rendering, voice and assembly (`references/long_video_stitching.md`, `references/pipeline.md`, `references/troubleshooting.md`).
2. **Measured baseline:** story, hook, framing, captions and sound defaults (`references/viral_patterns.md`); treat them as defaults, not rigid rules.
3. **The user's style:** world, characters, faces, camera, captions, voice, tone, graphics and music (`references/styles.md`). Offer concrete options and let the user judge them.

This repository includes guidance and a Concat MCP assembly client, not a source of Muse credentials or hidden generation endpoints. Meta AI/Vibes officially documents a 10-second limit for video editing and an Extend control for generated clips; feature availability and generation limits may vary by product surface and region. Check the actual UI before each task. Muse's personal agent, Meta AI/Vibes and the Muse Video research model are not interchangeable products. Muse must verify that its current workspace has an audio/speech-generation capability before promising a narrated final video; if unavailable, say so rather than claiming an audio file exists.

## Workflow

**Before a video:** Read `references/long_video_stitching.md` for AI-generated clips. Check the actual video controls, maximum duration per operation, output aspect ratio, workspace download path and whether Extend or image-to-video references are available. Confirm a speech-generation tool is available to Muse so it can produce the narration audio file itself. If a required generation control is unavailable, tell the user and prepare a prompt/script pack rather than pretending to generate media. For Roblox Studio, read `references/muse_workflow.md` first.

**Shared preparation:**

1. Shape the user's idea into a script; preserve the premise and get approval (`references/story.md`).
2. Set target total duration and aspect ratio. Write the complete narration and ask once for narration language if it is not supplied. Use Muse's available speech-generation tool to create one full-length spoken narration audio file in the workspace before final assembly; keep it as the audio sync master rather than generating a new voice per clip. If Muse cannot create audio in the current workspace, disclose that limitation and do not label the export as narrated.
3. Write a compact continuity bible (character identity/wardrobe, world, props, lighting, lens/framing, camera direction, color and audio). Save a segment manifest with each clip's time range, action, start state, end state, prompt, reference frame and output path, plus the narration file path.

**AI-clip path:**

4. Split the timeline into natural action beats no longer than the actual per-generation limit (10 seconds by default only if allowed). Do not break a sentence or action solely at the 10-second mark; the final segment can be shorter.
5. Generate clip 1 and approve its look. Then generate the remaining planned segments sequentially without pausing for approval at every join. Use the visible Extend/continue feature if available; otherwise use the preceding clip's final frame as a reference when supported and restate the continuity bible plus exact starting state. Stop only if the UI requires user action or a continuity problem needs a decision.
6. Review the last and first frames at every boundary. If character identity, position, lighting, camera direction or action does not match, regenerate that segment before moving on. Keep versions; don't hide a bad join with a long dissolve.
7. After all segments pass, use Concat to assemble the ordered clips and Muse-generated narration audio. If Concat is not installed on Ubuntu/Debian, run `scripts/install_concat.sh`. Then run `scripts/concat_assemble.py` with the clip folder and narration file; it saves a Concat project and exports/verifies one MP4. Inspect the final video, every join and the narration audio; see `references/long_video_stitching.md`. Do not silently switch to the legacy FFmpeg stitcher if Concat fails—report the error and fix the Concat setup.

**Roblox Studio path:**

4. Select/reuse places, cast and props (`references/world_and_light.md`, `references/characters_and_faces.md`).
5. Plan, render and approve place 1 only (5–15 seconds); send exact local run instructions and wait for the returned preview/evidence.
6. After approval, plan/render other places, assemble and review the quality report (`references/pipeline.md`).

## Context and time management

- Treat project files (continuity bible, segment manifest, `TOOLS.md`, approved script and prompts) as canonical; do not rely on chat history alone.
- Read references only when needed. Keep the prompt for each generation focused on what changes while repeating only the continuity details that must stay fixed.
- Generate sequentially so each accepted ending can inform the next segment; avoid producing many unrelated candidates at once.
- Use one full-length voice track when possible; it prevents narration tone and timing resets at every clip boundary.
- The Concat assembler defaults to 1080×1920 at 30 fps and uses straight cuts. It naturally sorts clip filenames in a folder or honors explicit path order, places the full narration at timeline time 0 and saves a reusable Concat project. The narration audio must not outlast the video sequence.
- For local Roblox Studio, run frame capture/render loops as scripts on the creator's computer, never as one chat/tool call per frame.
- Numbers do not replace looking: review the joined clip, especially every segment boundary, and preserve approved versions.

## Talking to the user

- Use the user's language. Ask once which language to use for narration and on-screen text.
- Ask for a total target duration and aspect ratio only if not supplied; recommend an option when helpful.
- Ask about choices the user can judge (tone, hero, look), not implementation details.
- Get approval for the story and first visual segment. After feedback, adjust one thing and show the same moment again.

## References

- `references/long_video_stitching.md` — segment plan, continuity prompts, Extend/reference-frame workflow, joins and local stitcher
- `references/muse_workflow.md` — Muse/cloud and local-computer boundary for Roblox Studio
- `references/styles.md` — style menu and tested defaults
- `references/directing.md` — staging each sentence without changing the story
- `references/viral_patterns.md` — story, hook, camera, look, cast, captions and sound patterns
- `references/story.md` — structure, writing rules and hook checks
- `references/camera_and_shots.md` — shot sizes, moves, routes, 9:16 framing and collision rules
- `references/world_and_light.md` — safe kits, places, background life, lighting and colour
- `references/characters_and_faces.md` — cast, appearance and face work
- `references/animation_and_effects.md` — animation, acting, effects and stickers
- `references/pipeline.md` — local Studio rendering, voice, assembly and quality checks
- `references/troubleshooting.md` — known bugs and fixes
- `references/craft.md` — film-craft research and sources
- `scripts/concat_assemble.py` — Concat MCP assembler for ordered clips plus Muse-generated narration
- `scripts/install_concat.sh` — checksum-verified Concat installer for Ubuntu/Debian Linux
- `scripts/stitch_clips.py` — secondary local FFmpeg clip assembler
