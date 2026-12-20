Title: GenAI-10: Multilingual Tokenization: Why the Same Meaning Costs Different Amounts
Date: 2026-11-10
Category: Generative AI
Tags: GenAISeries, Tokenization, Multilingual, Fairness, LLM, NLP
Slug: genai-10-multilingual-tokenization
Cover: image/2026-11-10-genai-10-multilingual-tokenization/1797782195383-opt.jpg

![1797782195383](image/2026-11-10-genai-10-multilingual-tokenization/1797782195383-opt.jpg)

GenAI Series, Part 10: a tokenizer is trained once and then has to serve every language its model meets. This article explains why some languages need far more tokens than others for the same meaning, what that costs and how modern tokenizers reduce the gap.

There are more than 7,000 languages in the world and more than 160 scripts in Unicode, yet the text used to train language models is heavily skewed towards a handful of languages, with English dominant. Because a tokenizer compresses only what it saw during training, the same sentence can cost very different numbers of tokens depending on the language it is written in. This gap is often called the language tax or token tax, and it affects cost, speed, context and quality.

## Five Causes of the Language Tax

These causes are separate, and they stack on top of each other.

### Data Imbalance

Byte Pair Encoding and similar algorithms merge the most frequent pairs of symbols. If most of the training text is English, most of the merges build English words. Languages with less training text receive fewer merges, so their words stay split into many small pieces.

### Byte Cost of Each Script

Even before any merges, scripts start with different costs in UTF-8.

| Bytes per character | Scripts |
|---------------------|---------|
| 1 | Basic Latin, as used in English |
| 2 | Accented Latin, Greek, Cyrillic, Arabic, Hebrew |
| 3 | Most South Asian scripts, Thai, Chinese, Japanese, Korean |
| 4 | Emoji and rare or historic scripts |

A byte-level tokenizer with no merges for a three-byte script spends three tokens on every character before doing anything clever.

### Word Structure

Some languages build long words by attaching many suffixes to a root. These are called agglutinative languages, and they include Finnish, Turkish, Hungarian and Korean.

| Finnish | Meaning |
|---------|---------|
| talo | house |
| talossa | in the house |
| talosta | from the house |
| talostani | from my house |

A single Turkish word, "evlerimizden", means "from our houses". Each root can appear in a huge number of forms, and no vocabulary can hold them all, so they get split.

### Script Features

| Feature | Where it appears | Problem it creates |
|---------|------------------|--------------------|
| No spaces between words | Chinese, Japanese, Thai | Word boundaries are invisible |
| Combining marks | South Asian scripts, accented Latin | One visible letter can be several code points |
| Invisible joining characters | Several South Asian scripts, emoji | Characters with no width carry meaning |
| Diacritics | Vietnamese and others | Different storage forms produce different tokens |
| Optional vowel marks | Arabic, Hebrew | The same word can be written two ways |

### English-Shaped Pre-Tokenization

This is the subtlest cause. Many tokenizers split text into chunks before merging, using pattern rules that group runs of letters together. But in Unicode, vowel signs and many accents are classified as marks, not letters. A pattern that only groups letters will cut a word apart wherever a mark appears.

The effect is easy to see even in English. If "naïve" is stored with a separate combining diaeresis, a letters-only rule splits it into "nai", the mark and "ve". In scripts where nearly every syllable carries a vowel sign, almost every word is broken into fragments. Because merges can never cross chunk boundaries, no amount of training data can repair this. Only a better rule can.

**The fix**
Newer pre-tokenization patterns treat marks as part of letters, so words stay whole and can be merged properly.

## Measuring the Gap

| Metric | Meaning | Ideal value |
|--------|---------|-------------|
| Fertility | Average tokens per word | Close to 1 |
| Parity | Tokens in a language ÷ tokens in English, for the same translated text | Close to 1 |
| Bytes per token | How well text is compressed | Higher is better |
| Continued-word rate | Share of words split into two or more tokens | Lower is better |
| Normalized sequence length | Tokens from one tokenizer ÷ tokens from a baseline | Lower is better |

Comparisons only make sense on parallel text, meaning the same content translated into each language. A widely used benchmark provides professionally translated sentences in about 200 languages for exactly this purpose.

**What research has found**
A 2023 study found gaps of up to about 15 times between languages on some tokenizers. A 2026 study of the languages of India found that even on a recent, well-designed tokenizer, most of them still cost between 1.6 and 2.6 times as much as English, with several widely used open tokenizers ranging from 3 to 9 times.

## What the Gap Costs

