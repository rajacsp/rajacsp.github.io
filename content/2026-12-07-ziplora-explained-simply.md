Title: ZipLoRA Explained Simply: How AI Can Draw Any Subject in Any Style
Date: 2026-12-07
Category: GenAI for Beginners
Tags: ZipLoRA, LoRA, Image Generation, Stable Diffusion, Personalization, Beginners
Slug: ziplora-explained-simply
Status: Published
Cover: image/2026-12-07-ziplora-explained-simply/1796525593820-opt.jpg

![1796525593820](image/2026-12-07-ziplora-explained-simply/1796525593820-opt.jpg)

Imagine you have a photo of your pet dog and a painting you love, maybe a watercolour or a bright sticker-style drawing. You ask an AI image tool to draw your dog in that exact painting style.

That sounds easy, but it's one of the trickier problems in AI image generation. In late 2023, a team from Google Research and the University of Illinois (UIUC) published a simple, clever fix and called it ZipLoRA.

This article explains what ZipLoRA is, why it was needed, and how it works, using plain words and everyday examples. You won't need any heavy maths.

## First, A Few Basic Ideas

Before we get to ZipLoRA, here are a few building blocks.

| Term                   | What It Means                                                                | Everyday Example                                                                      |
| ---------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Image Generation Model | An AI that draws pictures from text                                          | You type "a cat on a sofa" and get a picture                                          |
| SDXL                   | Stable Diffusion XL, the open model used in this paper                       | The "artist" doing the drawing                                                        |
| Personalization        | Teaching the AI about one specific thing using a few photos                  | Teaching it what YOUR dog looks like                                                  |
| LoRA                   | A small add-on file that holds new knowledge without changing the main model | A sticker on a laptop: the laptop stays the same, the sticker adds something personal |
| Subject                | The WHAT in the picture                                                      | Your dog, your teapot, your toy car                                                   |
| Style                  | The HOW of the picture                                                       | Watercolour, oil painting, 3D cartoon, flat sticker art                               |

In this paper, the team trains one LoRA for the subject and a separate LoRA for the style.

## The Problem: Two Add-ons Don't Mix Well

So now you have two small add-ons:

1. A subject LoRA that knows your dog.
2. A style LoRA that knows your favourite painting style.

The natural next step is to combine them. The simplest approach people tried was to add them together, like mixing two paints in a bowl. This is called a "direct merge."

The results were often disappointing. Sometimes the dog looked right but the style disappeared. Other times the style was perfect but the dog looked like some other dog, not yours. People had to keep adjusting "how much of each" by trial and error for every new pair.

Here is how the older approaches compare:

| Approach             | How It Works                                  | Main Problem                                               |
| -------------------- | --------------------------------------------- | ---------------------------------------------------------- |
| Direct Merge         | Add both LoRAs together                       | Subject or style often gets lost                           |
| Manual Weight Tuning | Try different mix amounts by hand             | Slow, needs guesswork, works on some pairs and not others  |
| Joint Training       | Train subject and style together from scratch | Takes a lot of time and memory, and you lose plug-and-play |

The ZipLoRA team asked a simple question: can we merge any subject LoRA with any style LoRA, quickly and reliably, without endless manual tweaking?

## Two Simple Discoveries

The team looked closely inside these LoRA add-ons and noticed two things.

**Discovery 1: Most of a LoRA Is Almost Empty**
Most of the numbers inside a LoRA are very close to zero. The team could switch off around 80 to 90 percent of the smallest values and the images still looked almost the same. Picture a big notebook where only a few pages have useful notes and the rest are nearly blank.

**Discovery 2: Overlap Causes Fights**
A LoRA is made of many columns. Think of them as little knobs. When a knob in the subject LoRA points the same way as a knob in the style LoRA, adding them together causes a clash and one of them loses. Knobs that point in different directions work side by side without trouble. It's like two people talking about the same topic at the same time and interrupting each other, while two people in different corners of a room can both be heard clearly.

| Discovery | What They Found                                | Why It Helps                                        |
| --------- | ---------------------------------------------- | --------------------------------------------------- |
| Sparsity  | 80 to 90 percent of LoRA values barely matter  | There's lots of free room to fit two LoRAs together |
| Overlap   | Columns pointing the same way clash when added | If we push them apart, both survive the merge       |

## The ZipLoRA Idea: A Smart Volume Mixer

Using these two discoveries, the team built ZipLoRA.

Instead of adding both LoRAs at one fixed amount, ZipLoRA gives every column (every knob) its own small volume control. One set of controls is for the subject and another set is for the style.

Every volume control starts at 1, which is exactly the same as a direct merge. ZipLoRA then slowly learns how to adjust each knob so that three goals are met:

