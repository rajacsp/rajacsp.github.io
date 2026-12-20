Title: GenAI-3: Token IDs and Embedding Lookups: How Numbers Become Meaning
Date: 2026-11-03
Category: Generative AI
Tags: GenAISeries, Tokenization, Embeddings, LLM, NLP, Vectors
Slug: genai-3-token-ids-embedding-lookups
Cover: image/2026-11-03-genai-3-token-ids-embedding-lookups/1797780825933-opt.jpg

![1797780825933](image/2026-11-03-genai-3-token-ids-embedding-lookups/1797780825933-opt.jpg)

GenAI Series, Part 3: once text has been split into tokens, each token becomes an integer, and each integer becomes a vector the model can compute with. This article follows that journey from a plain ID to a learned representation of meaning.

The earlier parts of this series covered how text is cut into units and how characters become bytes. But a list of token strings is still not something a neural network can use. Two more steps are needed. First, every token is mapped to an integer called a token ID. Second, every ID is turned into a list of numbers, a vector, that captures something about the token's meaning. This second step is called an embedding lookup, and it is where a language model's understanding begins.

## The Pipeline at a Glance

| Stage | Example | Form |
|-------|---------|------|
| Text | "the cat sat" | String |
| Tokens | the / cat / sat | List of strings |
| Token IDs | 1, 2, 3 | List of integers |
| Embeddings | three vectors of length d | Matrix of numbers |

Everything after this point, including attention and every layer of the model, works on those vectors.

## Token IDs: A Two-Way Dictionary

A tokenizer's vocabulary is essentially a two-way dictionary. Every token string has one integer, and every integer has one token string.

**Encoding**
Converting text into a list of token IDs.

**Decoding**
Converting a list of token IDs back into text.

IDs are usually assigned in the order the vocabulary was built. In merge-based tokenizers, the basic units come first and merged pieces follow in the order they were learned, so lower IDs often belong to more common pieces. Special control tokens, such as markers for the start or end of a sequence, are typically placed at the end of the vocabulary.

The most important fact about token IDs is that they carry no meaning. ID 500 is not "close to" ID 501, and ID 1,000 is not "twice" ID 500. They are labels, like seat numbers in a stadium. If raw integers were fed directly into a network, it would learn false relationships based on their size. The model needs a representation where every token starts out independent.

## One-Hot Vectors: The Concept

The textbook way to represent an ID without implying order is a one-hot vector. For a vocabulary of size V, token number i becomes a vector of V zeros with a single 1 in position i.

With a vocabulary of five tokens, ID 2 becomes [0, 0, 1, 0, 0].

Every token is now equally distant from every other token, which removes the false ordering. But one-hot vectors have two problems. They are enormous, with one dimension per vocabulary entry, often more than 100,000. And they contain no notion of similarity at all: "cat" is exactly as different from "dog" as it is from "carburettor".

## The Embedding Matrix

The solution is a learned table called the embedding matrix, usually written E. It has V rows, one per token, and d columns, where d is the model's width or embedding dimension, often between 768 and 8,192.

**Row i is the vector for token i.**

Mathematically, multiplying a one-hot vector by E selects exactly one row. Because of that, no real system performs the multiplication. It simply looks up the row by index. This is why the operation is called an embedding lookup. The result is identical to the one-hot multiplication, but it costs almost nothing to compute.

## A Worked Example

Consider a tiny vocabulary of five tokens with an embedding dimension of three.

| ID | Token | Embedding vector |
|----|-------|------------------|
| 0 | (pad) | [ 0.00,  0.00,  0.00] |
| 1 | the | [ 0.10,  0.30, -0.20] |
| 2 | cat | [ 0.90, -0.40,  0.50] |
| 3 | sat | [-0.30,  0.80,  0.10] |
| 4 | dog | [ 0.85, -0.35,  0.60] |

The input "the cat sat" becomes IDs 1, 2 and 3. Looking up those rows produces a 3 × 3 matrix: one vector per token. In a real system with batches of sentences, the shape grows from batch × sequence length to batch × sequence length × d.

Notice that "cat" and "dog" have similar vectors. Their cosine similarity, which measures how closely two vectors point in the same direction, works out to about 0.99. The similarity between "cat" and "sat" is about −0.57, meaning they point in quite different directions. In a trained model, tokens with related meanings end up with vectors that point in similar directions.

## How Embeddings Are Learned

Nobody writes these vectors by hand.

**Random start**
Every row begins as small random numbers.

