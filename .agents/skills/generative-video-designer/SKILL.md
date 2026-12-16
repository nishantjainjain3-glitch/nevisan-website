---
name: generative-video-designer
description: "Guidelines and prompt engineering strategies for generating cinematic videos and transitions from text or static images using MuAPI video models (Veo, Kling, Wan)."
---

# Generative Video Designer (MuAPI)

Use this skill when you need to generate promotional clips, video animations, transition effects, or video assets from text descriptions or base images using MuAPI generative video tools.

## Core Prompting Strategies

### 1. Camera Direction & Motion
Generative video models require explicit instructions on camera movements to prevent static panning:
- *Pan*: "Slow horizontal panning shot from left to right revealing..."
- *Zoom/Dolly*: "Dolly zoom in focusing on the details of..."
- *Drone*: "Low-altitude drone flyover capturing..."
- *Orbit*: "360-degree orbiting shot around the subject..."

### 2. Style & Visual Details
- *Cinematography*: "Cinematic lighting, volumetric rays, high contrast, photorealistic, 8k resolution, 35mm lens."
- *Aesthetic*: "Premium luxury brand style, elegant, minimalist color palette, slow-motion."

## Workflow Patterns

### Text-to-Video Workflow
When generating a video from a text description using `muapi_video_generate`:
1. Outline the visual scene, characters, and camera movement.
2. Specify formatting preferences (e.g., aspect ratio, resolution, framerate).
3. Submit the prompt and track the generation status until complete.

### Image-to-Video (Style Consistency) Workflow
To ensure high visual quality and character consistency:
1. Generate a high-fidelity starting image first using `muapi_image_generate`.
2. Pass the generated image path/URL to `muapi_video_from_image`.
3. Provide descriptive instructions on how the elements in the image should move or react (e.g., "The steam gently rises from the tea cup, swirling slowly in the air").
