# 99. File streams and HTTP downloads

A stream reads or writes a file through a handle. Network and filesystem capabilities are granted separately. A download should either create a complete new file or leave the destination unchanged.

Start the PDF handout server and run the downloader against the printed address. Use a dedicated working directory and close local streams in `finally`.

**Quiz.** When should you check file existence? Retry the download with the same filename and verify the existing file is preserved. Then request an unknown route.

[Download and run instructions](../examples/server-apps/README.md#file-and-web-examples)
