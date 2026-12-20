Title: GenAI-6: WordPiece, Unigram and SentencePiece: Three Other Ways to Build a Vocabulary
Date: 2026-11-06
Category: Generative AI
Tags: GenAISeries, Tokenization, WordPiece, Unigram, SentencePiece, LLM
Slug: genai-6-wordpiece-unigram-sentencepiece
Cover: image/2026-11-06-genai-6-wordpiece-unigram-sentencepiece/1797781247009-opt.jpg

![1797781247009](image/2026-11-06-genai-6-wordpiece-unigram-sentencepiece/1797781247009-opt.jpg)

GenAI Series, Part 6: Byte Pair Encoding is not the only way to learn a subword vocabulary. This article covers WordPiece, the Unigram language model and SentencePiece, and clears up a common mix-up about what each of them actually is.

The last two parts of this series focused on Byte Pair Encoding, which builds a vocabulary by merging the most frequent pairs of symbols. Two other algorithms solve the same problem in different ways, and a third name often appears alongside them. These three are frequently listed together as if they were equals, but they are not.

| Name | What it is |
|------|------------|
| WordPiece | An algorithm that merges pairs, chosen by likelihood rather than raw frequency |
| Unigram | An algorithm that starts with a huge vocabulary and prunes it down |
| SentencePiece | A toolkit that runs Unigram or BPE directly on raw text |

SentencePiece is not a third algorithm. It is software that implements other algorithms. Keeping that distinction clear makes the rest of the topic much easier to follow.

## WordPiece

WordPiece was developed at Google in 2012 for voice search in Japanese and Korean. It became widely known in 2018, when it was used as the tokenizer for the BERT family of encoder models.

**The continuation marker**
WordPiece marks every piece that continues a word with "##". The first piece of a word has no marker. So "playing" becomes "play" and "##ing", and "unaffable" becomes "un", "##aff" and "##able".

This is the opposite convention to many byte-level tokenizers, which mark the start of a word with its leading space.

### Choosing Merges by Likelihood

Like BPE, WordPiece starts from characters and merges pairs. The difference is in how the next merge is chosen. Instead of the most frequent pair, WordPiece picks the pair with the highest score:

score(a, b) = frequency of the pair ÷ (frequency of a × frequency of b)

In plain words, it merges pairs that appear together more often than their individual frequencies would predict. A pair of two very common symbols scores low, even if it appears often. A pair of less common symbols that almost always appear together scores high.

### A Worked Comparison

Consider this small corpus, already split into pieces:

| Word | Count | Pieces |
|------|-------|--------|
| hug | 10 | h ##u ##g |
| pug | 5 | p ##u ##g |
| pun | 12 | p ##u ##n |
| bun | 4 | b ##u ##n |
| hugs | 5 | h ##u ##g ##s |

The symbol "##u" appears 36 times, far more than anything else. Now compare two candidate pairs:

| Pair | Pair count | Score |
|------|-----------|-------|
| ##u + ##g | 20 | 20 ÷ (36 × 20) ≈ 0.028 |
| ##g + ##s | 5 | 5 ÷ (20 × 5) = 0.050 |

BPE would merge "##u ##g" first, because it is the most frequent pair. WordPiece merges "##g ##s" first. It is rarer, but "##s" only ever appears after "##g", so the two are strongly linked. Pairing with "##u" tells the algorithm little, because "##u" appears everywhere.

### Encoding: Longest Match First

WordPiece does not replay its merges when encoding new text. Instead, for each word it repeatedly takes the longest piece from the start of the remaining text that exists in its vocabulary.

For "unaffable", it finds "un", then "##aff" in what remains, then "##able".

**The weak spot**
If any part of a word cannot be matched, WordPiece gives up and replaces the entire word with an unknown token. A single unfamiliar character, such as an emoji, can erase a whole word's meaning. This is one of the main reasons newer generative models moved to byte-level approaches.

**Special tokens**
WordPiece-based encoders use structural tokens such as a classification token at the start, a separator between sentences, a mask token for training and an unknown token for unmatched words.

## Unigram

The Unigram language model was introduced in 2018 in research on making translation models more robust. It approaches vocabulary building from the opposite direction.

| BPE and WordPiece | Unigram |
|-------------------|---------|
| Start small, with characters | Start large, with many candidate substrings |
| Add pieces through merges | Remove the least useful pieces |
| Stop at the target size | Stop at the target size |

### The Model

Every token in a Unigram vocabulary has a probability. A word can usually be split in several ways, and the probability of a particular split is the product of its pieces' probabilities. Unigram chooses the most probable split.

Here is a worked example for the word "hugs":

| Piece | Probability |
|-------|-------------|
| h, u, g, s | 0.05 each |
| hu | 0.03 |
| gs | 0.02 |
| hug | 0.10 |

