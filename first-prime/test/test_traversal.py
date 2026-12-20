#!/usr/bin/env python3
"""Run the traversal and simple primality tests with the course's yas and yis tools."""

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
WITNESS_PATH = 2
SIMPLE_CASES = (
    (1, 0),
    (2, 1),
    (4, 0),
    (9_999_999_998, 0),
    (3, WITNESS_PATH),
    (9_999_999_967, WITNESS_PATH),
)


def run_case(yas, yis, source, image, expected_registers):
    source.write_text(image)
    subprocess.run([yas, source], check=True, timeout=10)
    run = subprocess.run(
        [yis, source.with_suffix(".yo"), "1000"], check=True, text=True, capture_output=True, timeout=10
    )
    if "Status 'HLT'" not in run.stdout:
        raise RuntimeError(f"{source.stem} did not halt normally\n{run.stdout}{run.stderr}")

    # yis only prints registers whose values changed from zero.
    registers = {
        name: int(value, 16)
        for name, value in re.findall(r"^%(\w+):\s+0x[0-9a-f]+\s+0x([0-9a-f]+)", run.stdout, re.M)
    }
    for name, value in expected_registers.items():
        actual = registers.get(name, 0)
        if actual != value:
            raise RuntimeError(f"{source.stem} expected %{name}={value:#x}, got {actual:#x}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool-dir", type=Path, help="directory with yas and yis if they are outside PATH")
    args = parser.parse_args()
    yas = str(args.tool_dir.resolve() / "yas") if args.tool_dir else "yas"
    yis = str(args.tool_dir.resolve() / "yis") if args.tool_dir else "yis"
    program = (Path(__file__).resolve().parents[1] / "first_prime.ys").read_text()
    witness_entry = "\ncheck_witnesses:\n"
    if program.count(witness_entry) != 1:
        raise RuntimeError("Expected one check_witnesses label for the simple-case tests")
    # Return a marker at the witness entry in the test image, leaving %rdi intact.
    simple_program = program.replace(witness_entry, f"{witness_entry}irmovq ${WITNESS_PATH}, %rax\nret\n")

    with tempfile.TemporaryDirectory() as work_dir:
        for index, (numbers, expected) in enumerate(CASES):
            address = (0x1900, 0x1B00)[index % 2]
            data = "".join(f"    .quad {number}\n" for number in numbers)
            source = Path(work_dir) / f"traversal_{index}.ys"
            image = f".pos 0\n    irmovq ${address:#x}, %r8\n{program}\n.pos {address:#x}\n{data}"
            expected_registers = {"rax": expected, "rsp": STACK_TOP, "r12": address + 8 * numbers.index(expected)}
            run_case(yas, yis, source, image, expected_registers)
            print(f"{list(numbers)} -> {expected}, stack and list pointer OK")

        for number, expected in SIMPLE_CASES:
            setup = (
                f"    irmovq ${STACK_TOP:#x}, %rsp\n"
                "    irmovq $0x1234, %r12\n"
                "    irmovq $0x5678, %r13\n"
                f"    irmovq ${number}, %rdi\n"
                "    call check_prime\n"
                "    halt\n"
            )
            expected_registers = {"rax": expected, "rsp": STACK_TOP, "r12": 0x1234, "r13": 0x5678}
            if expected == WITNESS_PATH:
                expected_registers["rdi"] = number
            source = Path(work_dir) / f"check_prime_{number}.ys"
            run_case(yas, yis, source, setup + simple_program, expected_registers)
            outcome = "witness path with original candidate" if expected == WITNESS_PATH else str(expected)
            print(f"check_prime({number}) -> {outcome}")

    print(f"Passed all {len(CASES)} traversal tests and {len(SIMPLE_CASES)} simple-case tests.")


if __name__ == "__main__":
    main()
