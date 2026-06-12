# Advanced Programming — Assignment 2: Interstellar Functional Language Interpreter

An interpreter for a custom functional programming language (IFP) implemented in Java from scratch — no built-in eval engines or reflection allowed.

## Concepts Applied

**Language Interpretation**
- Lexer/tokenizer: parses space-separated tokens by indicator character
- Recursive descent evaluation of a tree-structured expression grammar
- Base-94 encoding/decoding for integers and strings

**Functional Programming Concepts**
- Lambda abstractions and variable binding (`L`, `v` tokens)
- Call-by-name (lazy) evaluation strategy — arguments substituted before evaluation
- Beta-reduction with variable capture avoidance
- Substitution model for function application (`B$`)

**Expression Handling**
- Unary operators: integer negation, boolean negation, string↔integer conversion
- Binary operators: arithmetic, comparison, boolean logic, string manipulation
- Conditional expression with short-circuit branch evaluation (`?`)

**Engineering Constraints**
- Enforced beta-reduction limit (10,000,000 steps) to prevent infinite loops
- Manual recursion management to avoid stack overflow on deep expressions

## Tech
Java | Interpreter Design | Functional Programming | Recursive Evaluation
