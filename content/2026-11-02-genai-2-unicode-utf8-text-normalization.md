Title: GenAI-2: Unicode, UTF-8 and Text Normalization: The Hidden Layer Beneath Every Token
Date: 2026-11-02
Category: Generative AI
Tags: GenAISeries, Tokenization, Unicode, UTF-8, Normalization, LLM
Slug: genai-2-unicode-utf8-text-normalization
Status: Published
Cover: image/2026-11-02-genai-2-unicode-utf8-text-normalization/1797780603675-opt.jpg

![1797780603675](image/2026-11-02-genai-2-unicode-utf8-text-normalization/1797780603675-opt.jpg)

GenAI Series, Part 2: before a language model can split text into tokens, the text itself has to become numbers. This article explains how that happens, and why two strings that look identical can still be different to a machine.

Most discussions of tokenization start with algorithms that build vocabularies. But a tokenizer never sees letters. It sees numbers that stand for letters. Before any splitting happens, three questions must already be answered: which number represents each character, how those numbers are stored as bytes, and what to do when two pieces of text look the same but are stored differently. The answers come from Unicode, UTF-8 and text normalization. Getting them wrong means the same word can turn into different tokens, quietly hurting search, training and model behaviour.

## Three Layers Before Tokenization

**Unicode**
Decides which number represents each character.

**UTF-8**
Decides how those numbers are written as bytes in memory and files.

**Normalization**
Decides which form wins when the same visible text can be stored in more than one way.

## Unicode: One Number per Character

Unicode is a universal catalogue that gives every character in every writing system a unique number called a code point. Code points are written in hexadecimal with a "U+" prefix.

| Character | Code point | Name |
|-----------|------------|------|
| A         | U+0041     | Latin capital letter A |
| é         | U+00E9     | Latin small letter e with acute |
| €         | U+20AC     | Euro sign |
| 中        | U+4E2D     | CJK ideograph meaning "middle" |
| 🚀        | U+1F680    | Rocket |

The Unicode code space runs from U+0000 to U+10FFFF, which gives just over 1.1 million possible slots. These are divided into 17 planes of 65,536 code points each. Plane 0, the Basic Multilingual Plane, holds most of the world's living scripts. Plane 1 holds emoji, historic scripts and many mathematical symbols. Only around 160,000 slots are assigned so far, leaving room for future additions.

The key point is that Unicode only answers "which number". It says nothing about how that number is stored. That is the job of an encoding.

## UTF-8: Turning Numbers into Bytes

Several encodings exist. UTF-32 always uses four bytes per character, which is simple but wasteful. UTF-16 uses two or four bytes and is common inside some operating systems and programming languages. UTF-8 uses between one and four bytes, and it has become the dominant encoding of the web and of modern text processing.

UTF-8 packs a code point into bytes using a fixed bit pattern:

| Code point range    | Bytes | Pattern |
|---------------------|-------|---------|
| U+0000 to U+007F    | 1     | 0xxxxxxx |
| U+0080 to U+07FF    | 2     | 110xxxxx 10xxxxxx |
| U+0800 to U+FFFF    | 3     | 1110xxxx 10xxxxxx 10xxxxxx |
| U+10000 to U+10FFFF | 4     | 11110xxx 10xxxxxx 10xxxxxx 10xxxxxx |

The leading bits of the first byte announce how many bytes follow, and every continuation byte begins with "10".

A worked example makes this concrete. The euro sign is U+20AC. In binary that is 0010 0000 1010 1100. It falls in the three-byte range, so the 16 bits are split into groups of four, six and six: 0010, 000010 and 101100. Placed into the template, they become 11100010, 10000010 and 10101100, which is E2 82 AC in hexadecimal. One visible symbol, three bytes.

**ASCII compatibility**
Plain English text written decades ago is already valid UTF-8, byte for byte.

**Self-synchronization**
Because continuation bytes always start with "10", a program can jump into the middle of a file and find the next character boundary.

**No byte-order problem**
Unlike UTF-16, UTF-8 has no big-endian or little-endian variants to confuse.

**Size varies by script**
Basic Latin text costs one byte per character. Accented Latin, Greek, Cyrillic, Arabic and Hebrew cost two. Most Asian scripts cost three. Emoji cost four. This difference later affects how many tokens different languages need.

## Code Points Are Not What You See

What a reader perceives as a single character is called a grapheme cluster, and it can be built from several code points.

| What you see | Code points | UTF-8 bytes |
|--------------|-------------|-------------|
| é (precomposed) | 1 | 2 |
| é (e + combining accent) | 2 | 3 |
| 🇨🇦 (flag) | 2 regional indicators | 8 |
| 👍🏽 (thumbs up, skin tone) | 2 | 8 |
| 👨‍👩‍👧 (family) | 5, including two joiners | 18 |

