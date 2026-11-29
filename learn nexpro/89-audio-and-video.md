# 89. Audio, video, and the media DOM

Audio and video elements expose playback state and time through the browser. Source elements declare media formats. Track elements provide time-aligned captions or subtitles.

Studio supplies WAV and WebM sources, English captions, and buttons for play, pause, and restart. It shows the media state using `media_status`.

Native controls give users a familiar player. Format availability depends on installed browser codecs. Provide an accessible alternative when media is essential.

**Practice.** Add an `ended` binding that displays a completion message. Verify playback and seeking with the developer tools network panel.

[Media reference](../docs/web-platform.md#media-iframes-and-host-files)
