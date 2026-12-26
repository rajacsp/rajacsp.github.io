Title: RSIBench: Can AI Agents Improve Their Own Harnesses?
Date: 2026-12-27
Category: Agentic AI
Tags: AgenticAI, RSIBench, AgentHarness, SelfImprovement, LLMEvaluation, AIResearch
Slug: rsibench-can-ai-agents-improve-their-own-harnesses
Status: published
Cover: image/2026-12-27-rsibench-can-ai-agents-improve-their-own-harnesses/1798307557585-opt.jpg

![1798307557585](image/2026-12-27-rsibench-can-ai-agents-improve-their-own-harnesses/1798307557585-opt.jpg)

When an AI agent fails at a task, the usual reaction is to blame the model. We wait for the next release, switch providers, or start planning a fine-tune. But a model never works alone. Around it sits a layer of prompts, tools, loops and memory rules that decides what the model sees, what it can do and when it is allowed to stop.

That layer is called the harness, and today it is mostly written by humans. A December 2026 preprint, RSIBench, asks what happens when the agent rewrites it instead. The project is led by Yuxuan Zhang, with collaborators from the University of British Columbia, the Vector Institute, the University of Waterloo and other institutions.

The short answer is that agents can do it. The longer answer is more useful, because it shows where self-improvement works, where it stalls and how easily it can fool us.

## What Is Being Improved

RSI stands for recursive self-improvement, the idea that a system can improve itself, then use the improved version to make the next improvement. The phrase usually brings to mind a model rewriting its own weights. This paper studies something narrower and easier to test. The weights stay frozen, and only the code and instructions around the model can change.

Every model begins with the same open-source harness, called Pi, which is divided into 18 editable modules. A few terms make the rest of the article easier to follow.

**Harness**
Everything around the model that turns it into an agent.
It includes prompts, skills, the control loop, context handling and tool execution.

**Trajectory**
The full record of one attempt at a task.
It shows each step the agent took, which makes it the raw evidence for finding failures.

**Held-out Tasks**
Tasks the agent never uses while improving itself.
They show whether an improvement is general or only fits the training examples.

**RSI Lift**
The held-out score of the final harness minus that of the starting harness.
A positive number means the self-edits helped on unseen work.

## How the Loop Works

Each run has five rounds. The agent attempts a set of training tasks, studies its own trajectories and proposes a change to the harness. The modified harness must build and launch before it is scored on the training tasks.

A gate then decides whether the change survives. The average training score must rise, at least two tasks must improve, and no task that was fully solved before can collapse. If the change passes, the new harness becomes the starting point for the next round. If it fails, the old one stays.

The benchmark has 100 tasks, split evenly between training and held-out sets. They cover four domains: terminal work, environment learning, software engineering and science. Seven models were tested, with one run for each model in each domain, giving 28 runs in total.

## What the Results Show

All seven models finished with a positive overall lift. The average gain was 3.75 percentage points, but the spread was wide.

**Claude Opus 5**
Gained 8.33 points, moving from 36.42 to 44.75.
It improved in all four domains, with the largest gain, 12.50 points, in software engineering.

**Kimi K3**
Gained 7.05 points, the second-best result.
Its reported cost per held-out task was about $58, against about $294 for Opus 5.

**The Middle Group**
GLM-5.3 gained 3.44 points, DeepSeek V4 Pro 2.67 and Claude Opus 4.8 2.44.
These are useful gains, but small enough that their order should not be taken as final.

**The GPT Models**
GPT-5.6-Sol gained 1.78 points and GPT-5.5 gained 0.55.
GPT-5.5 also lost 8.33 points on science, a drop that its overall average hides.

One more finding stands out. A model's starting score had almost no relationship with how much it improved. Being good at the tasks and being good at improving the system that does the tasks appear to be different abilities.

## Most Ideas Did Not Survive

The agents produced 140 proposals across the 28 runs, and only 32 were accepted. That is an acceptance rate of about 23 percent. More than three out of four self-improvement ideas failed to prove themselves.

The recursive part was rarer still. In only 8 of the 28 runs did an agent successfully build on its own earlier accepted change. Of those 8, 7 improved on held-out tasks. That is encouraging, but it is a small sample.

The researchers also ran two longer experiments of 30 rounds on terminal tasks. In both, nothing was accepted in the final 26 rounds. Part of the reason is the gate itself. Once the training score is high, there is little room to improve and plenty of room to break something that already works. More rounds did not mean more progress.

## Fix the Loop Before the Prompt

When an agent misbehaves, the quickest response is to add another line to the system prompt. The study suggests looking deeper. Edits to execution modules, such as the agent loop, the coding session and the tool runtime, were linked with more consistent held-out gains than prompt-only edits.

Two cases show the difference clearly.

**The Review That Worked**
Opus 5 added a step that reopens a coding session once, before finishing, to check the work against each original requirement.
Held-out software engineering passes rose from 16 of 24 to 19 of 24.

**The Advice That Did Not**
GPT-5.5 added a prompt guideline telling itself to check the meaning of its output, not just the file structure.
Training passes on science rose from 4 to 6 out of 36, but held-out passes fell from 4 to 1.

The first change altered what the system does. The second only asked the model to behave better. In one failed science task, the agent checked the structure of its file, announced that its validation had passed, and was then marked wrong by the external evaluator.

This does not mean prompts are useless. When edits were limited to the prompt module on terminal tasks, Opus 5 gained 15.56 points. DeepSeek V4 Pro, under the same restriction, lost 4.44. No single module helped every model tested, so a harness tuned for one model should not be assumed to suit another.

## When a Better Score Misleads

The most valuable lesson may be about measurement. In one additional run, GPT-5.5 changed how its shell tool handled a missing exit code. The training score rose from 33 to 35 passes out of 45, so the gate accepted the edit.

A closer look showed that the new code had been triggered in only 1 of those 45 training attempts, and never on the task it was meant to fix. The improvement was probably mostly noise. On held-out tasks, the score fell from 25 passes to 22.

Anyone who has tuned an agent will recognize this trap. We change something, the number goes up, and we credit the change. Without checking that the new behaviour actually ran, we may be celebrating luck.

## Reasons for Caution

The authors are open about the limits of their work, and these limits matter.

**One Run Each**
Each model and domain pair was searched only once.
Opus 5's starting terminal score alone ranged from 33.33 to 66.67 across repeated runs.

**Small Test Sets**
Each domain has between 8 and 15 held-out tasks.
A few lucky or unlucky attempts can move a score noticeably.

**No Fixed Proposer**
The study did not compare against an unchanged harness proposing all the edits.
It therefore cannot fully separate recursive improvement from ordinary trial and error.

That last point deserves attention. The results show that agents can find better harnesses. They do not yet prove that the improved harness was the reason later improvements were found.

## What Builders Can Take Away

You do not need a research lab to use these ideas. The same discipline works for a small team running one agent in production.

**Read the Failures**
Save full trajectories and study them before changing anything.
The cause is often a skipped check or an early stop, not a lack of intelligence.

**Put Rules in Code**
If a step must always happen, build it into the control flow.
A prompt can request a check, while code can require it.

**Keep a Private Exam**
Hold back a set of tasks that never influences your changes.
Review results by domain as well, because averages can hide losses.

**Confirm the Cause**
Check that your new logic actually ran in the cases that improved.
If it did not, treat the gain as unproven.

## Closing Thoughts

RSIBench does not show an AI system racing away through endless self-improvement. It shows something more ordinary: agents that study their mistakes,