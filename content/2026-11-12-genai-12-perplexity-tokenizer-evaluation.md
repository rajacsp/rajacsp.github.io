Title: GenAI-12: Perplexity and Tokenizer Evaluation: Measuring What Actually Matters
Date: 2026-11-12
Category: Generative AI
Tags: GenAISeries, Tokenization, Perplexity, Evaluation, LLM, Metrics
Slug: genai-12-perplexity-tokenizer-evaluation
Cover: image/2026-11-12-genai-12-perplexity-tokenizer-evaluation/1797782450111-opt.jpg

![1797782450111](image/2026-11-12-genai-12-perplexity-tokenizer-evaluation/1797782450111-opt.jpg)

GenAI Series, Part 12: how do you know whether one tokenizer is better than another, or whether one model predicts text better than another? This article explains perplexity, the trap of comparing it across different tokenizers, and the metrics that give a fair picture.

This final part of the tokenization series answers two related questions. The first is how well a language model predicts text, which is usually measured with perplexity. The second is how good a tokenizer is, which needs its own set of metrics. The two are connected by one important trap: perplexity from models with different tokenizers cannot be compared directly. Understanding why is essential for anyone reading benchmark results or choosing between tokenizers.

## Part One: Perplexity

### The Idea

A language model assigns a probability to each possible next token. A good model gives high probability to the token that actually comes next. Perplexity turns this into a single number that can be read as how many equally likely options the model is choosing between at each step.

| Perplexity | Meaning |
|------------|---------|
| 1 | Perfect: always certain and always right |
| 10 | As uncertain as choosing among 10 equal options |
| Equal to the vocabulary size | No better than random guessing |

Lower perplexity is better.

### The Formula

For a text of N predicted tokens, first compute the average negative log probability, called the cross-entropy:

H = −(1 ÷ N) × the sum of ln p(each correct token given the tokens before it)

Perplexity is then e raised to the power of H. An equivalent way to see it is as the inverse of the geometric mean of the probabilities the model gave to the correct tokens.

### A Worked Example

Suppose a model predicts four tokens and gives these probabilities to the correct answer each time.

| Token | Probability of correct token | Natural log |
|-------|------------------------------|-------------|
| 1 | 0.50 | −0.6931 |
| 2 | 0.25 | −1.3863 |
| 3 | 0.80 | −0.2231 |
| 4 | 0.10 | −2.3026 |
| Sum | | −4.6051 |

The cross-entropy is 4.6051 ÷ 4 = 1.1513, and the perplexity is e to the power of 1.1513, which is about 3.16.

The same answer comes from the product form. Multiplying the probabilities gives 0.5 × 0.25 × 0.8 × 0.1 = 0.01, and 0.01 raised to the power of −1/4 is 100 to the power of 1/4, which is also about 3.16.

Notice that the single poor prediction, with a probability of 0.10, contributes more than half of the total loss. Perplexity heavily punishes confident mistakes and surprising tokens.

### Practical Details

**The first token**
The first token has no context, so it is not predicted. The average is taken over the remaining tokens.

**Long texts**
Texts longer than a model's context window are scored in overlapping windows, moving forward by a fixed step called the stride. A small stride gives every token plenty of context but is slow. A large stride is faster but leaves some tokens with little context, which raises perplexity. Results should always state the window and stride used.

## Part Two: The Cross-Tokenizer Trap

### The Problem

Perplexity is measured per token. But different tokenizers cut the same text into different numbers of tokens.

Imagine two models that are equally good at predicting the same text. Both assign it the same total probability, so both have the same total loss of 200 nats.

| | Tokenizer A | Tokenizer B |
|-|-------------|-------------|
| Tokens for the text | 100 | 50 |
| Loss per token | 2.0 | 4.0 |
| Perplexity | About 7.4 | About 54.6 |

Model B appears about seven times worse, even though it is identical in quality. Its tokens are simply larger, so each one is harder to predict. In the extreme, a character-level model can show very low per-token perplexity just because each character is easy to guess.

The rule is simple: never compare raw perplexity between models that use different tokenizers.

### The Fix: Normalise by Something Fixed

**Bits per byte**
The most common fair measure. Divide the total loss by the natural log of 2 and by the number of UTF-8 bytes in the text. Lower is better.

**Bits per character**
The same idea, normalised by characters instead of bytes.

**Word-level perplexity**
e raised to the power of the total loss divided by the number of words. Useful, but it depends on how words are defined, which is difficult for languages without spaces.

Using the same example, with a text of 400 bytes:

Bits per byte = 200 ÷ (0.6931 × 400) = 200 ÷ 277.3 ≈ 0.721

The result is identical for both tokenizers, as it should be. If the text contains 75 words, word-level perplexity is e to the power of 200 ÷ 75, about 14.4, again identical for both.

Large public benchmarks report bits per byte for exactly this reason.

**Converting per-token loss to bits per byte**
Bits per byte = (loss per token ÷ ln 2) × (number of tokens ÷ number of bytes). Two numbers are needed: the per-token loss and the tokenizer's compression rate.

### Other Pitfalls

**Different test sets**
Results are only comparable on the same text.