The family emoji is a good illustration. It looks like one symbol, has five code points and occupies 18 bytes. So "length" has at least three different meanings: graphemes, code points and bytes. Tokenizers work with code points or bytes, never graphemes. This is one reason language models sometimes struggle with tasks like counting letters or reversing words.

## Text Normalization: Same Look, Different Bytes

Unicode often allows one visible result to be stored in more than one way. The letter "é" can be a single precomposed code point, U+00E9, or the plain letter "e" followed by a combining acute accent, U+0301. Both render identically on screen. To a computer, they are different strings that will not match in a comparison, a search or a tokenizer.

Normalization solves this by converting text into one agreed form. Unicode defines two kinds of equivalence.

**Canonical equivalence**
Two sequences represent exactly the same character, only stored differently. The two forms of "é" are canonically equivalent.

**Compatibility equivalence**
Two sequences mean roughly the same thing but differ in appearance or formatting. The "ﬁ" ligature and the letters "fi" are compatibility equivalents, as are a full-width "Ａ" and a normal "A", or a superscript "²" and a normal "2".

From these, Unicode defines four normalization forms:

| Form | What it does | Example |
|------|--------------|---------|
| NFC  | Canonical composition | e + accent becomes é |
| NFD  | Canonical decomposition | é becomes e + accent |
| NFKC | Compatibility, then composition | ﬁ becomes fi, x² becomes x2 |
| NFKD | Compatibility, then decomposition | ① becomes 1 |

The trade-off is important. NFC and NFD never change meaning, so they are safe defaults. NFKC and NFKD are aggressive and can destroy information. Turning "x²" into "x2" breaks a mathematical expression, and flattening special characters can damage code, formulas and specialised text.

## Other Cleanup Steps

Beyond the formal Unicode forms, text pipelines often apply extra cleanup.

**Lowercasing**
Reduces vocabulary size but loses distinctions such as "Apple" the company and "apple" the fruit.

**Accent stripping**
Turns "café" into "cafe". Convenient for search, harmful for languages where accents change meaning.

**Whitespace handling**
Standardises non-breaking spaces, tabs, repeated spaces and different line-ending styles.

**Invisible characters**
Removes zero-width spaces and byte-order marks. Care is needed, because some invisible joiners carry real meaning in emoji and in several writing systems.

**Control characters**
Usually removed, since they rarely carry useful content.

## What Normalization Does Not Fix

Some characters look identical but are genuinely different letters. The Latin "a" (U+0061) and the Cyrillic "а" (U+0430) are visually indistinguishable, yet no normalization form merges them. These lookalikes, called homoglyphs or confusables, are used in phishing domains, filter evasion and prompt-injection attempts. Catching them requires separate confusable detection, not normalization.

## Why This Matters for Language Models

**Duplicate tokens**
Without normalization, the same visible word can be stored two ways and tokenized two ways. The model wastes vocabulary space and splits its learning across both versions.

**Training and inference must match**
If text is normalized one way during training and another way at inference, the model receives inputs that look slightly unfamiliar, and quality drops without any visible error.

**Lossless round-trips**
Many modern tokenizers avoid normalization altogether so that decoding the tokens always reproduces the original text exactly. Aggressive normalization breaks that guarantee.

**Split characters when streaming**
Byte-based tokenizers can place half of a multi-byte character in one token and the rest in the next. Printing tokens one at a time then produces a replacement symbol, "�", until the character is complete. Streaming systems must buffer incomplete bytes before displaying them.

**Retrieval mismatches**
If documents are indexed in one normalization form and queries arrive in another, exact-match and keyword search silently miss obvious results. Applying NFC to both sides is a simple, often overlooked fix.

## Key Terms

**Code point**
The unique number Unicode assigns to a character, written as U+XXXX.

**Plane**
One of 17 blocks of 65,536 code points that make up the Unicode code space.

**UTF-8**
A variable-length encoding that stores each code point in one to four bytes.

**Grapheme cluster**
What a reader perceives as a single character, which may contain several code points.

**Combining mark**
A code point, such as an accent, that attaches to the character before it.

**Normalization form**
A standard way of rewriting text so that equivalent strings share one representation.

**Homoglyph**
A character that looks like another but has a different code point.

## Conclusion

Unicode gives every character a number, UTF-8 turns that number into bytes, and normalization makes sure equivalent text ends up with the same bytes. Together they form the invisible foundation that every tokenizer stands on. Most problems in this layer fail silently: nothing crashes, but searches miss, tokens multiply and models see slightly unfamiliar input.

A few habits prevent most of the trouble. Normalize consistently, usually with NFC. Avoid compatibility forms for code, mathematics and specialised text. Never strip meaningful invisible characters. Buffer partial bytes when streaming. And remember that the same visible text can have more than one length, depending on whether you count graphemes, code points or bytes.

With text reliably turned into consistent bytes, the next step is turning those units into token IDs and the vectors a model actually computes with.