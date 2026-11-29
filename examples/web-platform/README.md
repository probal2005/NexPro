<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Web-platform examples

These examples use NexPro 11.0. Run the commands from the repository root.
Use local CLI or standalone Python for examples that open a server or write files.

| Example | What it demonstrates |
| --- | --- |
| [Field Guide](site.pa) | Semantic multi-page HTML, navigation, metadata, assets and UTF-8 |
| [Supplier report](report.pa) | Import a reconciliation result and generate an accessible responsive table |
| [Reference practice](reference.pa) | Formatting elements, column groups, and expandable formatting and forms quizzes |
| [Workshop Studio](studio.pa) | Typed registration, browser API requests, DOM actions, sandboxed iframe, audio and captioned video |

## Generate static documents

```sh
mkdir -p site/assets
cp examples/web-platform/site.css site/assets/site.css
cp web/favicon.png site/assets/icon.png
nexpro run examples/web-platform/site.pa --io-root site
nexpro run examples/supplier-reconciliation/main.pa < examples/supplier-reconciliation/sample.json \
  | nexpro run examples/web-platform/report.pa > site/report.html
nexpro run examples/web-platform/reference.pa > site/reference.html
python -m http.server 8000 --bind 127.0.0.1 -d site
```

Visit `http://127.0.0.1:8000/` or `/report.html` and `/reference.html`.
The report shows eight processed rows and an exact total of `2.75`.

## Run Workshop Studio

```sh
nexpro check --types examples/web-platform/studio.pa
nexpro run examples/web-platform/studio.pa --allow-network --io-root examples/web-platform
```

Open the localhost address printed by NexPro. Fill in the name and use eight
seats to see a validation error. Change it to two seats to see the accepted
response. Load the media catalog and use Play, Pause and Restart. The
registration endpoint demonstrates validation and does not persist the form.

```sh
nexpro compile examples/web-platform/studio.pa -o studio.py
python studio.py --allow-network --io-root examples/web-platform
```

The two-second media fixtures are original generated samples. The audio is a
440 Hz sine wave, and the video is a synthetic color test pattern.

See the [web API reference](../../docs/web-platform.md).
