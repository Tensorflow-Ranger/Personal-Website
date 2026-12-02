---
title: Humans Are the Bottleneck
date: 2026-11-11
summary: Code review got us here. It won't get us to what comes next.
tags: Verification, AI
draft: true
---

AI is super capable, but it isn't reliable. Something has to close that gap.

So far, that something has been us. Code review, supervision, a person reading the output and deciding whether to trust it. This works while AI produces work at a pace people can keep up with.

## The math stopped working

A model can produce in minutes what a reviewer needs hours to read carefully. As capability grows, the gap widens, and the human becomes the slowest step in the pipeline. Either we throttle the machine to our speed, or we skim and hope.

> Reliability that depends on a person reading every line is reliability that doesn't scale.

## What replaces it

Autonomous verification: checks that judge the quality of the work without a human in the loop. Where we can state exactly what "correct" means, formal verification. Where we can't, carefully chosen proxy metrics. People stay in charge of deciding what to verify. The machines do the checking.

More on the first of those in [Proofs Are Cheaper Now](proofs-are-cheaper-now.html).