**Learning by backpropagation**
As the model trains on text, the error signal flows back into the embedding table, nudging each vector so the model predicts better.

**Sparse updates**
In each training step, only the rows for tokens that actually appeared in that batch receive updates. A token that never appears never moves.

That last point has a well-known consequence. A token that exists in the vocabulary but rarely appears in the training data barely moves from its random starting point. Such undertrained tokens can make models behave strangely when they appear in a prompt. Some early large models had tokens built from obscure internet usernames, which caused bizarre outputs when those tokens were used. The lesson is that the data used to build a vocabulary should match the data used to train the model.

## Size and Cost

The embedding table has V × d parameters. With a vocabulary of 128,000 tokens and a width of 4,096, that is about 524 million parameters. Stored in 16-bit precision, it needs roughly 1 GB of memory on its own.

| Model size | Effect of the embedding table |
|------------|-------------------------------|
| Very large models | A small share of total parameters |
| Small models | Can be a fifth or more of all parameters |
| Tiny models | Can be most of the model |

The lookup itself is nearly free in computation. The real cost is memory, which is why smaller models often use smaller vocabularies. Hardware also prefers neat numbers, so vocabulary sizes are sometimes padded up to a multiple of 64 or 128 to make matrix operations faster.

## Context-Free by Design

An embedding lookup always returns the same vector for the same token. The word "bank" gets an identical vector in "river bank" and "bank loan".

Context only arrives later. The model's attention layers mix information between positions, so by the time "bank" has passed through several layers, its internal representation leans towards water or towards money depending on the surrounding words.

| Term | What it is |
|------|------------|
| Input embedding | The fixed row looked up from the table |
| Contextual representation | The vector after passing through the model's layers |
| Sentence embedding | A single vector summarising a whole passage, produced by running a full model and pooling its outputs |

This distinction matters. The "embeddings" used in semantic search are sentence embeddings, not the raw input embeddings described here.

## Adding Word Order

An embedding table has no idea of order. "Dog bites man" and "man bites dog" produce the same set of vectors. Models add position information in different ways.

**Fixed sinusoidal positions**
Waves of different frequencies, added to each embedding to mark its position.

**Learned absolute positions**
A second lookup table, indexed by position instead of token ID.

**Rotary positions**
A rotation applied inside the attention calculation, so that relative distance between tokens is captured directly. This is the most common choice in modern models.

## The Output Side

Embeddings also appear at the end of the model. To predict the next token, the final hidden vector is multiplied by an output matrix with one row per vocabulary entry. This produces a score, called a logit, for every possible token. A softmax function turns those scores into probabilities.

**Weight tying**
Many models reuse the input embedding matrix as the output matrix. This saves V × d parameters and links how a token is read with how it is written. Smaller models usually tie weights to save memory, while larger models often keep the two matrices separate for extra capacity.

Scoring every vocabulary entry at every step is a real cost, and it is one reason very large vocabularies are expensive.

## Common Pitfalls

**Mismatched tokenizer and model**
Using the wrong tokenizer produces no error message, but every ID points to the wrong row, and the output is nonsense.

**Adding new tokens**
New tokens need new rows in the embedding table and the output matrix. Those rows start untrained, so a common technique is to initialise each new vector as the average of the existing pieces it replaces, then train further.

**Padding**
Padding tokens fill out shorter sequences in a batch. They should be masked so they do not influence results.

**Out-of-range IDs**
An ID larger than the table causes an immediate failure, a common bug after special tokens are added without resizing the table.

## Key Terms

**Token ID**
The integer that identifies a token in a vocabulary.

**One-hot vector**
A vector of zeros with a single 1, marking one vocabulary entry.

**Embedding matrix**
A learned V × d table with one vector per token.

**Embedding dimension**
The length of each token vector, also called the model width.

**Logits**
Raw scores the model assigns to every vocabulary entry before converting them to probabilities.

**Weight tying**
Sharing one matrix between the input embeddings and the output layer.

## Conclusion

Token IDs are simple labels with no meaning of their own. The embedding lookup is what turns them into something useful: dense vectors that, through training, come to place related tokens near each other. The operation is technically trivial, just selecting a row from a table, but the table it reads from is one of the largest and most important parts of a language model. It shapes memory use, behaves badly when tokens are rarely seen and must match its tokenizer exactly.

With tokens now represented as vectors, the next question is how those vocabularies are learned in the first place, starting with Byte Pair Encoding.