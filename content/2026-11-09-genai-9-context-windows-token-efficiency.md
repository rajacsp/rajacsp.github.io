Title: GenAI-9: Context Windows and Token Efficiency: Making Every Token Count
Date: 2026-11-09
Category: Generative AI
Tags: GenAISeries, Tokenization, ContextWindow, Efficiency, LLM, PromptEngineering
Slug: genai-9-context-windows-token-efficiency
Cover: image/2026-11-09-genai-9-context-windows-token-efficiency/1797781989259-opt.jpg

![1797781989259](image/2026-11-09-genai-9-context-windows-token-efficiency/1797781989259-opt.jpg)

GenAI Series, Part 9: every language model has a limit on how much it can read at once. This article explains what fills that limit, why it exists, why a large window is not always a useful one and how to fit more meaning into fewer tokens.

A context window is the maximum number of tokens a model can work with in a single pass. It acts as the model's working memory. Anything outside the window does not exist for the model. Because the limit is counted in tokens rather than words or pages, everything covered so far in this series, from how text is split to how large the vocabulary is, decides how much real content actually fits.

## What Fills the Window

People often think of the context window as the space for their question. In practice, many things share it.

**System instructions**
Rules, persona and guidance that shape the model's behaviour.

**Tool definitions**
Descriptions of the functions a model can call, often written as structured schemas.

**Conversation history**
Every earlier message, which grows with each turn.

**Retrieved documents**
Passages pulled in from a search or knowledge base.

**Files and images**
Converted into tokens before the model sees them.

**Reasoning tokens**
Internal thinking that some models produce before answering.

**The output**
The reply being generated, which must also fit.

## Why the Window Is Limited

Three costs grow as the sequence length, n, increases.

### Attention Grows with the Square of Length

Every token attends to every earlier token, producing an n × n grid of scores for each attention head in each layer.

| Sequence length | Attention scores per head per layer |
|-----------------|-------------------------------------|
| 4,096 | About 16.8 million |
| 8,192 | About 67 million |
| 131,072 | About 17.2 billion |

Moving from 8,000 to 128,000 tokens makes the sequence 16 times longer but the attention work about 256 times larger. Modern implementations avoid storing the full grid in memory, but the computation still grows with the square.

### Memory Grows with Length

Models store attention data for earlier tokens in a key-value cache. A typical 8-billion-parameter model needs about 128 KB per token.

| Context length | Cache for one conversation |
|----------------|----------------------------|
| 8,000 tokens | About 1 GB |
| 32,000 tokens | About 4 GB |
| 128,000 tokens | About 16 GB |

At the longest length, the cache for a single conversation can be larger than the model's own weights. That is why long-context serving is expensive: memory limits how many users one machine can handle.

### Position Training

A model reliably understands only the positions it saw during training. Beyond that range, quality collapses unless the model has been specially extended.

## How Windows Grew

| Period | Typical context window |
|--------|------------------------|
| 2019 | About 1,000 tokens |
| 2020 | About 2,000 tokens |
| 2023 | 4,000 to 200,000 tokens |
| 2024 onward | 128,000 tokens to over 1 million |

Several techniques made this growth possible.

**Position scaling**
Stretching the model's position encoding so it covers more tokens than it was originally trained on.

**Long-context training**
Extra training on long documents after the main training run.

**Shared key-value heads**
Letting several attention heads share stored data, which can shrink the cache by four times or more.

**Sliding-window attention**
Letting each token attend only to a fixed number of recent tokens.

**Cache compression**
Storing the key-value cache at lower precision so more tokens fit.

## Advertised versus Effective Context

A model that accepts 128,000 tokens does not necessarily use 128,000 tokens well.

**Lost in the middle**
A 2023 study found that models use information at the start and end of a long context best, and often miss facts placed in the middle. Plotted against position, recall forms a U shape.

**Harder benchmarks**
Simple tests that hide one sentence in a long document and ask the model to find it measure retrieval, not reasoning. A 2024 benchmark added harder tasks, such as tracking several facts or following chains of references, and found that many models' effective context was much shorter than advertised.

The advertised window is a ceiling, not a promise. The only reliable test is your own task at your real lengths.

## Measuring Token Efficiency

Token efficiency is how much meaning each token carries.

| Metric | Meaning | Typical English value |
|--------|---------|-----------------------|
| Characters per token | Higher is better | About 4 |
| Bytes per token | Higher is better, and fair across scripts | About 4 |
| Tokens per word | Lower is better | About 1.3 |
| Words per token | Higher is better | About 0.75 |

