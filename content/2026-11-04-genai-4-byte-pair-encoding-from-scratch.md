Title: GenAI-4: Byte Pair Encoding from Scratch: How Tokenizers Learn Their Vocabulary
Date: 2026-11-04
Category: Generative AI
Tags: GenAISeries, Tokenization, BPE, Subwords, LLM, NLP
Slug: genai-4-byte-pair-encoding-from-scratch
Cover: image/2026-11-04-genai-4-byte-pair-encoding-from-scratch/1797780964691-opt.jpg

![1797780964691](image/2026-11-04-genai-4-byte-pair-encoding-from-scratch/1797780964691-opt.jpg)

GenAI Series, Part 4: a subword vocabulary isn't written by hand. It's learned from data. This article walks through Byte Pair Encoding step by step, from a simple compression trick to the algorithm behind most modern tokenizers.

Earlier parts of this series explained why language models work with subwords: frequent words stay whole, rare words split into reusable pieces, and nothing is ever unknown. That leaves an obvious question. Who decides which pieces exist? The answer, for most modern models, is an algorithm called Byte Pair Encoding, or BPE. It is simple enough to run by hand on a tiny example, yet powerful enough to build vocabularies of hundreds of thousands of tokens.

## A Short History

BPE began life in 1994 as a data compression method. Its idea was to find the most common pair of adjacent bytes in a file and replace it with a single unused byte, then repeat. In 2016, researchers working on neural machine translation adapted the same idea for language, using it to build subword vocabularies that could handle rare and unseen words. Since then, variants of BPE have become the default tokenization method for most large language models.

## The Original Compression Idea

The compression version is easy to follow. Take the string "aaabdaaabac".

| Step | Replacement | Result |
|------|-------------|--------|
| Start | — | aaabdaaabac |
| 1 | Z = aa | ZabdZabac |
| 2 | Y = ab | ZYdZYac |
| 3 | X = ZY | XdXac |

Eleven symbols shrink to five. To decompress, the replacements are applied in reverse. Tokenization uses exactly the same mechanism, except the goal is not a smaller file but a good vocabulary.

## The Training Algorithm

BPE for tokenization takes two inputs: a body of text and a target vocabulary size.

**Step 1: Pre-tokenize**
Split the text into words and count how often each word appears.

**Step 2: Split into characters**
Break every word into individual characters, and add a marker such as "</w>" to show where each word ends.

**Step 3: Count pairs**
Count every pair of adjacent symbols, weighting each pair by how often its word appears.

**Step 4: Merge the winner**
Take the most frequent pair, join it into one new symbol, add that symbol to the vocabulary and record the merge as a rule.

**Step 5: Repeat**
Recount the pairs and merge again, stopping when the vocabulary reaches the target size.

The output is a vocabulary plus an ordered list of merge rules. That ordered list is the heart of the tokenizer.

## A Worked Example

Consider a tiny corpus with four words:

| Word | Count |
|------|-------|
| low | 5 |
| lower | 2 |
| newest | 6 |
| widest | 3 |

Splitting into characters gives:

l o w </w> (×5)
l o w e r </w> (×2)
n e w e s t </w> (×6)
w i d e s t </w> (×3)

The starting vocabulary has 11 symbols: l, o, w, e, r, n, s, t, i, d and </w>.

Counting adjacent pairs, weighted by word frequency, produces:

| Pair | Comes from | Count |
|------|------------|-------|
| e s | newest 6 + widest 3 | 9 |
| s t | newest 6 + widest 3 | 9 |
| t </w> | newest 6 + widest 3 | 9 |
| w e | lower 2 + newest 6 | 8 |
| l o | low 5 + lower 2 | 7 |
| o w | low 5 + lower 2 | 7 |
| n e, e w | newest | 6 |
| w </w> | low | 5 |
| w i, i d, d e | widest | 3 |
| e r, r </w> | lower | 2 |

Three pairs tie at 9. A tie-breaking rule is needed, and a common one is to take the pair seen first. That makes "e s" the first merge.

Repeating the process gives this sequence:

| Merge | Pair | Count | New symbol |
|-------|------|-------|------------|
| 1 | e + s | 9 | es |
| 2 | es + t | 9 | est |
| 3 | est + </w> | 9 | est</w> |
| 4 | l + o | 7 | lo |
| 5 | lo + w | 7 | low |
| 6 | n + e | 6 | ne |
| 7 | ne + w | 6 | new |
| 8 | new + est</w> | 6 | newest</w> |
| 9 | low + </w> | 5 | low</w> |

