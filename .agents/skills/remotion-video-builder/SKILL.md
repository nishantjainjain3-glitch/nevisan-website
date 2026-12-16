---
name: remotion-video-builder
description: "Guidelines and composition structures for building programmatic, canvas-rendered videos in React using Remotion."
---

# Remotion Programmatic Video Builder

Use this skill when you need to generate programmatic video sequences, slide presentations, text-to-speech timelines, or visual dashboards using React and HTML Canvas rendering.

## Core Structure

1. **Composition**: Register video dimensions, frame rate (fps), and duration in frames.
2. **Timeline / Sequences**: Use `<Sequence>` components to slide and fade items at specific intervals.
3. **Interpolation**: Drive opacity, positions, and colors based on the current frame index (`useCurrentFrame()`).

## Basic Composition Code Template

```tsx
import {Composition, Sequence, useCurrentFrame, useVideoConfig, spring} from 'remotion';

export const MyVideo = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  
  // Smooth spring bounce animation on frame 0
  const scale = spring({
    frame,
    fps,
    config: {damping: 12},
  });

  return (
    <div style={{
      flex: 1,
      backgroundColor: '#0a0a16',
      justifyContent: 'center',
      alignItems: 'center',
      display: 'flex'
    }}>
      <h1 style={{
        transform: `scale(${scale})`,
        color: '#ffffff',
        fontFamily: 'system-ui',
        fontSize: 80
      }}>
        Programmatic Video
      </h1>
    </div>
  );
};
```
