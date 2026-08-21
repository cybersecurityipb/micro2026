# Deja Vu

## Author
`Kae`

## Categories
Cryptography

## Description
Kata GPT namain aja Deja Vu
Trust me it's pure math not magic

## Hint
1. It's  AECF.
2. These rounds can give you something.
3. pow(beta, self.l, n2) isn't hard exponential anymore.
4. Give 2 different messages and it will give you 2 linear equation.

## Flag
```text
ITFest26{t0ld_y0u_1t5_ju5t_m4th_[TEAM HASH]}
```

## Attachments
- `chall.py`

## Connection
 ```bash
  nc <host> 5000
```

## Solution
1. We know s = (m + k) * beta^l mod n^2. Because beta is editable, it becomes s = (m + k) * Z mod n^2.
2. Give two shot so it gives us, s1 = (m1 + k) * Z mod n^2 and s2 = (m2 + k) * Z mod n^2.
3. Now solve the equation
   s₁ - s₂
   = {(m₁ × Z) + (k × Z)} - {(m₂ × Z) + (k × Z)}
   = (m₁ - m₂) × Z
5. Now Z is reachable Z = (s₁ - s₂) ÷ (m₁ - m₂) mod n².
6. Find k with
   s₁ = (m₁ + k) × Z
   s₁ ÷ Z = m₁ + k
   k = (s₁ ÷ Z) - m₁ mod n²
7. Solve the flag
   s_flag = (flag + k) × Z
   s_flag ÷ Z = flag + k
   flag = (s_flag ÷ Z) - k mod n²

## Deployment Notes
Keep private:
- `solve.py`
