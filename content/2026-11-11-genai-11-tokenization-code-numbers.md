Title: GenAI-11: Tokenization of Code and Numbers: Why Models Stumble on Maths and Indentation
Date: 2026-11-11
Category: Generative AI
Tags: GenAISeries, Tokenization, Code, Numbers, Arithmetic, LLM
Slug: genai-11-tokenization-code-numbers
Cover: image/2026-11-11-genai-11-tokenization-code-numbers/1797782312738-opt.jpg

![1797782312738](image/2026-11-11-genai-11-tokenization-code-numbers/1797782312738-opt.jpg)

GenAI Series, Part 11: tokenizers were designed mainly for natural language, and two kinds of content break their assumptions. This article explains how numbers and source code are tokenized, why it affects maths and programming ability, and what practitioners can do about it.

Most of the ideas in this series assume text made of words. Numbers and code behave differently. Numbers need a consistent structure so a model can reason about place value and carrying. Code depends on exact whitespace, symbols and long identifiers. Default subword tokenization handles both awkwardly, which affects how many tokens they cost and how well a model can work with them.

## Part One: Numbers

### The Core Problem: Inconsistent Splits

Plain Byte Pair Encoding merges digit strings by frequency. Common numbers, such as recent years or round figures, become single tokens, while less common numbers are split into arbitrary chunks.

| Number | Possible split |
|--------|----------------|
| 2024 | 2024 |
| 1000 | 1000 |
| 7391 | 73 / 91 |
| 1001 | 100 / 1 |

Similar numbers end up with completely different token shapes. The model effectively has to learn arithmetic separately for each irregular chunk, which is one reason early language models were poor at maths.

### Four Strategies

**Free merging**
Digit runs are kept together and merged by frequency. Simple, but inconsistent.

**Single digits**
Every digit is its own token, so 12345 becomes 1, 2, 3, 4 and 5. This is perfectly consistent and makes place value clear, but numbers cost more tokens.

**Up to three digits, left to right**
Digits are grouped in chunks of up to three, starting from the left. 1234567 becomes 123, 456 and 7. Sequences are shorter and chunk sizes are consistent, but the groups do not line up with place value.

**Up to three digits, right to left**
Digits are grouped starting from the right, the way thousands separators work. 1234567 becomes 1, 234 and 567. Each chunk is a real thousands group.

### Why Alignment Matters

Consider the sum 12345 + 678 = 13023.

With left-to-right chunking, 12345 becomes 123 and 45, while 678 stays whole. The chunk 678 sits under 123 in the model's view, even though it belongs under 345. The model has to mentally shift every number before it can add.

With right-to-left chunking, 12345 becomes 12 and 345, and 678 lines up under 345. The units align: 345 + 678 = 1023, carry one, and 12 + 1 = 13, giving 13 and 023.

A 2024 study found that frontier models performed arithmetic noticeably better when numbers were grouped right to left. Users can encourage this grouping simply by writing thousands separators. "1,234,567" splits into 1, 234 and 567, which lines up with place value.

### The Direction Problem

When people add numbers, they start with the rightmost digit and carry to the left. A language model writes its answer from left to right, so it must produce the first digit of the result before working out the carries from the last digits.

**Reversed output**
A 2023 study trained small models to write answers backwards, and accuracy improved sharply.

**Position-aware digits**
A 2024 study gave each digit an extra signal for its position inside its number. Models trained on additions of about 20 digits generalised to around 100 digits.

### The 9.11 versus 9.9 Puzzle

Asked which is larger, 9.11 or 9.9, many models answered 9.11. The tokens show why.

| Number | Tokens |
|--------|--------|
| 9.11 | 9 / . / 11 |
| 9.9 | 9 / . / 9 |

After "9.", the model compares 11 with 9 as whole tokens and picks 11. Software version numbers, where version 9.11 really does come after 9.9, make the confusion worse. Tokenization is not the only cause, but it sets the trap. Writing both numbers with the same number of decimal places, 9.90 and 9.11, removes it.

### Numbers Have No Built-In Size

A token ID for "456" carries no notion of magnitude. The model must learn from data that 456 is larger than 455 and close to 460. Research suggests that models end up representing numbers in wave-like patterns inside their vectors, but this sense of number is learned and imperfect.

### Messy Formats

| Format | Challenge |
|--------|-----------|
| 1,234,567 and 1.234.567 | Commas and full stops swap roles between regions |
| 12,34,567 | Some regions group digits in twos above the thousands |
| 3.14e-5 | Scientific notation splits into many pieces |
| −42 | The sign may attach to the number or to a space |
| $1,299.00 | Currency symbols and decimals add pieces |
| 2026-11-11 | Dates split into parts and dashes |
| 0.000001 | Long runs of zeros cost many tokens |

