# AU Business-Density Atlas by Postcode

Open `index.html` directly in a browser. It is a single, self-contained page with inline CSS, JavaScript, SVG and snapshot data. No build step, network requests, external libraries or tracking are used. `data.json` is the structured snapshot rendered by the page; an identical inline copy supports opening the page through `file://` without fetching JSON.

The supplied NSW response is catalogue metadata and the Victorian response is a portal homepage. Neither contains postcode business counts. The atlas therefore shows missing observations, not invented counts or rankings. The map is explicitly schematic, not postcode geography. Supplied input files are unchanged.

Run `python3 verify.py` for data parity, manifest/hash, offline-resource and JavaScript syntax checks. These passed. `python3 verify.py --browser` additionally tests lookup, leading zeroes, validation, state selection, keyboard map selection and view switching in local Chrome. Browser checks were attempted here but could not run: Chrome exited during startup with `setsockopt: Operation not permitted`. Visual rendering and browser interactions remain UNRUN.

`candidate.json` contains the SHA-256 of `index.html` and operational commands. `deploy_cmd` is an optional local preview server, not a public deployment. No deployment was performed. `probe_cmd` validates the local artifacts.

This repository has no existing HEAD. `git add` and `git commit` were attempted but `.git/index.lock` could not be created because `.git` is read-only. Therefore `commit` and `restore_cmd` are null: there is no genuine revision to name or restore. All deliverables are present as working-tree files.