**Normalization changes byte counts**
If a tokenizer rewrites text before splitting it, count the bytes of the original text.

**Special tokens**
Start, end and padding tokens should be excluded from the count.

**Contamination**
If the test text appeared in training data, perplexity looks excellent and means nothing.

**Prediction is not helpfulness**
Models tuned to follow instructions often have higher perplexity than the base models they came from, yet are far more useful. Perplexity measures prediction, not quality as an assistant.

## Part Three: Evaluating Tokenizers Directly

These intrinsic metrics need only a tokenizer and some text. No model has to be trained.

### Compression

| Metric | Calculation | Better when |
|--------|-------------|-------------|
| Bytes per token | Bytes ÷ tokens | Higher |
| Characters per token | Characters ÷ tokens | Higher |
| Normalized sequence length | Your tokens ÷ a baseline's tokens | Lower |

### Word Splitting

| Metric | Calculation | Better when |
|--------|-------------|-------------|
| Fertility | Tokens ÷ words | Closer to 1 |
| Continued-word rate | Words split into two or more tokens ÷ words | Lower |

**A worked comparison**
Take a test text of 1,000 words and 5,600 bytes. Tokenizer A produces 1,400 tokens, giving a fertility of 1.40 and 4.00 bytes per token. Tokenizer B produces 1,100 tokens, giving a fertility of 1.10 and 5.09 bytes per token. B's normalized sequence length relative to A is 1,100 ÷ 1,400, about 0.79, so B compresses this text roughly 21 per cent better.

### Fairness Across Languages

Parity divides the token count for a language by the count for English, using the same translated text. It should be reported for every language a system needs to serve.

### Vocabulary Health

**Utilisation**
The share of the vocabulary that actually appears on real text. Large unused regions are wasted embedding rows.

**Undertrained tokens**
Tokens that exist but were rarely seen in training can behave unpredictably. A 2024 study showed how to detect them automatically from patterns in their embedding vectors.

### Correctness and Robustness

| Check | Pass condition |
|-------|----------------|
| Lossless round-trip | Decoding the tokens reproduces the original text exactly |
| Coverage | No unknown tokens, and little reliance on byte fallback |
| Case and spacing | "Hello", " hello" and "HELLO" do not explode in token count |
| Typos | A small typo does not shatter a word into many pieces |
| Numbers | Digits are grouped consistently |
| Code | Indentation and operators are handled efficiently |
| Speed | Encoding is fast enough for production volumes |

### Beyond Compression

Fewer tokens is not automatically better. A 2023 study proposed measuring how evenly tokens are used, and found that this predicted translation quality better than compression alone. A 2024 study built a tokenizer designed purely to minimise token count, and it performed worse on downstream tasks. Alignment with real word structure, such as separating prefixes, roots and suffixes sensibly, also matters.

## Part Four: The Gold Standard

The definitive test is to train models with each candidate tokenizer and compare them.

**Step 1: Train identical small models**
One per tokenizer, with the same architecture and settings.

**Step 2: Equalise by bytes**
Give each model the same number of bytes of training text, not the same number of tokens. Otherwise the better compressor quietly sees more text.

**Step 3: Compare bits per byte**
Measure on held-out text.

**Step 4: Compare real tasks**
Test question answering, classification, translation, maths and code.

**Step 5: Repeat at more than one scale**
A tokenizer that helps a small model may not help a large one.

This is expensive, but it is the only way to be certain.

## A Practical Scorecard

| Area | What to report |
|------|----------------|
| Compression | Bytes per token, normalized sequence length |
| Word splitting | Fertility, continued-word rate |
| Languages | Parity for each language served |
| Vocabulary health | Utilisation, undertrained tokens |
| Correctness | Round-trip, unknown and fallback rates |
| Special content | Numbers, code, emoji, mixed scripts |
| Model quality | Bits per byte, never raw cross-tokenizer perplexity |
| Downstream results | Task accuracy at equal training bytes |

## Key Terms

**Perplexity**
The exponential of a model's average loss, read as its effective number of choices per token.

**Cross-entropy**
The average negative log probability a model assigns to the correct tokens.

**Bits per byte**
Total loss normalised by the number of bytes, allowing fair comparison across tokenizers.

**Fertility**
The average number of tokens needed per word.

**Normalized sequence length**
A tokenizer's token count relative to a baseline tokenizer on the same text.

**Intrinsic evaluation**
Judging a tokenizer directly, without training a model.

**Extrinsic evaluation**
Judging a tokenizer by the quality of models trained with it.

## Conclusion

Perplexity is a useful measure of how well a model predicts text, but it is tied to the tokenizer that produced the tokens. Comparing it across different tokenizers produces misleading results, sometimes making an equally good model look several times worse. Normalising by bytes, characters or words removes that distortion, which is why bits per byte has become the standard for fair comparison.

Evaluating tokenizers themselves needs a broader view than compression alone: word splitting, fairness across languages, vocabulary health, correctness and, ultimately, the quality of models trained with them. This completes the series on tokenization, from the first choice of what counts as a unit of text to the methods that judge whether those choices were good ones.