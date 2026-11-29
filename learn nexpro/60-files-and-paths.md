# 60. Files, paths, and directories

[Course index](README.md)

## Definition and syntax

The `std/file` module reads and writes UTF-8 text using handles. `std/path` combines paths, creates directories, lists entries, and checks whether a path exists.

## Use and limits

Create a data directory and run the example with `nexpro run --io-root data` followed by the path to the .pa file. Paths are relative to that directory. Read-line returns an empty string for a blank line and null at EOF.

## Runnable example

[Open the example .pa file](examples/60-files-and-paths.pa).

```nexpro
import "std/file" as files
import "std/path" as paths
paths.mkdir("reports")
name = paths.join("reports", "sample.txt")
out = files.open(name, "w")
try
    files.write(out, "NexPro report")
finally
    files.close(out)
end
report = files.open(name)
try
    say files.read(report)
finally
    files.close(report)
end
```

**Expected output**

```text
NexPro report
```

## Exercise

Change the report text and run the example again.

<details>
<summary>Show the answer</summary>

The printed result and the saved text both change.

</details>