Normalising number formats before they reach a model prevents many errors, especially in financial data.

### The Practical Answer: Tools

For anything where numbers matter, such as finance, science or engineering, a model's mental arithmetic should not be trusted. The reliable pattern is for the model to plan the calculation and for code, a calculator or a database query to compute it.

## Part Two: Code

### Whitespace and Indentation

Some programming languages use indentation as part of their meaning. Early tokenizers had few tokens for long runs of spaces, so every indented line cost several tokens just for its spaces. An early code-generation model fixed this by adding tokens for whitespace runs of different lengths, and reported about 30 per cent fewer tokens for code. Modern tokenizers include many such whitespace tokens.

### Identifiers

Function and variable names are split into pieces.

| Identifier | Possible split |
|------------|----------------|
| getUserName | get / User / Name |
| get_user_name | get / _user / _name |
| gtUsrNm | gt / Us / r / N / m |

Readable names split into common, meaningful pieces, which are cheaper and easier for a model to understand. Cryptic abbreviations fragment into noise. A consistent naming style across a codebase also helps.

### Operators and Symbols

Good code tokenizers keep common multi-character operators whole, including ==, !=, <=, >=, ->, =>, ::, += and &&. If "!=" is split into "!" and "=", the model must rebuild the meaning every time it appears.

### High-Entropy Strings

Some strings contain no patterns for a tokenizer to compress.

| String type | Effect |
|-------------|--------|
| Unique identifiers | Many tokens with little meaning |
| Hashes | Roughly one token per two or three characters |
| Encoded binary data | Very expensive |
| Minified code | Dense and hard to read |
| Long tracking URLs | Expensive and mostly irrelevant |

Removing or shortening these before sending code to a model saves tokens. A long hash can be replaced with a short placeholder and mapped back afterwards.

### Popular and Rare Languages

Tokenizers learn from their training mix. Widely used programming languages are tokenized efficiently, while rarer or older languages receive fewer merges, cost more tokens and are often handled less well.

### Code-Focused Tokenizers

Some models train tokenizers specifically on code. One code-focused model used its own vocabulary of 49,152 tokens built from source code. Most general-purpose models now train on a mix of text and code with large vocabularies, which handles both reasonably well.

### Fill in the Middle

Code editors often need completions in the middle of a file, not just at the end. Research in 2022 introduced fill-in-the-middle training, which uses special tokens to mark the code before the cursor, the code after it and the gap to fill. The model sees both sides and writes what belongs between them.

### Cursor Position and Token Healing

A subtle problem appears in autocomplete. The cursor often sits in the middle of what would normally be a single token. If a user has typed "import nu", the prompt ends with the token " nu". But in training, the full name " numpy" usually appeared as one token, so " nu" was rarely followed by "mpy". The model gets confused.

**Token healing**
The fix is to remove the last partial token, then generate while requiring the first new token to start with the removed text. The model then naturally chooses the full token.

### Structured Data

Structured formats that repeat field names on every record are expensive. Tables are far cheaper as comma-separated rows, and removing indentation from structured data before sending it saves further tokens. Pretty formatting is for people, not models.

## Practical Rules

**For numbers**
Use tools for arithmetic, add thousands separators to encourage aligned grouping, write decimals with equal lengths when comparing, normalise formats before input and check how your model's tokenizer splits digits.

**For code**
Strip hashes, identifiers, encoded data and minified bundles, prefer readable names, use models trained for fill-in-the-middle in editors, handle partial tokens at the cursor and measure token counts on real code, including its indentation style.

## Key Terms

**Digit chunking**
The rule a tokenizer uses to group digits into tokens.

**Right-to-left grouping**
Chunking digits from the right so each group matches a thousands place.

**Carry**
The amount passed to the next column when adding digits.

**High-entropy string**
Text with no repeating patterns, such as a hash, which compresses poorly into tokens.

**Fill in the middle**
Training that lets a model complete code between existing text before and after the cursor.

**Token healing**
Repairing a prompt that ends mid-token by regenerating the final token with a constraint.

## Conclusion

Numbers and code expose the limits of tokenizers built for prose. Numbers need consistent, place-aligned chunks to support arithmetic, yet default tokenizers split them by frequency or from the wrong direction. Code needs whitespace, symbols and identifiers handled efficiently, yet indentation, cryptic names and random strings can multiply the token count.

Modern tokenizers have improved both, with digit grouping rules, whitespace tokens and code-heavy training data. The most reliable practices remain simple: let code do the arithmetic, keep numbers and code clean and consistent, and measure before trusting. The final part of this series looks at how to evaluate tokenizers and models fairly, including why perplexity cannot be compared across different tokenizers.