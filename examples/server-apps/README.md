<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# NexPro server application examples

Use NexPro 12.3 or later. Run from the repository root unless stated otherwise.

| Example | What to try |
| --- | --- |
| [Basics Lab](basics.pa) | Typed bindings, callbacks and numeric operations |
| [Report](report.pa) | Transform JSON input into an escaped HTML table |
| [Image Link Extractor](extract-links.pa) | Print image source attributes from HTML input |
| [PDF Download](pdf-download.pa) and [Downloader](download.pa) | Serve the bundled handout and copy it over loopback |
| [Public Health Survey](survey.pa) | Submit fictional contact data and inspect validation feedback |
| [Admin Login and Signup](admin.pa) | Create a member, sign in, check the admin role and sign out |
| [Uploader](upload.pa) | Submit one small binary or text file and inspect its metadata |
| [Image Resizer](resize.pa) | Resize a local image using the optional vision adapter |
| [Fixture and Stub test](tests/test_double.pa) | Run a fixture and verify calls to a test double |

## Data and test examples

```sh
nexpro run examples/server-apps/basics.pa
printf '[{"name":"Order A","total":8}]\n' | nexpro run examples/server-apps/report.pa
printf '<img src="example.png">\n' | nexpro run examples/server-apps/extract-links.pa
(cd examples/server-apps && nexpro test)
```

## File and web examples

Create a working directory with `mkdir data`. Copy
[handout.pdf](handout.pdf) into it, and use a fresh directory when
repeating an exclusive file write.

```sh
cp examples/server-apps/handout.pdf data/handout.pdf
nexpro run examples/server-apps/pdf-download.pa --allow-network --io-root data
```

For the PDF demo, open `/handout` on the printed loopback address. In a
second shell, run the downloader with that address and a new output path.

```sh
nexpro run examples/server-apps/download.pa --allow-network --io-root data -- http://127.0.0.1:PORT/handout copy.pdf
nexpro run examples/server-apps/survey.pa --allow-network
nexpro run examples/server-apps/upload.pa --allow-network --io-root data
```

To resize an image, install the `vision` extra, place `input.png` in `data`
and run `nexpro run examples/server-apps/resize.pa --io-root data --allow-python -- input.png output.png`.

For Admin Login, use a private working directory and create
`admin-password.txt` with a test password of at least 12 characters.
Start `nexpro run examples/server-apps/admin.pa --allow-network --io-root data`
and open the printed loopback address. The initial admin email is
`admin@example.test`. Remove the bootstrap file after the account database
is created. Signup creates member accounts. The admin page has a CSRF-protected
sign-out form. The examples are local course exercises and sessions are in memory.

To try compiled mode, run `nexpro compile SOURCE.pa -o program.py` and use
`python program.py` with the same runtime flags and program arguments.
See the [API reference](../../docs/server-apps.md).
