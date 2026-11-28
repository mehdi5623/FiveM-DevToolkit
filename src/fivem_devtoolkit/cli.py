from __future__ import annotations

import argparse
import json
from pathlib import Path
from .scanner import scan_folder


def render_text(report: dict) -> str:
    lines = [
        "FiveM DevToolkit scan report",
        f"Folder: {report['root']}",
        f"Resources scanned: {report['resources_scanned']}",
        "Totals: " + ", ".join(f"{key}={value}" for key, value in report["totals"].items()),
        "",
    ]
    if not report["results"]:
        lines.append("No FiveM resources found. Check that the folder contains resource manifests.")
    for result in report["results"]:
        lines.append(f"[RESOURCE] {result['resource']}")
        if not result["findings"]:
            lines.append("  OK - no issues detected by the basic checks.")
        for item in result["findings"]:
            lines.append(f"  [{item['severity']}] {item['code']}: {item['message']}")
            lines.append(f"    File: {item['path']}")
        lines.append("")
    lines.append("Note: This is a basic static checker. Review findings manually.")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="fivem-devtoolkit", description="Inspect FiveM resource folders.")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="Scan a folder containing FiveM resources.")
    scan.add_argument("folder", help="Path to a resource folder or resources directory.")
    scan.add_argument("--format", choices=("text", "json"), default="text")
    scan.add_argument("--output", help="Write the report to a file instead of the terminal.")
    args = parser.parse_args(argv)

    try:
        report = scan_folder(args.folder)
    except ValueError as exc:
        parser.error(str(exc))

    output = json.dumps(report, indent=2) if args.format == "json" else render_text(report)
    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
        print(f"Report saved to: {Path(args.output).resolve()}")
    else:
        print(output)

    return 1 if report["totals"]["ERROR"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
