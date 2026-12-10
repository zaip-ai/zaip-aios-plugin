"""Off-host encrypted capture, offline inspection and restore of a dedicated Linux Docker engine."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time


CHUNK = 1024 * 1024


def checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


def seal(args):
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        raise ValueError("supply the binary producer after --")
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError("destination already exists")
    with tempfile.TemporaryDirectory(prefix=".recovery-", dir=output.parent) as tmp:
        part = Path(tmp) / "ciphertext"
        with part.open("xb") as target, subprocess.Popen(command, stdout=subprocess.PIPE) as producer:
            try:
                encrypted = subprocess.run(["age", "-R", str(args.recipients), "-e"],
                                           stdin=producer.stdout, stdout=target)
            finally:
                producer.stdout.close()
            if producer.wait() != 0 or encrypted.returncode != 0:
                raise RuntimeError("capture or encryption failed")
            target.flush()
            os.fsync(target.fileno())
        # No-clobber publication on the same filesystem.
        os.link(part, output)
    return {"operation": "sealed", "sha256": checksum(output), "bytes": output.stat().st_size}


def member_path(name):
    path = PurePosixPath(name)
    if (not name or "\\" in name or ":" in name or path.is_absolute()
            or any(part in ("", ".", "..") for part in name.split("/"))
            or path.parts[0] not in {"project", "volumes", "images.tar", "recovery-manifest.json"}):
        raise ValueError("unexpected archive path")
    return path


def read_backup(args, dest=None):
    actual = checksum(args.archive)
    if actual != args.sha256.lower():
        raise ValueError("ciphertext does not match the trusted SHA-256")
    seen, manifest, modes = {}, None, []
    with subprocess.Popen(["age", "-d", "-i", str(args.identity), str(args.archive)], stdout=subprocess.PIPE) as proc:
        try:
            with tarfile.open(fileobj=proc.stdout, mode="r|*") as tar:
                for item in tar:
                    rel = member_path(item.name)
                    if item.name in seen or manifest is not None or not (item.isdir() or item.isfile()):
                        raise ValueError("duplicate, special, or trailing member")
                    if item.name == "recovery-manifest.json":
                        if not item.isfile() or item.size > 48 * CHUNK:
                            raise ValueError("invalid manifest")
                        manifest = json.load(tar.extractfile(item))
                        continue
                    path = dest.joinpath(*rel.parts) if dest else None
                    if path:
                        path.parent.mkdir(parents=True, exist_ok=True)
                    if item.isdir():
                        if path:
                            path.mkdir(exist_ok=True)
                        seen[item.name] = None
                    else:
                        digest = hashlib.sha256()
                        source = tar.extractfile(item)
                        output = path.open("xb") if path else None
                        try:
                            for block in iter(lambda: source.read(CHUNK), b""):
                                digest.update(block)
                                if output:
                                    output.write(block)
                        finally:
                            if output:
                                output.close()
                        seen[item.name] = digest.hexdigest()
                    if path:
                        modes.append((path, item))
            # Consume the final age records and check their authentication.
            while proc.stdout.read(CHUNK):
                pass
        finally:
            proc.stdout.close()
        if proc.wait() != 0:
            raise ValueError("age authentication failed")
    if (not isinstance(manifest, dict) or manifest.get("version") != 1
            or seen != manifest.get("entries") or not (manifest.get("services") or manifest.get("cold_services")) or not seen.get("images.tar")
            or not seen.get("project/compose.json")):
        raise ValueError("backup inventory or payload integrity mismatch")
    if dest:
        for path, item in reversed(modes):
            os.chown(path, item.uid, item.gid)
            os.chmod(path, item.mode & 0o777)
    return manifest


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(required=True, dest="action")
    cap = commands.add_parser("seal")
    cap.add_argument("--recipients", required=True, type=Path)
    cap.add_argument("--output", required=True, type=Path)
    cap.add_argument("command", nargs=argparse.REMAINDER)
    for name in ("verify", "restore"):
        sub = commands.add_parser(name)
        sub.add_argument("--archive", required=True, type=Path)
        sub.add_argument("--identity", required=True, type=Path)
        sub.add_argument("--sha256", required=True)
        if name == "restore":
            sub.add_argument("--engine-id", required=True)
            sub.add_argument("--socket", required=True, type=Path)
            sub.add_argument("--scratch", required=True, type=Path)
            sub.add_argument("--probes", required=True, type=Path)
    args = parser.parse_args()
    start = time.monotonic()
    if args.action == "seal":
        receipt = seal(args)
    elif args.action == "verify":
        m = read_backup(args)
        receipt = dict(operation="authenticated", sha256=args.sha256, captured=m["captured"],
                       entries=len(m["entries"]), services=sorted(m["services"]), cold_services=m.get("cold_services", {}), pair_role=m.get("pair_role"), gaps=m["gaps"], omitted=m["omitted"])
    else:
        from restore import restore
        receipt = restore(args, read_backup)
    receipt["seconds"] = round(time.monotonic() - start, 2)
    print(json.dumps(receipt, sort_keys=True))
    return 2 if receipt.get("operation") == "restore" and not receipt["passed"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, tarfile.TarError) as exc:
        print(f"Recovery failed: {exc}", file=sys.stderr)
        sys.exit(1)