**The language tax**
The same meaning can need several times more tokens in some languages than in English, and research has found gaps of up to about 15 times on some tokenizers. If a language needs three times the tokens, a 128,000-token window holds about a third as much text, and processing costs and generation time roughly triple.

## Where the Tokens Go

Here is an illustrative budget for an assistant with tools and a 128,000-token window.

| Item | Tokens | Notes |
|------|--------|-------|
| System instructions | 2,000 | Rules and guidance |
| Tool definitions | 6,000 | Twenty tools at about 300 each |
| Retrieved passages | 8,000 | Ten passages at about 800 each |
| Conversation history | 30,000 | Grows every turn |
| Reasoning | 10,000 | If the model thinks before answering |
| Output reserve | 8,000 | Room left for the reply |
| Total | 64,000 | Half the window, before any large document |

Three items are easy to overlook. Tool definitions are sent with every request. Reasoning tokens count towards both context and cost. And if the input fills the window completely, there is no room left for the answer.

## The Hidden Quadratic in Multi-Step Workflows

Automated workflows that call a model repeatedly usually resend the full history at every step. If each step adds k tokens, step number i sends about i × k tokens, and the total grows with the square of the number of steps.

Total tokens sent ≈ k × N × (N + 1) ÷ 2

With 20 steps adding 2,000 tokens each, the final context is 40,000 tokens, but the total sent is 2,000 × 210, or 420,000 tokens. That is more than ten times the final size. Doubling the number of steps roughly quadruples the bill.

## Techniques for Saving Tokens

**Use compact formats**
Structured data with repeated field names on every record is expensive. For tables, comma-separated rows state each field name once. Remove indentation from structured data, convert web pages to plain text or lightweight markup, and use short field names in structured outputs.

**Retrieve instead of stuffing**
Send the few best passages, not the whole document, and remove overlapping passages.

**Manage history**
Keep only the most recent turns, replace older turns with a short running summary and trim long tool results to the lines that matter.

**Order prompts for caching**
Many systems can reuse stored attention data for a prefix that has not changed, making repeated input faster and cheaper. Put stable content first, such as system instructions, tool definitions and reference documents, and place changing content, such as history and the latest message, last. Anything that changes near the top, even a timestamp, breaks the reuse for everything after it.

**Place key information at the edges**
Put instructions near the start and the actual question near the end, with the most important evidence close to either edge.

**Control the output**
Output tokens are produced one at a time, so they are slower and often priced higher than input. Set a maximum length and ask for the format and length you need.

**Count before sending**
Measure prompts with the target model's own tokenizer and enforce a budget for each step.

## Long Context or Retrieval?

| Long context works best when | Retrieval works best when |
|------------------------------|---------------------------|
| The document must be read as a whole | The collection is larger than any window |
| Reasoning needs everything at once | Only a few passages matter per question |
| Each document gets few questions | Many questions run over the same collection |
| Cost and speed are acceptable | Cost per query must stay low |

A common pattern combines both: retrieval finds the right sections, and long context reads those sections in full.

## Practical Rules

**Budget with a margin**
Plan for the window minus the output reserve minus a safety margin, never the full limit.

**Count with the right tokenizer**
Estimating by word count fails badly for code, structured data and many languages.

**Test at real lengths**
Check quality on your own task at the lengths you will actually use.

**Keep stable content first**
This allows prefix reuse and lowers cost.

**Watch repeated calls**
Costs in multi-step workflows grow with the square of the number of steps.

**Log usage**
Record input, reused, output and reasoning tokens for every request.

## Key Terms

**Context window**
The maximum number of tokens a model can process in one pass.

**Key-value cache**
Stored attention data for earlier tokens, kept so it need not be recomputed.

**Effective context**
The length over which a model actually performs well, often shorter than its limit.

**Output reserve**
Space deliberately left in the window for the model's reply.

**Prefix caching**
Reusing stored work for the unchanged beginning of a prompt.

**Token efficiency**
How much meaning each token carries.

## Conclusion

A context window is a shared, limited budget. Instructions, tools, history, documents, reasoning and the answer itself all compete for the same space, and the costs of using that space grow quickly, with attention rising by the square of length and memory rising steadily with every token. A large advertised window also does not guarantee that the model uses all of it well.

The most efficient systems treat tokens as a resource to manage. They measure with the right tokenizer, use compact formats, retrieve rather than stuff, keep stable content first and watch for repeated history in multi-step workflows. The next part of this series looks at multilingual tokenization, and why the same meaning can cost very different amounts in different languages.