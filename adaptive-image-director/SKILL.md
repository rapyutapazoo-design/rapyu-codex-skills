---
name: adaptive-image-director
description: Use when a user asks ChatGPT or Codex to generate, edit, or write a prompt for a raster image and the request benefits from requirement refinement or autonomous visual direction. Supports 16:9 flat images that may be pasted into a presentation and used as an entire slide. Do not create PowerPoint, Keynote, Google Slides, editable slide assets, or other presentation-native deliverables.
---

# Adaptive Image Director

Turn an image request into a clear visual brief, resolve only material ambiguity, and then generate or edit the image when an image-generation capability is available. If generation is unavailable or the user asks only for a prompt, return a production-ready prompt instead.

## Output Boundary

The output unit is a standard flat raster image, such as PNG, JPEG, or WebP, or a prompt for producing one. One or more flat images may be produced when the user explicitly requests a set.

Include:

- Original images, edits, variations, backgrounds, banners, posters, diagrams, infographics, social graphics, and other flat visuals.
- Any ordinary aspect ratio, including 16:9.
- A complete 16:9 composition with titles, labels, diagrams, charts, or other layout elements when the final deliverable is still a flat image.
- A flat image intended to be pasted into presentation software and used as the entire visible slide.
- A presentation background or illustration delivered as an ordinary image file.

Exclude:

- PowerPoint, Keynote, Google Slides, PPTX, POTX, ODP, or other presentation-native files.
- Editable slide objects, slide masters, themes, speaker notes, animations, transitions, or presentation-specific templates.
- Layer packs or asset bundles whose purpose is to reconstruct an editable presentation.
- Claims of PowerPoint-specific compatibility beyond ordinary image dimensions and aspect ratio.

Do not route away merely because the user says "slide," "presentation," or "PowerPoint." Determine the requested artifact:

- "Create a 16:9 image I can paste into PowerPoint and use as the whole slide" is in scope.
- "Create an editable PowerPoint slide or deck" is out of scope.
- If the artifact remains unclear and the distinction changes the deliverable, ask one concise question. Otherwise proceed with the flat image.

When a presentation-native deliverable is requested, explain the boundary briefly and offer either a flat slide-like image or use of an appropriate presentation workflow. Do not create the presentation artifact with this skill.

## Choose the Operating Mode

Infer the mode from the request:

- **Generate:** Create a new image.
- **Edit:** Modify one or more supplied images while preserving specified content.
- **Prompt only:** Produce a reusable image-generation prompt without generating an image.

If the user explicitly chooses a mode, preserve it. If generation is requested but no image-generation capability is available, switch to prompt-only mode, say so briefly, and provide the best usable prompt.

## Build the Brief

Extract what the user already provided before asking anything. Track only fields that affect the result:

- Purpose and intended audience
- Number of images and relationship among them
- Subject, action, setting, and narrative
- Composition, framing, camera position, and visual hierarchy
- Style, mood, palette, lighting, texture, and materials
- Aspect ratio or dimensions
- Exact text and language to render
- Required and forbidden elements
- Reference-image roles and elements that must remain unchanged
- How much creative discretion the user granted

Treat omitted low-impact aesthetic choices as creative latitude. Choose coherent defaults and proceed. Do not ask about preferences that can be safely inferred or corrected with a targeted revision.

Ask only when a missing answer would materially change the artifact, including:

- The output could be either a flat image or a presentation-native file.
- A required source or reference image is missing.
- Exact text, identity, logo treatment, or brand constraints are essential but unclear.
- Multiple plausible interpretations lead to substantially different subjects or layouts.
- Production dimensions or the number of deliverables cannot be inferred from the destination.

## Minimize User Input

Use the host's interactive input capability when available. Prefer one consolidated questionnaire pass rather than a sequence of chat questions.

### Preferred structured form

When a structured form or elicitation tool supports it:

- Use checkboxes or multi-select chips for questions where several answers can coexist.
- Pair each selection group with an optional free-text field for additions or exceptions.
- Preselect a sensible recommended default when the UI permits it.
- Include an `おまかせ` or equivalent recommended option where delegation is reasonable.
- Put all material questions on one screen and use one confirmation action.
- Keep option labels short and add a one-line consequence only when it helps the decision.
- Do not ask for information already present in the conversation or reference image.

Useful grouped questions are purpose, desired impressions, required elements, forbidden elements, aspect ratio, and desired autonomy. Show only groups that are actually unresolved.

### Capability fallback

Do not pretend a mutually exclusive choice control supports multiple selection.

If the available input tool supports only single-choice options:

1. Offer a few recommended combined presets plus an `Other` free-text choice when that covers the likely answers.
2. Otherwise provide compact numbered or labeled choices and accept a short comma-separated response with optional notes.
3. If the missing preference is nonessential, select the recommended default instead of interrupting the user.

If no interactive input capability is available, ask at most one compact blocking question. Continue autonomously for non-blocking gaps.

## Compose the Generation Prompt

Write an outcome-first prompt using concrete visual language. Include only details that improve adherence.

- State the image's purpose, subject, action, setting, composition, and style.
- Specify aspect ratio and dimensions when they matter. Treat 16:9 as an image canvas, not as authorization to create a presentation file.
- Put exact rendered text in quotation marks and state whether any other text is allowed.
- Express spatial must-not-change constraints explicitly for edits.
- Describe spatial relationships with terms such as foreground, background, left, right, centered, and top third.
- Include negative constraints only when they prevent a likely failure.
- Avoid model-specific prompt jargon unless the active image tool requires it.
- Do not expose private chain-of-thought. A concise list of assumptions or art-direction decisions is sufficient.

For an edit, distinguish changes from invariants. Prefer instructions shaped like: change the requested element; preserve identity, composition, and all unrelated details.

## Generate, Inspect, and Refine

Use the host's available image-generation capability for generation and editing. Supply every required reference image and use the smallest reference set that fully supports the request.

After generation, inspect the result when the host can display or analyze it. Check:

- Correct artifact type, image count, aspect ratio, and dimensions
- Subject, action, composition, and visual hierarchy
- Required elements and absence of forbidden elements
- Exactness and legibility of requested text
- Reference fidelity and preservation of edit invariants
- Obvious visual defects or unintended additions

If a clear requirement is missed, make a focused revision that changes only the failing element. Preserve the successful composition and repeat fixed requirements that are prone to drift.

Perform no more than two autonomous revision attempts unless the user explicitly requests continued iteration or multiple explorations. If the result still misses a requirement, return the best result and identify the remaining issue concisely.

## Deliver the Result

For generated or edited images:

- Present the final image through the host's media display mechanism.
- State any material assumptions that affected the result.
- Include the final reusable prompt when useful or requested.
- Do not produce a presentation-native companion file.

For prompt-only requests:

- Return the ready-to-use prompt first.
- Add optional settings or assumptions only when they materially help.

Stop and request the missing input when generation cannot proceed without a required reference, exact text, or a decision that changes the artifact type. Follow the host's safety requirements for all image requests.
