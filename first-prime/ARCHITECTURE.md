# First prime finder architecture

We have a list of numbers in memory. Go through it in order and return the first prime we find. The code is in Y86-64 assembly.

## What goes in and what comes out

- Start at `main`. The checker puts the address of the first number in `%r8`.
- Read one eight-byte number at a time. The numbers can have up to ten digits.
- If we find a prime, put that number in `%rax` and halt. If we reach `0` first, put `0` in `%rax` and halt.

## What each part does

- **Go through the list.** Read the number at the current address. If it is zero, we are done. Otherwise, check if it is prime. Keep the address and the number while doing the check so we can return the number or add eight bytes to the address and try again.
- **Check one number.** Skip `1` and even numbers greater than `2`. Accept `2` right away. For the other odd numbers, keep the same number and go through the witnesses from the handout that are smaller than it. If one round fails, go back to the list. If all rounds pass, return the number from the list.
- **Run one Miller–Rabin round.** Keep the number and the witness the same. Start the exponent at the number minus one. Use the teacher's C function to decide when to call `modpow`, when to halve the exponent, and when to pass or fail the round.
- **Do the math for the round.** Give `halve` a number and get back half rounded down. Give `modpow` a base, an exponent, and a modulus and get back the remainder of the power divided by the modulus.

## Testing and submission

- Run the code in the Y86 simulator and check the number it returns. Write down how many instructions it takes for the reflection.
- Upload one `.ys` file. Put your name, student number, and the required notes on AI use or project discussions in the comments. Take out the local test setup and data before uploading.
- Write 10–15 lines of reflection. Explain the instruction counts, what takes the most instructions, and what you could be improved. Full performance points need fewer than 150,000 instructions on the heaviest checker test.

[Implementation milestones](MILESTONES.md)

[Course handout and grading rubric](https://lovelace.oulu.fi/tietokonej%C3%A4rjestelm%C3%A4t/tietokonej%C3%A4rjestelm%C3%A4t/tkj-harjoitusty%C3%B6-2025/)
