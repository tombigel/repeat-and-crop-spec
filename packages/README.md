# Project packages (§4)

Each `.repeatcrop` here is a ZIP built with Python's `zipfile` (and, for the broken ones, a few bytes patched afterwards). `cases.json` lists them: `ok: true` means a reader opens it, gets the project in `project.json` (the same as `007-warnings`' but with one artwork, `a1`, at `artwork/card.png`), and reads `a1`'s bytes from the archive with the SHA-256 in `artworkSha256`; `ok: false` means the reader refuses the whole package, for the reason in `why`, which follows a rule in §4 *Project packages* step 2.