| Goal             | What ZipLoRA Checks                                                      |
| ---------------- | ------------------------------------------------------------------------ |
| Keep the Subject | The merged model still draws your dog like the original subject LoRA did |
| Keep the Style   | The merged model still draws the style like the original style LoRA did  |
| Stop the Fights  | Subject knobs and style knobs stop pointing the same way                 |

Think of a sound engineer in a music studio. If a singer and a guitarist are loud at the same frequency, the song sounds muddy. The engineer adjusts many small sliders so both can be heard clearly. ZipLoRA does that job for AI add-ons.

The name fits, too. Like a zipper, ZipLoRA joins two sides neatly, tooth by tooth, without them crashing into each other.

## Why It Is Fast and Light

ZipLoRA doesn't retrain the big model or the two LoRAs. All three stay frozen, and the only thing it learns is the small set of volume controls. That makes a big difference:

| What We Measure   | ZipLoRA                              | Other Methods                                 |
| ----------------- | ------------------------------------ | --------------------------------------------- |
| Time on One GPU   | About 560 seconds (under 10 minutes) | About 3,500 to 5,000 seconds (1 to 1.5 hours) |
| Values to Learn   | About 1.6 million                    | About 180 million                             |
| GPU Memory Needed | About 21 GB                          | About 38 GB                                   |
| Storage Size      | About 6.5 MB                         | About 360 MB                                  |
| Learning Steps    | 100 at most                          | Many more                                     |

That is more than 100 times fewer values to learn and roughly 6 to 9 times faster.

## A Nice Surprise About Style

While doing this work, the team found that SDXL can learn a new art style from just ONE reference image. You don't need a big collection of paintings.

| What You Need          | How Much            |
| ---------------------- | ------------------- |
| Photos of Your Subject | About 4 to 5 images |
| Images of the Style    | Just 1 image        |

This makes ZipLoRA much more practical for everyday use.

## How Well Does It Work?

The team tested ZipLoRA in two ways.

**Human Opinion**
They asked 45 people to compare images from ZipLoRA with images from other methods. Here is how often people preferred ZipLoRA:

| Compared Against       | People Who Picked ZipLoRA |
| ---------------------- | ------------------------- |
| Direct Merge           | 82.7%                     |
| Joint Training         | 71.1%                     |
| StyleDrop + DreamBooth | 68.0%                     |
| Mix-of-Show            | 87.3%                     |
| Custom Diffusion       | 88.1%                     |

**Computer Scores**
They also used automatic scoring tools to check three things. Higher is better.

| What Is Checked                       | ZipLoRA | Best Other Method | Winner         |
| ------------------------------------- | ------- | ----------------- | -------------- |
| Does the subject look right?          | 0.420   | 0.394             | ZipLoRA        |
| Does the image match the text prompt? | 0.303   | 0.296             | ZipLoRA        |
| Does the style look right?            | 0.699   | 0.702             | About the same |

## Extra Things ZipLoRA Can Do

**Put the Subject in New Scenes**
You can ask for "my dog riding a bicycle" or "my teapot on the beach" and keep both the subject and the style.

**Control How Strong the Style Is**
A simple slider from 0 to 1 lets you choose anything from a light touch of style to a full makeover.

**Keep the Originals Working**
After merging, the model can still draw only the subject or only the style. Nothing is lost.

## Where It Falls Short

No method is perfect, and the authors were honest about the limits.

| Limitation                | What Happens                                                                                                                     |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Objects in Style Images   | If the style image has something like a cliff in it, the AI may treat the cliff as part of the style and add it to every picture |
| Only Two at a Time        | It merges one subject with one style. Mixing three or more is left for future work                                               |
| Works Best on SDXL        | Results are weaker on the older Stable Diffusion 1.5, which isn't good at learning style from one image                          |
| Scoring Tools Are Limited | Automatic scores miss small artistic details, so human opinion still matters                                                     |

## Why This Matters for GenAI Beginners

ZipLoRA teaches a lesson that goes beyond pictures. When you combine two pieces of AI knowledge, simply adding them can make them clash. A smarter way is to find where they overlap and gently separate them.

People now use the same thinking when they merge add-ons for language models, not just image models. If you are starting your GenAI journey, ZipLoRA is a good example of how a small, clever idea can save hours of computing time and give better results.

The key takeaway is that you don't always need a bigger model or more training. Sometimes you just need a better way to combine what you already have.

Source: Shah et al., "ZipLoRA: Any Subject in Any Style by Effectively Merging LoRAs", arXiv:2311.13600 (Google Research and UIUC, 2023).

Paper: [https://arxiv.org/pdf/2311.13600](https://arxiv.org/pdf/2311.13600)