| Effect | Reason |
|--------|--------|
| Higher prices | Usage is billed per token |
| Less usable context | Fewer real words fit in the same window |
| Slower replies | Output is generated one token at a time |
| Lower quality | Meaning is spread across fragments, so the model learns less per word |
| Unfair access | Speakers of under-served languages pay more for weaker results |

If a language needs three times as many tokens as English for the same meaning, a 128,000-token window holds about a third as much text, and both cost and generation time roughly triple.

## How the Gap Is Reduced

### Larger Vocabularies with Balanced Data

This is the most effective fix. Multilingual models use large vocabularies, often 200,000 to 256,000 tokens, so each script gets its own whole-word pieces. When one major provider introduced a much larger tokenizer in 2024, independent measurements showed token counts falling by roughly 70 to 80 per cent for several South Asian languages compared with its previous tokenizer.

### Temperature Sampling

If a tokenizer is trained on raw data, the dominant language wins nearly every merge. Temperature sampling rebalances the mix. Each language is sampled in proportion to its data size raised to a power below one, often 0.3.

| | Raw data | Sampled with power 0.3 |
|-|----------|------------------------|
| English to smaller language ratio | 100 to 1 | About 4 to 1 |

A language that made up about 1 per cent of the mix now makes up about 20 per cent, giving it a fair share of merges.

### Script-Aware Pre-Tokenization

Treating marks as part of letters, and keeping meaningful invisible joining characters inside words, lets merges work on whole words in every script.

### Vocabulary Extension and Continued Training

An existing model can be adapted by adding language-specific tokens, resizing its embedding table and training further on text in that language. Community projects have done exactly this, for example adding around 20,000 Chinese tokens to an English-focused open model, and others adding around 16,000 tokens for individual South Asian languages.

**Step 1: Train**
Build a tokenizer on text in the target language.

**Step 2: Merge**
Add its new tokens to the existing vocabulary.

**Step 3: Initialise**
Start each new token's vector as the average of the old pieces it replaces.

**Step 4: Continue training**
Train further on text in the target language so the new tokens learn their meaning.

### Byte-Level and Tokenizer-Free Models

Models that work directly on bytes treat every byte equally. This is fairer per byte, but scripts that need three bytes per character still produce longer sequences, so the gap narrows without disappearing.

### Language-Specific Tokenizers

Models built mainly for one region or language family often train their own tokenizers on that data, and they frequently outperform general-purpose tokenizers for those languages.

## Special Cases

**Chinese and Japanese**
With no spaces and thousands of common characters, these languages need large vocabularies and tokenizers that do not rely on spaces to find words.

**Code-mixing**
Real users mix languages in one sentence, as in Hinglish, Taglish or Spanglish. Romanised text written in Latin letters is cheap to tokenize, but models often understand it less well because it is rarer and spelled inconsistently in training data.

**Normalization traps**
Vietnamese text can change token counts completely depending on whether accents are stored combined or separate. Invisible joining characters in some scripts should never be stripped. Normalizing consistently before tokenizing and indexing prevents many silent mismatches.

## Practical Rules

**Measure on real user text**
A model that is cheap in English can be expensive in another language.

**Normalize consistently**
Apply the same normalization at ingestion, indexing and query time.

**Check pre-tokenization**
If marks split words apart, the tokenizer is handicapped whatever its vocabulary size.

**Budget context per language**
The same window holds far fewer words in some languages.

**Build carefully**
Use temperature-sampled data, mark-aware pattern rules, a large enough vocabulary and byte fallback.

**Train new tokens properly**
Initialise them from existing pieces and continue training, rather than adding them and hoping.

**Test mixed and romanised input**
That is how many real users write.

## Key Terms

**Language tax**
The extra tokens, cost and time some languages need for the same meaning.

**Fertility**
The average number of tokens per word.

**Parity**
A language's token count divided by English's for the same translated text.

**Agglutinative language**
A language that builds words by attaching many suffixes to a root.

**Temperature sampling**
Rebalancing training data so smaller languages get a fairer share.

**Code-mixing**
Combining two or more languages in a single sentence.

## Conclusion

The language tax comes from several sources at once: skewed training data, uneven byte costs, rich word structure, script features and pre-tokenization rules designed around English. Together they can make the same meaning several times more expensive in one language than another, with real consequences for cost, speed, context and quality.

The gap is shrinking. Larger vocabularies, balanced training data, mark-aware pattern rules and targeted vocabulary extension have all made modern tokenizers far fairer than earlier ones. But the only reliable way to know how a tokenizer treats a language is to measure it on parallel text. The next part of this series turns to two other kinds of content that tokenizers handle awkwardly: code and numbers.