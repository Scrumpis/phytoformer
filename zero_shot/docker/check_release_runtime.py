"""Check frozen runtime metadata before adding optional analysis/test tools."""

import argparse
import importlib.metadata as metadata
import json
from pathlib import Path


def check_versions(expected, observed):
    failures = []
    for name, wanted in expected.items():
        actual = observed.get(name)
        if actual != wanted:
            failures.append(f"{name}: expected {wanted}, found {actual or 'missing'}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--imports", action="store_true")
    args = parser.parse_args()
    expected = json.loads(args.expected.read_text())["packages"]
    observed = {}
    for name in expected:
        try:
            observed[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            pass
    failures = check_versions(expected, observed)
    if failures:
        raise SystemExit("Runtime mismatch:\n" + "\n".join(failures))
    if args.imports:
        import torch
        import tfrecord
        from enformer_pytorch.finetune import HeadAdapterWrapper
        from tfrecord.torch.dataset import TFRecordDataset
        assert torch.version.cuda == "12.6", torch.version.cuda
    print(f"PASS: {len(expected)} frozen package identities; no weights or network used")


if __name__ == "__main__":
    main()
