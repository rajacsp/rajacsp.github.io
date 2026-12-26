Title: JEPA Is the New Sheriff in AI Town, I Guess
Date: 2026-12-26
Category: Artificial Intelligence
Tags: JEPA, LLM, World Models, Yann LeCun, AMI Labs, V-JEPA 2, Robotics
Slug: jepa-is-the-new-sheriff-in-ai-town-i-guess
Cover: image/2026-12-26-jepa-is-the-new-sheriff-in-ai-town-i-guess/1798306100417-opt.jpg
Status: published

![1798306100417](image/2026-12-26-jepa-is-the-new-sheriff-in-ai-town-i-guess/1798306100417-opt.jpg)

On December 13, 2026, a first-year PhD student at Zhejiang University named Junhan Sun posted a short message on X. He said he had completely solved JEPA and would open-source the work. Yann LeCun, the scientist who proposed JEPA, replied with a pair of eyes and nothing else.

The post travelled quickly, and an old question came back with it: are large language models a dead end? The short answer is no. The longer answer is more interesting, because JEPA is a serious idea with real results, and most of those results have little to do with the viral post.

## Two Different Bets

**Large Language Models**
An LLM learns by predicting the next token in a sequence. Repeat that over a huge body of text and the model picks up grammar, facts, code and a useful amount of reasoning.

**JEPA**
JEPA stands for Joint Embedding Predictive Architecture, which LeCun proposed in 2022. It hides part of the input and predicts the meaning of the missing part, not the missing part itself.

**Embedding**
An embedding is a list of numbers that represents what something means. Two photos of the same dog should land close together, even if their pixels are very different.

The difference sounds small, but it changes what the model spends its effort on. An LLM must commit to an exact token. A JEPA only has to get the idea right.

## Why LeCun Wants Another Path

LeCun's argument starts with data. Text is a thin description of the world, written by people who already understand it. Nobody writes down that a cup falls when it is pushed off a table, because every reader knows. A child learns this by watching.

The obvious fix is to train on video and predict the next frame. The trouble is that the real world is full of details nobody can predict. Think of a tree on a windy day. No model can say where each leaf will be in one second, and no useful decision depends on it. A model that predicts every pixel wastes effort on those leaves.

JEPA avoids this by predicting in embedding space. It can represent "a tree moving in the wind" and ignore the rest.

## How JEPA Works

**Context Encoder**
This part looks at the visible portion of the input. It turns that portion into an embedding.

**Target Encoder**
This part looks at the hidden portion during training. Its embedding becomes the answer the model must reach.

**Predictor**
This part takes the context embedding and guesses the target embedding. The training error is the distance between the guess and the answer.

**The Collapse Problem**
There is an easy way to cheat. If the encoders give every input the same embedding, every prediction is perfect and the model has learned nothing.

**The Usual Safeguards**
One approach makes the target encoder a slowly updated copy of the context encoder. Another adds mathematical rules that force embeddings to stay spread out.

Collapse is the main reason JEPA training has a reputation for being delicate. It is also why the phrase "solved JEPA" caught so much attention.

## The Family So Far

**I-JEPA (2023)**
The image version. It hides blocks of a picture and predicts their embeddings from the blocks that remain.

**V-JEPA (2024)**
The video version. It applies the same idea across time as well as space.

**V-JEPA 2 (June 2025)**
A 1.2-billion-parameter model from Meta, trained on more than one million hours of video. A version tuned on less than 62 hours of robot footage was then used to plan robot actions.

**LLM-JEPA (September 2025)**
A training method that adds a JEPA objective to a normal language model. The model can still generate text.

**VL-JEPA (December 2025)**
A 1.6-billion-parameter vision-language model. It predicts the embedding of an answer and only decodes it into words when needed.

## What the Results Show

V-JEPA 2 has the strongest practical story. Meta reported success rates of 65 to 80 percent on pick-and-place tasks, with new objects in environments the robot had not seen before. Planning each action took about 16 seconds, compared with about four minutes for Nvidia's Cosmos, a world model that generates video. These are Meta's own numbers, and the speed comparison covers one rival model.

LLM-JEPA beat standard training in its authors' experiments. The cost was roughly three times the training compute, which the authors name as its main drawback. Better results at triple the price is a trade, not a free win.

