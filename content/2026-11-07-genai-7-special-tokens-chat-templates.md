Title: GenAI-7: Special Tokens and Chat Templates: How a Model Knows Who Is Speaking
Date: 2026-11-07
Category: Generative AI
Tags: GenAISeries, Tokenization, SpecialTokens, ChatTemplates, LLM, PromptEngineering
Slug: genai-7-special-tokens-chat-templates
Cover: image/2026-11-07-genai-7-special-tokens-chat-templates/1797781413598-opt.jpg

![1797781413598](image/2026-11-07-genai-7-special-tokens-chat-templates/1797781413598-opt.jpg)

GenAI Series, Part 7: a conversation with an AI assistant looks structured on screen, but the model only ever sees one long sequence of tokens. This article explains the special tokens and chat templates that turn a conversation into that sequence, and the quiet bugs that appear when they are wrong.

Most tokens represent text: words, pieces of words, punctuation and spaces. A small set of tokens represent something else entirely. They are control signals that tell a model where a sequence begins, where it ends, who is speaking and when to stop. These special tokens, together with the chat templates that arrange them, are what turn a general text predictor into a model that can hold a conversation.

## What Makes a Token Special

**Never split**
A tokenizer matches special tokens before any normal splitting happens, so each one stays whole.

**One ID each**
Every special token has exactly one ID, usually placed at the end of the vocabulary.

**Learned meaning**
The model learns what each special token means during training, just as it learns ordinary words.

If an end-of-text marker were treated as normal text, it might be broken into seven ordinary pieces: brackets, a vertical bar and fragments of words. As a special token, it becomes a single, unambiguous signal.

## The Main Kinds of Special Token

### Sequence Boundaries

**Beginning of sequence (BOS)**
Marks where an input starts.

**End of sequence (EOS)**
Marks where it ends, and tells the model to stop generating.

The end token matters most. A model only stops writing when it predicts this token. A model that never learned to predict it will keep generating until it hits a length limit.

### Padding

When several sequences are processed together in a batch, shorter ones are filled out with padding tokens so they all have the same length. An accompanying attention mask tells the model to ignore those positions.

| Sequence | Tokens | Attention mask |
|----------|--------|----------------|
| "Hi there" | 17, 42, PAD, PAD | 1, 1, 0, 0 |
| "How are you?" | 88, 12, 55, 9 | 1, 1, 1, 1 |

Many generative models have no dedicated padding token, so the end-of-sequence token is often reused for padding.

### Unknown

Older tokenizers include an unknown token for anything they cannot represent. Byte-level tokenizers never need one.

### Structure Tokens in Encoder Models

Encoder models designed for classification and search use their own structural tokens.

**Classification token**
Placed at the start. Its final vector summarises the input for classification tasks.

**Separator token**
Divides one sentence from another when a model compares two texts.

**Mask token**
Hides a word during training, so the model learns to predict it from context.

### Tokens in Modern Generative Models

| Purpose | What the tokens mark |
|---------|---------------------|
| Chat roles | The start of a system, user or assistant message |
| End of turn | The end of one speaker's message |
| Reasoning | The start and end of a model's internal thinking |
| Tool use | A call to an external tool and its result |
| Images and audio | Placeholders later replaced by visual or audio features |
| Fill-in-the-middle | Code before the cursor, code after it and the gap to fill |

**Reserved tokens**
Many vocabularies set aside hundreds of unused special token slots. They allow new control tokens to be added during fine-tuning without resizing the model. The catch is that unused tokens are untrained, so they behave unpredictably until they are taught a meaning.

## Chat Templates

### The Problem They Solve

A conversation is structured data: a list of messages, each with a role and some content. A language model can only read one flat sequence of tokens. A chat template is the recipe that flattens the conversation into that sequence, using the exact layout the model saw during fine-tuning.

Every model family has its own template, and using the wrong one degrades quality even though nothing visibly breaks.

### Four Common Styles

**Header style**
Each message begins with a start-of-header token, the role name as plain text, an end-of-header token and two line breaks. The message ends with an end-of-turn token. The whole conversation begins with a beginning-of-text token.

A rendered example looks like this:

<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are helpful.<|eot_id|><|start_header_id|>user<|end_header_id|>

Hi<|eot_id|><|start_header_id|>assistant<|end_header_id|>

