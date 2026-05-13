"""
add_weights.py
==============
Converts unweighted SNAP-format road network graphs to weighted graphs.

Supported weight strategies
----------------------------
  random      – uniform random float in [low, high]
  degree      – w(u,v) = 1 / (deg(u) + deg(v))   (inverse-degree, closer nodes are "cheaper")
  hop         – all edges get weight 1 (useful as a baseline)
  gaussian    – random draw from N(mu, sigma), clipped to [1, ∞)

Usage
-----
  python add_weights.py --input roadNet-TX.txt --output roadNet-TX-weighted.txt
  python add_weights.py --input roadNet-TX.txt --strategy degree
  python add_weights.py --input roadNet-TX.txt --strategy random --low 1 --high 100
  python add_weights.py --input roadNet-TX.txt --strategy gaussian --mu 50 --sigma 15

  # Process all three files at once
  python add_weights.py --input roadNet-TX.txt roadNet-PA.txt roadNet-CA.txt --strategy random
"""

import argparse
import os
import random
import math
from collections import defaultdict


# ── Weight generators ──────────────────────────────────────────────────────────

def weight_random(u, v, degree, low, high, **_):
    return random.uniform(low, high)

def weight_degree(u, v, degree, **_):
    total = degree[u] + degree[v]
    return 1.0 / total if total > 0 else 1.0

def weight_hop(u, v, **_):
    return 1

def weight_gaussian(u, v, mu, sigma, **_):
    w = random.gauss(mu, sigma)
    return max(1.0, w)          # clamp so weights stay positive


STRATEGIES = {
    "random":   weight_random,
    "degree":   weight_degree,
    "hop":      weight_hop,
    "gaussian": weight_gaussian,
}


# ── Core logic ─────────────────────────────────────────────────────────────────

def compute_degrees(edges):
    """Return a degree dict (undirected: both endpoints counted)."""
    degree = defaultdict(int)
    for u, v in edges:
        degree[u] += 1
        degree[v] += 1
    return degree


def process_file(input_path, output_path, strategy_fn, strategy_kwargs, seed=None):
    if seed is not None:
        random.seed(seed)

    print(f"Reading  {input_path} …")

    header_lines = []
    edges = []

    with open(input_path, "r") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.startswith("#"):
                header_lines.append(line)
            else:
                parts = line.split()
                if len(parts) >= 2:
                    edges.append((int(parts[0]), int(parts[1])))

    print(f"  {len(edges):,} edges loaded")

    # Build degree map (needed for the 'degree' strategy; cheap for others)
    degree = compute_degrees(edges)

    print(f"Writing  {output_path} …")
    with open(output_path, "w") as out:
        # Preserve original header comments, add a note about weights
        for h in header_lines:
            out.write(h + "\n")
        out.write("# Weighted: FromNodeId\tToNodeId\tWeight\n")

        for u, v in edges:
            w = strategy_fn(u=u, v=v, degree=degree, **strategy_kwargs)
            out.write(f"{u}\t{v}\t{w:.6f}\n")

    print(f"  Done → {output_path}\n")


# ── CLI ────────────────────────────────────────────────────────────────────────

def build_parser():
    p = argparse.ArgumentParser(
        description="Add weights to unweighted SNAP road-network graphs.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument(
        "--input", "-i", nargs="+", required=True,
        metavar="FILE",
        help="One or more input .txt graph files.",
    )
    p.add_argument(
        "--output", "-o", nargs="*", default=None,
        metavar="FILE",
        help=(
            "Output file path(s). If omitted, the script appends '-weighted' "
            "before the extension of each input file."
        ),
    )
    p.add_argument(
        "--strategy", "-s",
        choices=list(STRATEGIES.keys()), default="random",
        help="Weight-generation strategy (default: random).",
    )
    p.add_argument("--low",   type=float, default=1.0,  help="[random] lower bound (default 1).")
    p.add_argument("--high",  type=float, default=100.0, help="[random] upper bound (default 100).")
    p.add_argument("--mu",    type=float, default=50.0, help="[gaussian] mean (default 50).")
    p.add_argument("--sigma", type=float, default=15.0, help="[gaussian] std dev (default 15).")
    p.add_argument(
        "--seed", type=int, default=None,
        help="Random seed for reproducibility (default: none).",
    )
    return p


def default_output(input_path):
    base, ext = os.path.splitext(input_path)
    return base + "-weighted" + (ext or ".txt")


def main():
    args = build_parser().parse_args()

    inputs = args.input
    outputs = args.output or []

    # Pad / generate output paths
    while len(outputs) < len(inputs):
        outputs.append(default_output(inputs[len(outputs)]))

    strategy_fn = STRATEGIES[args.strategy]
    strategy_kwargs = dict(
        low=args.low, high=args.high,
        mu=args.mu,   sigma=args.sigma,
    )

    print(f"Strategy : {args.strategy}")
    if args.strategy == "random":
        print(f"  range  : [{args.low}, {args.high}]")
    elif args.strategy == "gaussian":
        print(f"  N({args.mu}, {args.sigma}²), clipped to [1, ∞)")
    print()

    for inp, out in zip(inputs, outputs):
        process_file(inp, out, strategy_fn, strategy_kwargs, seed=args.seed)

    print("All done.")


if __name__ == "__main__":
    main()
