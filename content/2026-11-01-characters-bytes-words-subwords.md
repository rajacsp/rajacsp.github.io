Title: GenAI-1: Characters, Bytes, Words and Subwords: Choosing the Unit of Text for Language Models
Date: 2026-11-01
Category: Generative AI
Tags: GenAISeries, Tokenization, LLM, NLP, Subwords, UTF-8
Slug: genai-1-characters-bytes-words-subwords
Status: Published
Cover: image/2026-11-01-characters-bytes-words-subwords/1797778844033-opt.jpg

![1797778844033](image/2026-11-01-characters-bytes-words-subwords/1797778844033-opt.jpg)

GenAI Series, Part 1: the first article in a series that explains generative AI from the ground up, starting with how text becomes something a model can read.

Every large language model starts from the same constraint: a neural network only works with numbers. Before a model can read a sentence, the text has to be cut into small units, and each unit has to be given a numeric ID. This step is called tokenization, and the first design decision is also the most important one: what counts as a unit?

There are four basic answers. Text can be split into characters, bytes, words or subwords. Each choice changes the size of the vocabulary, the length of every input sequence, the cost of running the model and how well it handles rare or unseen words. Modern models almost all use subwords, but the reason only becomes clear once you see what goes wrong with the other three.

## Why the Unit Matters

A tokenizer controls two numbers that pull in opposite directions.

**Vocabulary size**
The number of distinct tokens the model knows. Every token needs its own row in the model's embedding table, so a bigger vocabulary means more parameters and more memory.

**Sequence length**
The number of tokens needed to represent a piece of text. Longer sequences mean more computation, and attention cost grows roughly with the square of the length.

Small units give a tiny vocabulary but very long sequences. Large units give short sequences but an enormous vocabulary. Every approach below is a different position on this trade-off.

## Characters

The simplest approach gives every character its own token. The word "cat" becomes three tokens: c, a and t.

**What counts as a character**
In Unicode, each character has a code point, such as U+0041 for "A". What a reader sees as one character can actually be several code points. An accented letter may be stored as a base letter plus a combining accent, and some emoji are built from five or more code points joined together.

Character-level tokenization has real strengths. The vocabulary is small if you limit it to the alphabets you need, and the model almost never meets an unknown token, because any new word can be spelt from known characters. Typos and invented words don't break anything.

The weaknesses are serious, though. A 1,000-word essay becomes 5,000 or more tokens. Because attention compares every token with every earlier token, making a sequence four times longer makes attention roughly sixteen times more expensive. Each character also carries very little meaning on its own, so the model has to spend capacity learning that c-a-t forms a word before it can learn anything about cats. Finally, covering all of Unicode would require more than 150,000 base symbols, which defeats the goal of a small vocabulary.

## Bytes

A byte-level approach first encodes text as UTF-8 and treats each byte, a value from 0 to 255, as a token. The vocabulary is always exactly 256 entries, no matter which languages appear.

UTF-8 uses between one and four bytes per character:

| Character | Code point | UTF-8 bytes | Tokens |
|-----------|------------|-------------|--------|
| A         | U+0041     | 41          | 1      |
| é         | U+00E9     | C3 A9       | 2      |
| €         | U+20AC     | E2 82 AC    | 3      |
| 🚀        | U+1F680    | F0 9F 9A 80 | 4      |

**Universal coverage**
Because every possible text is some sequence of bytes, a byte-level model can process any language, symbol, emoji or even binary-looking data. There is no such thing as an unknown token.

**The cost**
Sequences become even longer than with characters, and a single byte usually means nothing by itself. Characters outside basic English also cost two to four tokens each before the model does anything clever.

Pure byte-level models exist as research systems, but bytes are more commonly used as a safety layer underneath other methods. When a tokenizer meets something it has never seen, it can fall back to raw bytes instead of failing.

## Words

The most intuitive approach splits text on spaces and punctuation. "I love cats." becomes four tokens: I, love, cats and the full stop. This was the standard approach in earlier generations of natural language processing.

Word-level tokenization produces short sequences, and each token carries clear meaning. Its problems appear as soon as real-world text arrives.

**Vocabulary explosion**
Related forms such as run, runs, running, ran and runner are five separate entries that share nothing. Across a large corpus, the number of distinct words runs into the millions.

**The long tail**
Word frequency follows Zipf's law. A few words are extremely common and a huge number appear only once or twice. No practical vocabulary can include them all.

