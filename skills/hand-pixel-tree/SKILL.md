---
name: hand-pixel-tree
description: Build interactive hand-tracking pixel/ASCII art web apps. Use when user wants webcam gesture control, MediaPipe Hands skeleton overlay, split-screen reel format, or pixel art that builds stage-by-stage from gestures. Visual only, no storyline.
---

# Hand Pixel Art Builder

## Core Stack
- Single index.html
- MediaPipe Hands CDN: @mediapipe/hands, @mediapipe/camera_utils, @mediapipe/drawing_utils
- Canvas 2D for pixel grid rendering, requestAnimationFrame
- Webcam mirrored: ctx.scale(-1,1)

## Layout Rule (Reel Format)
Top: webcam + skeleton. Bottom: pixel canvas. Ratio 40/60, aspect 9:16 container centered.

## Skeleton Style
White glowing dots r=3-4, lines 1.5px rgba(255,255,255,0.9), shadowBlur 8. Draw HAND_CONNECTIONS.

## Pixel Rendering Rule
Never draw smooth shapes. Define target shape as grid mask function isInside(x,y).
Each cell: dot/char with color + brightness by position for fake 3D shading.
Reveal animation: progress 0->1, cell appears when normalizedY < progress, scale-in with overshoot.

## Gesture Detection
- Open palm: 5 fingers extended
- Point: only index extended
- Peace: index+middle extended
- Pinch: dist(4,8) < 0.05
- Fist: 0 fingers extended
- Two hands open: hands.length==2 && both 5 fingers
- Heart: hands.length==2 && dist(leftIndex,rightIndex)<0.08 && dist(leftThumb,rightThumb)<0.08
Debounce: hold gesture 300ms before triggering, trigger once per stage.

## Stage System
stages = [] each {gesture, name, draw(ctx,progress,time)}
State machine advances sequentially, never backwards. Keyboard 1-9 fallback for testing/recording without camera.

## Reusable Shapes
Christmas tree: stacked triangles, ground: concentric ellipses, star: cross sparkle, gifts: rectangles with ribbon cross, reindeer/animal: bitmap string array map '#' to pixel.
Swap shape mask to make: birthday cake, rocket, flower, Thai temple, character - keep same gesture engine.

## Polish
Twinkling starfield background, falling snow particles, color cycling lights, hint text for next gesture.
