Title: GenAI-8: Vocabulary Size and Computational Costs: Finding the Right Number of Tokens
Date: 2026-11-08
Category: Generative AI
Tags: GenAISeries, Tokenization, Vocabulary, Compute, LLM, Efficiency
Slug: genai-8-vocabulary-size-computational-costs
Cover: image/2026-11-08-genai-8-vocabulary-size-computational-costs/1797781530134-opt.jpg

![1797781530134](image/2026-11-08-genai-8-vocabulary-size-computational-costs/1797781530134-opt.jpg)

GenAI Series, Part 8: should a language model's vocabulary hold 32,000 tokens or 256,000? This article works through the arithmetic behind that choice, and shows why the right answer depends on the size of the model.

Every tokenizer has a fixed vocabulary size, usually written V. It is chosen once, before training, and it shapes the model for the rest of its life. A larger vocabulary compresses text into fewer tokens, which saves work. But it also makes parts of the model bigger, which costs work. The goal is to find the point where the total cost is lowest for a given model, its languages and its hardware.

## The Core Trade-off

**Bigger vocabulary, shorter sequences**
More text fits into each token, so the same sentence needs fewer of them. That reduces computation per sentence and lets more text fit in the context window.

**Bigger vocabulary, bigger layers**
Every token needs its own row in the input embedding table and in the output layer. More tokens means more memory, and more computation every time the model predicts the next token.

## Where Vocabulary Size Appears

| Component | Size | Main cost |
|-----------|------|-----------|
| Input embedding table | V × d | Memory, since the lookup is nearly free |
| Output layer | V × d | Memory and computation at every step |
| Softmax and training loss | V scores per position | Computation and very large training memory |
| Sampling | A pass over V scores | Small, but repeated at every step |

Here d is the model's width. The attention and feed-forward layers in the middle of the model do not depend on V at all.

## Parameter Cost

The embedding table holds V × d numbers. If the output layer is a separate matrix rather than shared with the input, that doubles. At a width of 4,096:

| Vocabulary | One matrix | Input and output separate | Memory at 16-bit |
|------------|------------|---------------------------|------------------|
| 32,000 | 131 million | 262 million | 0.52 GB |
| 128,000 | 524 million | 1.05 billion | 2.1 GB |
| 256,000 | 1.05 billion | 2.1 billion | 4.2 GB |

The share this takes depends heavily on model size.

| Model type | Share of parameters in embeddings |
|------------|-----------------------------------|
| Very large models | A few per cent |
| Models around 8 billion parameters | Roughly a tenth |
| Models around 1 to 2 billion parameters | About a fifth |
| Tiny models with tens of millions of parameters | Often more than half |

For example, a 15-million-parameter model with a width of 288 and a 32,000-token vocabulary spends about 9.2 million parameters, roughly 60 per cent of the whole model, on its embedding table alone. The smaller the model, the more the vocabulary dominates it.

## Computation per Token

A useful rule of thumb is that a forward pass costs about two floating-point operations per parameter for each token processed. The input lookup is almost free, but the output layer is a full matrix multiplication:

Output layer cost per token = 2 × V × d operations

| Model | Output layer per token | Whole forward pass per token | Output layer share |
|-------|------------------------|------------------------------|--------------------|
| 8 billion parameters, width 4,096, V 128,000 | About 1.05 billion operations | About 16 billion | Around 6 per cent |
| 1.2 billion parameters, width 2,048, V 128,000 | About 0.52 billion operations | About 2.5 billion | Around 21 per cent |

In the smaller model, roughly one fifth of all computation goes into scoring the vocabulary at the very end.

## The Hidden Cost: Training Memory

During training, the model computes a score for every vocabulary entry at every position in every sequence. The size of that score table is:

batch size × sequence length × V

With a batch of 8, sequences of 8,192 tokens and a vocabulary of 128,000, that is about 8.4 billion numbers. Stored in 32-bit precision, it needs around 33.6 GB, before counting the gradients, which are just as large. This can exceed the memory needed for the model itself.

**The practical response**
Specialised training methods compute the loss in chunks, or avoid building the full score table at all. Without them, large vocabularies make long-sequence training very difficult.

## The Other Side: Shorter Sequences

A bigger vocabulary means fewer tokens for the same text, and almost everything else in the model scales with the number of tokens.

| Cost | How it grows with the number of tokens, n |
|------|-------------------------------------------|
| Feed-forward and projection layers | Linearly with n |
| Attention | With the square of n |
| Key-value cache memory | Linearly with n |
| Price when billed per token | Linearly with n |
| Context window usage | Linearly with n |

**Key-value cache example**
A model with 32 layers, 8 key-value heads and a head size of 128, stored at 16-bit precision, needs 2 × 32 × 8 × 128 × 2 bytes, or 128 KB, for every token it remembers. A conversation of 8,192 tokens therefore needs about 1 GB. Cutting the token count by 15 per cent saves about 150 MB per conversation, which matters when a server handles many users at once.