VL-JEPA was compared with a token-generating model using the same vision encoder and the same training data. It performed better with half the trainable parameters. That is a promising sign for efficiency, although it comes from one paper.

## The 109M vs 72B Headline

You may have seen the claim that a JEPA with 109 million parameters beat a 72-billion-parameter model. Some explainers call it unverified. The paper does exist. Randall Balestriero and Yann LeCun posted it to arXiv on October 29, 2026.

The headline still needs care. The test measured how closely a text model's internal representations line up with those of an image model. On that test the small JEPA scored .184, and Qwen2.5-72B scored .154.

That is a striking result for a model about 660 times smaller. It does not mean the small model can write, code, reason or chat better than Qwen. It was never tested for that. I also found no independent replication so far.

## Has JEPA Been Solved?

Not in any way that others can check. Trackers following the claim had found no paper, code, weights or benchmark tied to the December 13 post as of December 19, and I found nothing newer.

Two details are worth knowing before you judge the story.

**Sun Has Real Work Behind Him**
He co-authored two JEPA papers in 2026, INTACT and SADL, and both have public code. They came before the viral post and do not prove it.

**Watch for Lookalike Code**
A GitHub repository called open_solved_jepa appeared soon after the post. Its own page says it is unofficial and has no link to Sun.

There is also a fair objection to the wording. JEPA is a family of architectures, not a single puzzle with one answer. Someone could fix collapse, or make training much cheaper, and there would still be plenty left to do.

## The Money Behind the Idea

LeCun left Meta in late 2025 and founded AMI Labs, short for Advanced Machine Intelligence, in Paris. In March 2026 the company raised 1.03 billion US dollars at a pre-money valuation of 3.5 billion. It was reported as the largest seed round in European history.

The company has published research, but a model tracker checked in early December listed no public release. Investors are funding a long research bet, not buying into a finished product.

## What Is Supported and What Is Not

**Well Supported**
JEPA models can learn useful representations from images and video without labels. Several papers, with public code, back this up.

**Early Evidence**
JEPA can speed up robot planning and may make some vision and language systems more efficient. These results mostly come from the teams that built the models.

**Not Shown Yet**
No JEPA system has matched leading LLMs at writing, general reasoning or conversation. Nobody outside Sun's circle can test the claim that JEPA is solved.

## So, Is This the End of LLMs?

No. The two approaches are good at different things. LLMs work with language, code and knowledge that people have already written down. JEPA-style world models aim at motion, physics, cause and effect, and planning.

The likely future is a mix of both. A home robot could use a language model to understand "clear the table" and a world model to work out how to lift a glass without breaking it. LLM-JEPA and VL-JEPA already point in this direction, since both combine the two ideas.

## What to Watch in 2027

**A Release from Sun**
Code and weights would let other labs test the claim. Independent reproduction matters more than the announcement.

**A First Model from AMI Labs**
A public model would show what a billion dollars of world-model research looks like in practice.

**A Win on a Language Benchmark**
If a JEPA system beats a strong LLM on a recognized language test, the debate changes. Until then, talk of replacement is early.

JEPA does not need to kill LLMs to matter. If it gives machines a working sense of the physical world, that will be achievement enough.

## Sources


- V-JEPA 2 - [https://arxiv.org/abs/2506.09985](https://arxiv.org/abs/2506.09985)
- LLM-JEPA - [https://arxiv.org/abs/2509.14252](https://arxiv.org/abs/2509.14252)
- VL-JEPA - [https://arxiv.org/abs/2512.10942](https://arxiv.org/abs/2512.10942)
- 109M text JEPA - [https://arxiv.org/abs/2610.39302](https://arxiv.org/abs/2610.39302)
- AMI Labs funding - [https://techcrunch.com/2026/03/09/yann-lecuns-ami-labs-raises-1-03-billion-to-build-world-models/](https://techcrunch.com/2026/03/09/yann-lecuns-ami-labs-raises-1-03-billion-to-build-world-models/)
- Sun's claim, status - [https://jepasolved.com/junhan-sun-jepa-claim](https://jepasolved.com/junhan-sun-jepa-claim)
- Original article - [https://kaaviyasri-varshini.gitbook.io/mylearning/jepa-vs-llms-is-this-the-end-of-large-language-models](https://kaaviyasri-varshini.gitbook.io/mylearning/jepa-vs-llms-is-this-the-end-of-large-language-models)