**Start-and-end style**
Each message is wrapped between a start token followed by the role, and an end token. A rendered example:

<|im_start|>system
You are helpful.<|im_end|>
<|im_start|>user
Hi<|im_end|>
<|im_start|>assistant

**Plain-text marker style**
Some earlier templates marked instructions with bracketed words written as ordinary text, such as "[INST]". Because these markers were normal text, they were split into several ordinary tokens, and a single extra space could change how they were tokenized. Later versions of such formats moved their markers into real special tokens.

**Turn style with a model role**
Some families wrap each turn in start-of-turn and end-of-turn tokens and call the assistant role "model" instead of "assistant". Some versions have no separate system role, so system instructions are merged into the first user message.

| Style | Role marker | End of turn | System role |
|-------|-------------|-------------|-------------|
| Header | Header tokens around the role name | End-of-turn token | Yes |
| Start-and-end | Start token plus role | End token | Yes |
| Plain-text markers | Bracketed text | End-of-sequence token | Text markers |
| Turn with model role | Start-of-turn plus role | End-of-turn token | Often merged into user |

### The Generation Prompt

At the end of the examples above, there is an assistant header with nothing after it. This is the generation prompt. It tells the model that it is now its turn to speak. It should be added when asking a model for a reply and left out when preparing training data.

### Stop Tokens

The software running the model must stop generation on the right token. In many chat models, each turn ends with an end-of-turn token rather than the general end-of-text token. Early runtimes that only watched for end-of-text allowed some chat models to keep writing past the end of their answer. Modern configurations often list several valid stop tokens.

## Special Tokens in Training

**Loss masking**
During chat fine-tuning, the model should learn to write assistant replies, not to predict user messages. Tokens in system and user messages are therefore excluded from the training loss, and only the assistant's tokens are trained.

**Include the end-of-turn token**
The token that closes each assistant reply must stay in the loss. That is how the model learns when to stop.

**Packing**
To use hardware efficiently, several short examples are often packed into one long sequence, separated by end tokens. Without careful masking, examples can see each other and leak information during training.

## Security: Special-Token Injection

If user-supplied text containing special-token strings is interpreted as real special tokens, a user can forge parts of the conversation. For example, someone could type an end-of-message marker followed by a start-of-system marker and fake instructions. If those strings become real control tokens, the model sees what looks like a genuine system message written by the user.

**Treat user text as text**
User content should be tokenized with special-token recognition turned off, or with special strings escaped or removed.

**Template first, then tokenize**
Build the conversation as structured messages and apply the template, rather than gluing strings together by hand.

## Common Bugs

Each of these fails silently: the model still answers, just worse.

**Double beginning token**
The template adds a beginning-of-text token and the tokenizer adds another.

**Wrong template**
Answers become vaguer, wander off topic or fail to stop.

**Whitespace drift**
One line break instead of two, or a missing space after a role name, changes the tokens.

**Padding equals end token**
If padding reuses the end token and all padding is masked from training, the real end token may be masked too, and the model never learns to stop.

**Base model with a chat template**
A base model never learned the template, so it tends to continue the text instead of answering it.

**Ignoring template overhead**
Every message adds several template tokens. Across hundreds of messages in an automated workflow, this adds up in both context and cost.

## Key Terms

**Special token**
A token that carries a control signal rather than ordinary text.

**BOS and EOS**
Tokens that mark the beginning and end of a sequence.

**Attention mask**
A list that tells the model which positions to read and which to ignore.

**Chat template**
The recipe that turns a list of messages into one token sequence.

**Generation prompt**
An empty assistant header that signals the model's turn to reply.

**Loss masking**
Excluding some tokens from the training objective, so the model learns only the intended outputs.

**Special-token injection**
An attack in which user text is mistaken for real control tokens.

## Conclusion

Special tokens are a small part of any vocabulary, but they carry the structure of every conversation: where it starts, who is speaking, where each turn ends and when to stop. Chat templates arrange those tokens in the exact pattern a model learned during training. When the template matches, the model behaves as designed. When it does not, quality drops quietly, with no error to warn anyone.

A few habits prevent most problems. Use each model's own template, avoid duplicate beginning tokens, keep end-of-turn tokens in training, configure the right stop tokens and never let user text become control tokens. The next part of this series looks at vocabulary size, and the trade-offs that decide whether a model's vocabulary should hold 32,000 tokens or 256,000.