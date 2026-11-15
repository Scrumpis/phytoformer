"""Verify distributed files without loading models or interpreting scientific data."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
import urllib.parse
import urllib.request


def load_manifest(path):
    manifest = json.loads(Path(path).read_text())
    if manifest.get("schema_version") != 1:
        raise ValueError("Unsupported artifact manifest schema")
    seen = set()
    for row in manifest["artifacts"]:
        name = row["destination"]
        parts = PurePosixPath(name)
        if (parts.is_absolute() or ".." in parts.parts or "\\" in name
                or not parts.parts or name in seen):
            raise ValueError(f"Unsafe or duplicate destination: {name}")
        seen.add(name)
        checksum = row.get("sha256")
        if checksum is not None and (
                len(checksum) != 64 or any(c not in "0123456789abcdef" for c in checksum)):
            raise ValueError(f"Invalid SHA-256: {name}")
        size = row.get("bytes")
        if size is not None and (not isinstance(size, int) or isinstance(size, bool) or size < 0):
            raise ValueError(f"Invalid byte count: {name}")
    return manifest


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(manifest, root, group=None):
    root = Path(root).resolve()
    results = []
    rows = [r for r in manifest["artifacts"] if group is None or group in r["roles"]]
    if not rows:
        raise ValueError(f"No artifacts selected for group {group!r}")
    for row in rows:
        path = root / row["destination"]
        result = {"destination": row["destination"]}
        # Never follow a release input to a file outside the selected data root.
        if not path.resolve().is_relative_to(root):
            result["status"] = "OUTSIDE_ROOT"
        elif row.get("sha256") is None or row.get("bytes") is None:
            result["status"] = "UNRESOLVED_IDENTITY"
        elif not path.is_file():
            result["status"] = "MISSING"
        elif path.stat().st_size != row["bytes"]:
            result["status"] = "SIZE_MISMATCH"
        elif digest(path) != row["sha256"]:
            result["status"] = "HASH_MISMATCH"
        else:
            result["status"] = "PASS"
        results.append(result)
    return results


def download(manifest, root, group=None):
    """Fetch reviewed HTTPS file URLs into the manifest layout; never extract archives."""
    rows = [r for r in manifest["artifacts"] if group is None or group in r["roles"]]
    if not rows:
        raise ValueError(f"No artifacts selected for group {group!r}")
    # Check every selected URL/identity before making any request or directory.
    for row in rows:
        parsed = urllib.parse.urlsplit(row.get("download_url") or "")
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
                or row.get("sha256") is None or row.get("bytes") is None):
            raise ValueError(f"Verified HTTPS download/identity unavailable: {row['destination']}")
    root = Path(root).resolve()
    selected = {"artifacts": rows}
    for row in rows:
        path = root / row["destination"]
        if not path.resolve().is_relative_to(root):
            raise ValueError(f"Destination escapes root: {row['destination']}")
        if path.exists():
            existing = verify({"artifacts": [row]}, root)[0]
            if existing["status"] != "PASS":
                raise ValueError(f"Refusing to overwrite existing file: {row['destination']}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".phytoformer-", delete=False) as out:
                temporary = Path(out.name)
                with urllib.request.urlopen(row["download_url"], timeout=60) as response:
                    if urllib.parse.urlsplit(response.geturl()).scheme != "https":
                        raise ValueError("Download redirected away from HTTPS")
                    size = 0
                    for chunk in iter(lambda: response.read(1024 * 1024), b""):
                        size += len(chunk)
                        if size > row["bytes"]:
                            raise ValueError(f"Download exceeds recorded size: {row['destination']}")
                        out.write(chunk)
            if temporary.stat().st_size != row["bytes"] or digest(temporary) != row["sha256"]:
                raise ValueError(f"Downloaded bytes fail identity check: {row['destination']}")
            # Atomic no-overwrite publication of a fully verified temporary file.
            os.link(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return verify(selected, root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1]
                        / "reproducibility/manifests/data_release.json")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--group", help="Select a role: inference, retraining, manuscript, historical")
    parser.add_argument("--download", action="store_true",
                        help="Download reviewed HTTPS URLs and verify; unresolved URLs fail before network I/O")
    parser.add_argument("--validate-manifest", action="store_true",
                        help="Validate schema only; does not certify file availability")
    args = parser.parse_args()
    try:
        manifest = load_manifest(args.manifest)
        if args.validate_manifest:
            print(f"PASS: manifest schema ({len(manifest['artifacts'])} artifacts); bytes not checked")
            return
        if args.root is None:
            parser.error("--root is required unless --validate-manifest is selected")
        results = (download if args.download else verify)(manifest, args.root, args.group)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, f"Artifact verification failed: {exc}\n")
    print(json.dumps(results, indent=2))
    if any(r["status"] != "PASS" for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
