from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re

MANIFEST_FILES = {
    "client_script", "client_scripts",
    "server_script", "server_scripts",
    "shared_script", "shared_scripts",
    "file", "files",
}
DIRECTIVE_RE = re.compile(
    r"""^\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(?\s*(['"])(.*?)\2""",
    re.MULTILINE,
)
QUOTED_RE = re.compile(r"""['"]([^'"]+)['"]""")

@dataclass
class Finding:
    severity: str
    code: str
    message: str
    path: str

    def to_dict(self):
        return asdict(self)


def _manifest_entries(manifest_text: str):
    entries = []
    for line in manifest_text.splitlines():
        match = DIRECTIVE_RE.match(line)
        if not match:
            continue
        directive = match.group(1).lower()
        if directive not in MANIFEST_FILES:
            continue
        # Capture all quoted paths on the line, supporting simple Lua tables.
        values = QUOTED_RE.findall(line)
        entries.extend(values)
    return entries


def _safe_resource_path(resource: Path, entry: str) -> Path | None:
    # Ignore glob patterns and dynamic Lua expressions; these need runtime-aware parsing.
    if any(token in entry for token in ("*", "?", "${", "..")):
        return None
    candidate = (resource / entry).resolve()
    try:
        candidate.relative_to(resource.resolve())
    except ValueError:
        return None
    return candidate


def scan_resource(resource: Path) -> list[Finding]:
    findings: list[Finding] = []
    manifest = resource / "fxmanifest.lua"
    legacy = resource / "__resource.lua"

    if not manifest.exists():
        if legacy.exists():
            findings.append(Finding(
                "WARNING", "LEGACY_MANIFEST",
                "Found __resource.lua. Consider migrating to fxmanifest.lua.",
                str(legacy),
            ))
            manifest = legacy
        else:
            findings.append(Finding(
                "ERROR", "MISSING_MANIFEST",
                "No fxmanifest.lua or __resource.lua found in this resource folder.",
                str(resource),
            ))
            return findings

    try:
        text = manifest.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        findings.append(Finding("ERROR", "MANIFEST_READ", f"Could not read manifest: {exc}", str(manifest)))
        return findings

    lowered = text.lower()
    if "fx_version" not in lowered and manifest.name == "fxmanifest.lua":
        findings.append(Finding("WARNING", "NO_FX_VERSION", "Manifest does not declare fx_version.", str(manifest)))
    if "game" not in lowered and manifest.name == "fxmanifest.lua":
        findings.append(Finding("WARNING", "NO_GAME", "Manifest does not declare game (usually 'gta5').", str(manifest)))

    for entry in _manifest_entries(text):
        candidate = _safe_resource_path(resource, entry)
        if candidate is None:
            continue
        if not candidate.exists():
            findings.append(Finding(
                "ERROR", "DECLARED_FILE_MISSING",
                f"Manifest references a file that was not found: {entry}",
                str(manifest),
            ))

    for lua_file in resource.rglob("*.lua"):
        if any(part.lower() in {".git", "node_modules"} for part in lua_file.parts):
            continue
        try:
            lines = lua_file.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, start=1):
            if line.rstrip(" \t") != line:
                findings.append(Finding(
                    "INFO", "TRAILING_WHITESPACE",
                    f"Trailing whitespace on line {number}.",
                    str(lua_file),
                ))
            if len(line) > 160:
                findings.append(Finding(
                    "INFO", "LONG_LINE",
                    f"Line {number} is longer than 160 characters.",
                    str(lua_file),
                ))

    return findings


def scan_folder(folder: str | Path) -> dict:
    root = Path(folder).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Folder does not exist or is not a directory: {root}")

    resources = []
    # A folder containing a manifest is itself a resource.
    if (root / "fxmanifest.lua").exists() or (root / "__resource.lua").exists():
        resources = [root]
    else:
        for manifest in sorted(root.rglob("fxmanifest.lua")):
            if any(part.lower() in {".git", "node_modules"} for part in manifest.parts):
                continue
            resources.append(manifest.parent)
        for manifest in sorted(root.rglob("__resource.lua")):
            if any(part.lower() in {".git", "node_modules"} for part in manifest.parts):
                continue
            if manifest.parent not in resources:
                resources.append(manifest.parent)

    results = []
    for resource in resources:
        findings = scan_resource(resource)
        results.append({
            "resource": str(resource),
            "findings": [item.to_dict() for item in findings],
        })

    totals = {"ERROR": 0, "WARNING": 0, "INFO": 0}
    for result in results:
        for finding in result["findings"]:
            totals[finding["severity"]] += 1

    return {
        "root": str(root),
        "resources_scanned": len(results),
        "totals": totals,
        "results": results,
    }
