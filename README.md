# FiveM DevToolkit

A small, beginner-friendly command-line helper for inspecting FiveM resource folders.
It checks resource manifests, declared files, common manifest mistakes, and basic Lua
quality issues. It is designed as a helpful first-pass checker, not as a replacement
for the FiveM runtime or a full Lua parser.

## Features

- Finds FiveM resources in a folder.
- Checks for a missing `fxmanifest.lua` or legacy `__resource.lua`.
- Checks files listed in common manifest directives (`client_script`, `server_script`,
  `shared_script`, `files`, and their plural forms).
- Warns about common manifest issues, such as a missing `fx_version` or `game`.
- Reports simple Lua hygiene warnings (trailing whitespace and very long lines).
- Supports text and JSON reports.
- Does not modify your files.

## Requirements

- Python 3.10 or newer
- No third-party packages required

## Run

From the project folder:

```bash
python -m fivem_devtoolkit scan "PATH_TO_YOUR_FIVEM_RESOURCES"
```

Example on Windows:

```powershell
python -m fivem_devtoolkit scan "C:\FXServer\server-data\resources"
```

JSON report:

```bash
python -m fivem_devtoolkit scan "./resources" --format json
```

Save a report:

```bash
python -m fivem_devtoolkit scan "./resources" --output report.txt
```

## What the checks mean

- **ERROR**: a likely broken or missing resource file.
- **WARNING**: a possible configuration or maintainability issue.
- **INFO**: useful discovery information.

Some manifest expressions are dynamic Lua. The checker intentionally avoids pretending
it can resolve every possible Lua expression. A warning may need manual review.

## Project structure

```text
src/fivem_devtoolkit/   application code
tests/                  automated tests
examples/               sample FiveM resource
```

## Contributing

Issues and pull requests are welcome. Please include:
1. A short description of the problem.
2. The resource layout or a minimal example.
3. The command you ran and the relevant output.

## License

MIT. See [LICENSE](LICENSE).
