"""CLI for the Day 5 Track 3 product proofs."""
from __future__ import annotations

import argparse
import json

from . import cartkeep, enginedesk, resortledger


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="t3d5.cli")
    sub = parser.add_subparsers(dest="product", required=True)

    p1 = sub.add_parser("enginedesk")
    p1.add_argument("--data", required=True)
    p1.add_argument("--record", required=True)
    p1.add_argument("--rank", action="store_true", help="treat --record as a JSON list of fleet snapshots")

    p2 = sub.add_parser("resortledger")
    p2.add_argument("--data", required=True)
    p2.add_argument("--booking", required=True)

    p3 = sub.add_parser("cartkeep")
    p3.add_argument("--data", required=True)
    p3.add_argument("--customer", required=True)

    args = parser.parse_args(argv)
    try:
        if args.product == "enginedesk":
            model = enginedesk.EngineDeskModel.from_csv(args.data)
            payload = json.loads(args.record)
            result = model.rank_fleet(payload) if args.rank else model.predict(payload)
        elif args.product == "resortledger":
            result = resortledger.ResortLedgerModel.from_csv(args.data).predict(json.loads(args.booking))
        else:
            result = cartkeep.CartKeepModel.from_csv(args.data).predict(json.loads(args.customer))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0
