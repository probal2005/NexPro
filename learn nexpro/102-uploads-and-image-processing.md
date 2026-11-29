# 102. Uploads and image processing

Multipart forms send text and file parts. A file handle holds input until the application selects a local destination. Declared metadata comes from the client.

Try the Uploader with one small binary or text file. For an image operation, use the optional Pillow adapter to decode an image and fit it within a bounding box.

Upload a file with the wrong media type, then retry a valid upload with the same destination. Resize a wide image and verify the aspect ratio remains unchanged.

[Uploader](../examples/server-apps/upload.pa) · [Image Resizer](../examples/server-apps/resize.pa)