One detail is worth noticing. Before the first merge, "w e" had a count of 8. After "e s" was merged, the "e" inside "newest" became part of "es", and the count for "w e" dropped to 2. Every merge changes the counts for the next round, which is why pairs must be recounted after each step.

After nine merges, the corpus looks like this:

| Word | Tokens | Count |
|------|--------|-------|
| low | low</w> | 1 |
| lower | low / e / r / </w> | 4 |
| newest | newest</w> | 1 |
| widest | w / i / d / est</w> | 4 |

The vocabulary has grown from 11 symbols to 20.

## Measuring the Compression

Before any merges, the corpus needed 95 symbols in total: 20 for "low", 12 for "lower", 42 for "newest" and 21 for "widest". After nine merges, it needs only 31. That is roughly a threefold reduction. The frequent words became single tokens, while the less frequent ones remained partly split.

## Encoding a New Word

To tokenize new text, BPE replays its learned merges in the order they were learned. This order is called the merge rank, and it matters more than how often a pair appears in the new text.

Take "lowest", a word that never appeared in the training corpus:

| Step | Merge applied | Symbols |
|------|---------------|---------|
| Start | — | l o w e s t </w> |
| 1 | e + s | l o w es t </w> |
| 2 | es + t | l o w est </w> |
| 3 | est + </w> | l o w est</w> |
| 4 | l + o | lo w est</w> |
| 5 | lo + w | low est</w> |

No further merges apply. The rule "low + </w>" cannot fire, because "low" is followed by "est</w>", not by the end marker. The result is two tokens: "low" and "est".

This is BPE's central strength. A word it has never seen is split into meaningful pieces it already knows.

**The encoding rule**
Repeatedly find the adjacent pair with the lowest merge rank, merge it, and stop when no adjacent pair matches any learned rule.

**Decoding**
Join the pieces together and turn each end-of-word marker back into a space.

## From Toy Example to Real Tokenizers

Real tokenizers follow the same logic at a much larger scale, with a few important refinements.

**Vocabulary size**
The final vocabulary is the base symbols plus the merges plus any special tokens. One well-known model used 256 base bytes, 50,000 merges and one special token, for a total of 50,257.

**Pre-tokenization rules**
Merges never cross the boundaries created by pre-tokenization. Real tokenizers use pattern rules to separate words, numbers and punctuation first. Without this, the vocabulary would fill up with wasteful entries like "dog.", "dog!" and "dog?".

**Space markers**
Instead of marking the end of a word, many modern tokenizers attach a word's leading space to the word itself. "world" and " world" then become different tokens.

**Bytes as the base**
Starting from the 256 possible byte values instead of characters guarantees that any input, in any language or format, can be represented.

**Efficient training**
The simple method recounts every pair across the whole corpus after each merge, which becomes very slow on large datasets. Production implementations update only the counts affected by each merge, using priority queues and linked structures.

## Strengths and Weaknesses

| Strengths | Weaknesses |
|-----------|------------|
| Simple and deterministic | Greedy: picks the best merge now, not the best vocabulary overall |
| Fast to train and to apply | Not aware of real word structure, so some splits look odd |
| Vocabulary size is fully controllable | Each word always gets the same single split |
| Needs no language-specific rules | Intermediate pieces may rarely appear in final output and stay undertrained |
| Handles unseen words gracefully | Merges reflect the training mix, so under-represented text fragments more |

One weakness has a well-known fix. Because BPE always splits a word the same way, a model never sees alternative splits and can be brittle with typos. A technique called BPE-dropout randomly skips some merges during training, exposing the model to several splits of the same word and making it more robust.

## Key Terms

**Merge rule**
A learned instruction to join two adjacent symbols into one new symbol.

**Merge rank**
The order in which merge rules were learned. Lower ranks are applied first during encoding.

**End-of-word marker**
A symbol such as "</w>" that records where a word ends, so it can be restored during decoding.

**Pre-tokenization**
Splitting text into chunks before merging, so that merges never cross those boundaries.

**Base vocabulary**
The starting set of symbols, either characters or the 256 possible byte values.

**BPE-dropout**
A training technique that randomly skips merges to expose a model to varied segmentations.

## Conclusion

Byte Pair Encoding turns a corpus into a vocabulary through one repeated action: find the most frequent adjacent pair and merge it. The ordered list of merges becomes the tokenizer. Frequent words collapse into single tokens, rare words stay split into familiar pieces, and unseen words are handled by replaying the same merges.

Its simplicity is also its limitation. BPE is greedy, unaware of grammar and shaped entirely by its training data. Even so, with bytes as a base and careful pre-tokenization, it remains the foundation of most modern language model tokenizers. The next part of this series looks at how byte-level BPE and byte fallback make sure no input is ever left unrepresented.