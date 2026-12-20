#!/usr/bin/env python3
"""Run the milestone 1 traversal tests with the course's yas and yis tools."""

import argparse
import re
import subprocess
import tempfile
from pathlib import Path


CASES = (
    ((0,), 0),
    ((8, 0), 0),
    ((8, 2, 0), 2),
    ((2, 8, 0), 2),
    ((8, 0, 2), 0),
    ((1, 4, 6, 2, 0), 2),
)
STACK_TOP = 0x800


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool-dir", type=Path, help="directory with yas and yis if they are outside PATH")
    args = parser.parse_args()
    yas = str(args.tool_dir.resolve() / "yas") if args.tool_dir else "yas"
    yis = str(args.tool_dir.resolve() / "yis") if args.tool_dir else "yis"
    program = (Path(__file__).resolve().parents[1] / "first_prime.ys").read_text()

    with tempfile.TemporaryDirectory() as work_dir:
        for index, (numbers, expected) in enumerate(CASES):
            address = (0x1900, 0x1B00)[index % 2]
            data = "".join(f"    .quad {number}\n" for number in numbers)
            source = Path(work_dir) / f"traversal_{index}.ys"
            source.write_text(f".pos 0\n    irmovq ${address:#x}, %r8\n{program}\n.pos {address:#x}\n{data}")
            subprocess.run([yas, source], check=True, timeout=10)
            run = subprocess.run(
                [yis, source.with_suffix(".yo"), "1000"], check=True, text=True, capture_output=True, timeout=10
            )
            if "Status 'HLT'" not in run.stdout:
                raise RuntimeError(f"{numbers} did not halt normally\n{run.stdout}{run.stderr}")

            # yis only prints registers whose values changed from zero.
            registers = {
                name: int(value, 16)
                for name, value in re.findall(r"^%(\w+):\s+0x[0-9a-f]+\s+0x([0-9a-f]+)", run.stdout, re.M)
            }
            expected_registers = {"rax": expected, "rsp": STACK_TOP, "r12": address + 8 * numbers.index(expected)}
            for name, value in expected_registers.items():
                actual = registers.get(name, 0)
                if actual != value:
                    raise RuntimeError(f"{numbers} expected %{name}={value:#x}, got {actual:#x}")
            print(f"{list(numbers)} -> {expected}, stack and list pointer OK")

    print(f"Passed all {len(CASES)} traversal tests.")


if __name__ == "__main__":
    main()