**Out-of-vocabulary words**
Any word not in the vocabulary becomes a single unknown token, and its meaning is lost. Names, typos, new slang, product codes and technical terms all suffer.

**Languages without spaces**
Several major languages don't separate words with spaces, so splitting on whitespace simply doesn't work for them without a separate segmentation step.

## Subwords

Subword tokenization sits between characters and words. Frequent words stay whole, while rare words are broken into smaller, reusable pieces.

| Input        | Possible subword split  |
|--------------|-------------------------|
| the          | the                     |
| tokenization | token + ization         |
| unhappiness  | un + happi + ness       |
| microbatch   | micro + batch           |

The exact splits depend on the tokenizer and the data it was trained on, but the pattern holds. Common words cost one token. Uncommon words cost a few tokens built from meaningful parts. Prefixes and suffixes such as "un", "ness" and "ing" are learned once and reused across thousands of words, so the model shares knowledge between related forms.

**Learned, not hand-written**
A subword vocabulary is learned automatically from a large text corpus. Algorithms such as Byte Pair Encoding repeatedly merge the most frequent adjacent pieces until the vocabulary reaches a chosen size.

**No unknown tokens**
When subword pieces are combined with a byte fallback, any input can be represented. In the worst case a strange symbol is spelt out as raw bytes, but nothing is ever discarded.

**Tunable size**
The designer chooses the vocabulary size, typically somewhere between 30,000 and 250,000 tokens. Larger vocabularies compress text better but cost more memory.

As a rough rule of thumb for English, one subword token averages about four characters, or about three quarters of a word.

## Side-by-Side Comparison

The same short input shows how differently the four approaches behave. Take the text "I'm unhappy 🚀".

| Unit       | How it splits                    | Token count |
|------------|----------------------------------|-------------|
| Bytes      | 11 ASCII bytes + 4 for the emoji | 15          |
| Characters | I ' m space u n h a p p y space 🚀 | 13        |
| Words      | I'm / unhappy / 🚀               | 3           |
| Subwords   | I / 'm / un / happy / 🚀 (approx.) | about 5   |

And the broader properties:

| Property          | Characters | Bytes    | Words      | Subwords   |
|-------------------|------------|----------|------------|------------|
| Vocabulary size   | Large      | 256      | Millions   | 30k–250k   |
| Sequence length   | Long       | Longest  | Shortest   | Short      |
| Unknown tokens    | Rare       | Never    | Common     | Never*     |
| Meaning per token | Low        | Lowest   | High       | Medium–high|
| Handles new words | Yes        | Yes      | No         | Yes        |

*With byte fallback.

## The Core Trade-off

Choosing a unit is really choosing where to pay. A larger vocabulary makes the embedding table and the output layer bigger. The output layer is especially costly, because at every step the model scores every token in the vocabulary to pick the next one. A smaller vocabulary keeps those layers lean but produces longer sequences, which raises attention cost, fills the context window faster and slows generation, since output is produced one token at a time.

Subwords win because they balance both sides. Common text compresses into few tokens, keeping sequences short, while the vocabulary stays at a fixed, manageable size. Rare text degrades gracefully into smaller pieces instead of being lost.

The right vocabulary size also depends on the model. Large models can afford big vocabularies and benefit from the shorter sequences. Very small models, especially those running on limited hardware, often do better with a smaller vocabulary, because the embedding table can otherwise take up a large share of their total parameters.

## Key Terms

**Token**
The basic unit a model reads and writes. It may be a character, a byte, a word or a piece of a word.

**Token ID**
The integer assigned to a token. The model uses it to look up that token's learned vector.

**Vocabulary**
The complete set of tokens a tokenizer can produce, fixed when the tokenizer is trained.

**Code point**
A unique number Unicode assigns to each character, written in the form U+XXXX.

**UTF-8**
The dominant text encoding, which stores each code point using one to four bytes.

**Out-of-vocabulary (OOV)**
A word or symbol that a tokenizer cannot represent with its known tokens.

**Byte fallback**
A safety mechanism that encodes unknown characters as raw bytes so that no input is ever lost.

## Conclusion

Characters are flexible but produce long, low-meaning sequences. Bytes cover everything but make sequences even longer. Words are meaningful but collapse under rare words, typos and languages without spaces. Subwords combine the best properties of all three: short sequences for common text, a fixed vocabulary size and graceful handling of anything new.

That is why nearly every modern language model uses subword tokenization, often with bytes as a fallback underneath. Understanding this first choice makes everything that follows easier to understand, from how vocabularies are learned to why some text costs more tokens than other text.