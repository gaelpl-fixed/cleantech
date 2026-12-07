# ALFA 3.52 — intro bubble animation

The animated phase is now read during Compose composition and passed into the Canvas drawing lambda as a frame value. This explicitly invalidates the composable on every animation frame, preventing visible bubbles from remaining static when draw-only state observation is not propagated by the host layout.

The 11 opaque bubbles remain on the topmost full-screen Canvas and retain a diameter equal to 75% of the START button width. Version: 3.52.0-alpha (versionCode 83).