One major model family reported up to about 15 per cent fewer tokens after moving from a 32,000-token vocabulary to a 128,000-token one.

## A Worked Trade-off

### Case A: An 8-Billion-Class Model

Width 4,096, separate input and output matrices, moving from 32,000 to 128,000 tokens.

**Extra parameters**
(128,000 − 32,000) × 4,096 × 2 ≈ 786 million.

**Computation per text**
Assume about 14 billion operations per token for the main body of the model, and 15 per cent fewer tokens with the larger vocabulary.

| Vocabulary | Operations per token | Tokens needed | Relative cost per text |
|------------|---------------------|---------------|------------------------|
| 32,000 | 14 + 0.26 = 14.26 billion | 100% | 14.26 |
| 128,000 | 14 + 1.05 = 15.05 billion | 85% | 12.79 |

The larger vocabulary makes each text about 10 per cent cheaper to process, shrinks the key-value cache and fits more text into the same context window. It is worth it.

### Case B: A 1-Billion-Class Model

Width 2,048, a shared input and output matrix, the same vocabulary change.

**Extra parameters**
(128,000 − 32,000) × 2,048 ≈ 197 million, about a fifth of the model.

| Vocabulary | Operations per token | Tokens needed | Relative cost per text |
|------------|---------------------|---------------|------------------------|
| 32,000 | 2.0 + 0.13 = 2.13 billion | 100% | 2.13 |
| 128,000 | 2.0 + 0.52 = 2.52 billion | 85% | 2.14 |

The computation roughly breaks even, while the model carries about 20 per cent more parameters. The change is barely worth it, unless broad language coverage matters.

These figures are illustrative, but the pattern is reliable: large models benefit from large vocabularies, and small models often do not.

## The Data Side: Undertrained Tokens

Text follows Zipf's law: a few tokens are extremely common and most are rare. On average, each token is seen roughly (total training tokens ÷ V) times. Doubling the vocabulary halves that average. The rarest tokens may appear only a handful of times, leaving their vectors poorly trained and their behaviour unpredictable. A larger vocabulary needs more training data to pay off.

## What the Research Says

A 2024 study of scaling laws found that the best vocabulary size grows with the compute budget, meaning larger models deserve larger vocabularies. It estimated that a 70-billion-parameter model trained with a 32,000-token vocabulary would have been better served by one of roughly 216,000. The field has moved in that direction.

| Era or model type | Typical vocabulary |
|-------------------|--------------------|
| Early encoder models | About 30,000 |
| Early generative models | About 50,000 |
| Many open models in 2023 | About 32,000 |
| General models from 2024 onward | About 100,000 to 200,000 |
| Heavily multilingual models | 250,000 or more |

## Hardware Details

**Round numbers**
Vocabulary sizes are often padded to a multiple of 64 or 128 so matrix operations run faster.

**Splitting across processors**
When the output layer is divided across several processors, the vocabulary size should divide evenly.

**Draft-model speed-ups**
Techniques that use a small model to draft tokens for a large one require both models to share the same vocabulary.

**Quantization**
Embedding and output layers are sensitive, so they are often kept at higher precision even when the rest of the model is compressed. That makes their size matter even more.

## Choosing a Vocabulary Size

| Situation | Suggested range |
|-----------|-----------------|
| Microcontrollers and tiny models | 512 to 8,000 |
| Small single-language models | 16,000 to 50,000 |
| General models of 7 billion parameters or more | 100,000 to 150,000 |
| Heavily multilingual models | 200,000 to 256,000 |
| Specialised domains | Train candidates and measure |

**Step 1: Train candidates**
Build tokenizers at several sizes on representative data.

**Step 2: Measure compression**
Count tokens per 1,000 words, or bytes per token, on held-out text.

**Step 3: Estimate total cost**
Multiply cost per token by the number of tokens needed.

**Step 4: Find the knee**
Choose the size where the compression curve flattens, since vocabulary beyond that point buys very little.

## Key Terms

**Vocabulary size (V)**
The number of distinct tokens a tokenizer can produce.

**Model width (d)**
The length of each token's vector inside the model.

**Output layer**
The matrix that scores every vocabulary entry when predicting the next token.

**Weight tying**
Sharing one matrix between the input embeddings and the output layer.

**Key-value cache**
Stored attention data for earlier tokens, kept so they need not be recomputed.

**Compression rate**
How much text, in bytes or words, each token represents on average.

## Conclusion

Vocabulary size is a balance between two costs. A larger vocabulary shortens every sequence, which reduces attention, memory and per-token pricing. But it also enlarges the embedding table and the output layer, raises training memory sharply and spreads training data more thinly across tokens. For large models, the savings usually win. For small models, the extra parameters often cancel them out.

The practical answer is to measure rather than guess: train candidate tokenizers, compare how well they compress real data and weigh that against the model's size and hardware. The next part of this series looks at context windows, and how to make the most of every token a model can hold.