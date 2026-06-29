import argparse
import json
from datetime import datetime
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Show or update Planning Core settings.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("show", help="Print current Planning settings.")

    set_parser = subparsers.add_parser("set", help="Update a Planning settings group.")
    set_subparsers = set_parser.add_subparsers(dest="group", required=True)
    changelog_parser = set_subparsers.add_parser("changelog", help="Update Changelog settings.")
    changelog_parser.add_argument("--show-address", required=True, choices=["true", "false"])
    changelog_parser.add_argument("--address", default=None)
    changelog_parser.add_argument("--dry-run", action="store_true")

    heading_parser = subparsers.add_parser("changelog-heading", help="Print a Changelog heading from settings.")
    heading_parser.add_argument("--now", default=None, help="ISO datetime used for deterministic output.")
    heading_parser.add_argument("--show-address", choices=["true", "false"], default=None)
    heading_parser.add_argument("--address", default=None)

    args = parser.parse_args()
    path = _settings_path()
    data = _load(path)

    if args.command == "show":
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    if args.command == "set" and args.group == "changelog":
        return _set_changelog(path, data, args)
    if args.command == "changelog-heading":
        print(_changelog_heading(data, args))
        return 0
    raise SystemExit(f"Unsupported command: {args.command}")


def _set_changelog(path, data, args):
    changelog = data.setdefault("changelog", {})
    changelog.setdefault("timeFormat", "YYYY-MM-DD HH:mm:ss")

    show_address = args.show_address == "true"
    address = args.address if args.address is not None else changelog.get("address", "")
    if show_address and not address:
        raise SystemExit("--address is required when --show-address true.")
    if not show_address:
        address = ""

    changelog["showAddress"] = show_address
    changelog["address"] = address

    output = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.dry_run:
        print(output, end="")
        return 0

    path.write_text(output, encoding="utf-8")
    print(f"Updated {path.relative_to(Path(__file__).resolve().parents[1]).as_posix()}.")
    return 0


def _changelog_heading(data, args):
    changelog = data.get("changelog", {})
    dt = datetime.fromisoformat(args.now) if args.now else datetime.now()
    heading = f"## {dt.strftime('%Y-%m-%d %H:%M:%S')}"

    if args.show_address is None:
        show_address = bool(changelog.get("showAddress", False))
    else:
        show_address = args.show_address == "true"
    address = args.address if args.address is not None else changelog.get("address", "")
    if show_address:
        if not address:
            raise SystemExit("--address is required when address display is enabled.")
        heading = f"{heading} {address}"
    return heading


def _settings_path():
    return Path(__file__).resolve().parent / "Settings.json"


def _load(path):
    if not path.is_file():
        return {
            "schemaVersion": "1.0",
            "changelog": {
                "timeFormat": "YYYY-MM-DD HH:mm:ss",
                "showAddress": False,
                "address": "",
            },
        }
    return json.loads(path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    raise SystemExit(main())