| Possible split | Probability |
|----------------|-------------|
| h / u / g / s | 0.05 × 0.05 × 0.05 × 0.05 = 0.00000625 |
| hu / gs | 0.03 × 0.02 = 0.0006 |
| hug / s | 0.10 × 0.05 = 0.005 |

The best split is "hug" and "s". Because each extra piece multiplies in another number below one, Unigram naturally prefers fewer, longer pieces.

**Finding the best split efficiently**
Checking every possible split would grow exponentially with word length. Unigram uses a dynamic programming method called the Viterbi algorithm, which builds the best split from left to right and finds the answer quickly.

### Training by Pruning

**Step 1: Seed**
Build a large starting vocabulary of frequent substrings.

**Step 2: Estimate**
Assign probabilities to every piece using an iterative statistical method called expectation-maximization.

**Step 3: Score**
For each piece, measure how much worse the model would explain the corpus if that piece were removed.

**Step 4: Prune**
Remove the pieces whose loss would matter least, commonly around a quarter per round.

**Step 5: Protect characters**
Never remove single characters, so every word can still be split.

**Step 6: Repeat**
Continue until the target vocabulary size is reached.

In the example above, removing "hug" would drop the best split of "hugs" from 0.005 to 0.0006, about eight times worse. So "hug" is clearly valuable and stays.

### Multiple Splits: Subword Regularization

Because Unigram assigns a probability to every possible split, it can sample different splits of the same word during training. Most of the time "hugs" appears as "hug" and "s", occasionally as "hu" and "gs". This technique, called subword regularization, teaches the model that different splits can mean the same thing, which makes it more robust to typos and rare words. At inference time, a single best split is used.

## SentencePiece

SentencePiece is an open-source toolkit released by Google in 2018. Its defining feature is that it needs no pre-tokenization.

**Raw text as a stream**
It treats input as a continuous sequence of characters, including spaces. Spaces are replaced with a visible marker, "▁", and treated like any other symbol.

**Languages without spaces**
Because it never relies on spaces to find word boundaries, it works naturally for languages that do not separate words with spaces.

**Lossless detokenization**
Joining the pieces and turning "▁" back into spaces restores the original text.

**Several algorithms**
It can train Unigram (its default), BPE, character-level or word-level models.

**Useful options**
It supports byte fallback for unknown characters, configurable text normalization and a setting that controls what share of characters must be covered by the vocabulary.

Encoder models of the T5 family use SentencePiece with Unigram, while several popular open generative models have used SentencePiece with BPE and byte fallback.

## Side-by-Side Comparison

| Property | BPE | WordPiece | Unigram |
|----------|-----|-----------|---------|
| Direction | Bottom-up | Bottom-up | Top-down |
| Building rule | Merge the most frequent pair | Merge the highest-scoring pair | Remove the least useful piece |
| Encoding | Replay merges by rank | Longest match first | Most probable split |
| Splits per word | One | One | Many, if sampled |
| Unknown characters | None with a byte base | Whole word becomes unknown | None with byte fallback |
| Word marker | Leading space or end marker | "##" on continuations | "▁" at word start |

## Which One Is Best?

There is no single winner. A 2020 study found that Unigram splits tend to line up better with real word parts, such as prefixes, roots and suffixes, and performed as well as or better than BPE in its tests. In practice, though, most large generative models today use byte-level BPE because it is simple, fast, lossless and proven at scale. WordPiece remains common in older encoder models, including many used for search, embeddings and reranking.

## Practical Rules

**Match the tokenizer to the model**
A model used with the wrong tokenizer produces nonsense without any error message.

**Watch for unknown words in WordPiece systems**
Emoji and unusual characters can wipe out whole words in search and embedding pipelines.

**Sample only during training**
Subword regularization helps training, but inference should use one stable split.

**Remember the markers**
Post-processing must handle "##", "▁" and leading-space conventions correctly.

## Key Terms

**WordPiece**
A merge-based algorithm that chooses pairs by a likelihood-style score.

**Unigram language model**
A pruning-based algorithm that assigns probabilities to pieces and picks the most probable split.

**Viterbi algorithm**
A dynamic programming method that finds the best split without checking every option.

**Subword regularization**
Sampling different splits of the same word during training to improve robustness.

**SentencePiece**
A toolkit that trains Unigram or BPE directly on raw text, treating spaces as symbols.

## Conclusion

WordPiece, Unigram and BPE all aim for the same thing: a compact vocabulary that keeps frequent words whole and splits rare ones sensibly. They differ in how they get there. BPE merges by frequency, WordPiece merges by how strongly pieces belong together, and Unigram prunes a large vocabulary down by probability. SentencePiece is the toolkit that made the last two easy to use on any language, without needing spaces to find words.

The next part of this series moves from how vocabularies are built to the special tokens and chat templates that tell a model where conversations begin, who is speaking and when to stop.