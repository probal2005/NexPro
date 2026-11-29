<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# NexPro web portfolio reports

The [project index](../../projects/README.md#web-and-browser-projects) links six editable Playground forms and their sample web reports. Their calculations are in the individual projects. [render.pa](render.pa) builds semantic HTML and [style.pa](style.pa) builds the responsive stylesheet.

From the repository root, run `npm ci` and `npm run build`. The build runs the sample inputs through the NexPro CLI and writes the resulting pages under `dist/projects/`. To open them locally, run `python -m http.server 8000 --bind 127.0.0.1 -d dist` and visit `http://127.0.0.1:8000/projects/conference-schedule/preview.html`.
