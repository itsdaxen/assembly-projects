# Milestones

## 1. Traverse the list

- [x] Start at the address we get from the checker. Read the number there. If it is zero, return zero and stop.
- [x] Check if the number is prime. If yes, return it and stop. If it fails, add eight bytes to the address and go back to read the next number.
- [x] For now, only accept `2` so we can test the loop. Check that `[8, 2, 0]` returns `2` and `[8, 0]` returns `0`.

I already read from an address, check for zero, and add eight to the address in my string-length exercise. Here we also need to keep the address and the number while we check if it is prime. [strlen.ys](../strlen.ys)

## 2. Implement Miller–Rabin

### 2.1 Handle the simple cases

- [x] If the number is `1`, skip it. If it is `2`, accept it. Check the lowest bit for the rest. If even, skip it. If odd, go to the place where the witness checks will start in 2.2.

I already use a mask to pick out bits in the ambient-light exercise. [ambientlight.ys](../ambientlight.ys)

### 2.2 Decide which witnesses apply

- [ ] Keep the same candidate and go through `2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37` in order. If the witness is smaller than the candidate, use it for a round. If it is equal or larger, stop going through the witnesses. For `7`, we use `2, 3, 5`.

Like in the min and max exercise, subtract on a copy so we can compare without losing the original number. [maxmin.ys](../maxmin.ys)

### 2.3 Test the arithmetic helpers

- [ ] Test `halve` and `modpow` on their own first. `halve` divides by two and rounds down. `modpow` gives us the remainder of the witness raised to the exponent and divided by the candidate. Start with small numbers, then check that it works with ten-digit candidates without overflow.

- Use my divide-by-two exercise for `halve`. Use my modular exponentiation exercise to see how I go through the exponent bits and call the helpers. [division_by_two.ys](../division_by_two.ys) · [modular_exponentiation.ys](../modular_exponentiation.ys)
- Look at how I double, add, and find the remainder in these two exercises. In my current `modpow`, I multiply first and take the remainder after. A large square can overflow before we get to the remainder. [efficient_multiplication.ys](../efficient_multiplication.ys) · [efficient_modulo.ys](../efficient_modulo.ys)
- After fixing the arithmetic, try `modpow(2, 9999999966, 9999999967)` again. It should give `1`. My old version gave `0` in the simulator.

### 2.4 Build the opening check of one round

- [ ] Take one candidate and one witness. Start the exponent at the candidate minus one. Get the remainder using `modpow`. If it is anything other than `1`, fail the round. If it is `1`, go to the halving loop. Candidate `9` with witness `2` should fail here.

Follow the first check in the teacher's C function. For the assembly, look at how I call a helper and use its answer, and how I subtract on a copy to compare. [Teacher's C function](https://lovelace.oulu.fi/tietokonej%C3%A4rjestelm%C3%A4t/tietokonej%C3%A4rjestelm%C3%A4t/tkj-harjoitusty%C3%B6-2025/#miller-rabin-algorithm-to-implement) · [modular_exponentiation.ys](../modular_exponentiation.ys) · [maxmin.ys](../maxmin.ys)

### 2.5 Finish the halving loop

- [ ] Check if the exponent is odd. If it is, pass the round. If even, halve it and get a new remainder. Keep the candidate and witness the same.
- [ ] If the remainder is the candidate minus one, pass. If it is `1`, go back to check if the exponent is odd. If it is anything else, fail. With witness `2`, `5` should pass when the remainder is `4`, and `7` should pass when the exponent gets to `3` with remainder `1`.

Follow the loop in the same C function. I already use a mask and a jump to check an exponent bit, and I have a separate exercise for halving a number. [modular_exponentiation.ys](../modular_exponentiation.ys) · [division_by_two.ys](../division_by_two.ys)

### 2.6 Connect the rounds to the list

- [ ] Start the exponent again for each witness. If one round fails, go back to the list and move to the next number. If all the rounds pass, return the number we are checking.

Put together the loop from the string-length exercise and the calls from the modular exponentiation exercise. Before making a call, write down which values we need again when it returns. [strlen.ys](../strlen.ys) · [modular_exponentiation.ys](../modular_exponentiation.ys)

## 3. Test the complete program

- [ ] Try a prime first, a prime after composites, and a list with no primes. Also try just `0`, and two primes with the larger one first. Check the number we get back each time.
- [ ] Write down how many instructions it takes for a small prime, a large prime, a small composite, a large composite, and an even number. Explain the counts.
- [ ] Write the reflection. Before uploading the `.ys` file, take out `.pos 0`, the local test setup and numbers, and any simulator breakpoints.

## From comments to code

First write what each part should do. Then add what goes in, what changes, and what comes back. After that, decide which values go in which registers and what we need to keep after a call. Try it on paper first. When the steps make sense, write the assembly and test it. Change the comments as the code changes.
