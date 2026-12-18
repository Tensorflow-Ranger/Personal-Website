---
title: Bandits, Context, and Anime Recommendations
date: 2026-12-17
summary: What bandits learn from rewards, how context changes the problem, and where my anime recommender fits.
tags: Machine learning, Recommendations
draft: false
---

A recommendation system has to make a choice with incomplete information. Bandits offer one way to think about that choice: try an option, observe the reward, and use what you learn to make better choices later.

## The multi-armed bandit

Imagine four slot machines. Each pull gives a reward of either zero or one, and we want to find the machine with the highest expected reward.

| Machine | Rewards observed | Average reward |
| --- | --- | ---: |
| 1 | 1, 0, 1, 0 | 0.50 |
| 2 | 0, 0, 0, 0 | 0.00 |
| 3 | 0, 1, 0, 0 | 0.25 |
| 4 | 0, 1, 1, 1 | 0.75 |

In these trials, machine 4 has the highest **estimated** average reward. We can represent the true expected reward for an action (a) as:

\[
Q(a) = \mathbb{E}[R \mid A=a]
\]

The estimate from a small sample is uncertain, though. Four pulls do not prove machine 4 is truly best. A bandit algorithm has to balance **exploitation**—choosing the action that currently looks best—with **exploration**—trying other actions to learn more. Simply choosing the largest observed average every time can miss a better option.

This is called a *bandit* because each choice reveals a limited amount: we see the reward for the machine we pulled, but not what the other machines would have paid on that same pull.

## What context adds

A contextual bandit gets information about the situation before choosing an action. It estimates the expected reward for an action given both the context (x) and the action (a):

\[
Q(x,a) = \mathbb{E}[R \mid X=x, A=a]
\]

For example, suppose machines have colors and past observations suggest red machines tend to pay more. If color is useful and the algorithm learns that relationship, it can use the color as context when estimating the reward of a machine it has seen less often.

Context does not magically tell us how an unseen machine will behave. The system needs useful features and a model that can generalize from them. If color has no relationship to rewards, it should not help. And in many recommendation settings, the candidate items are already known; the challenge is choosing which one to show in a particular context, then learning from the response.

## Where my anime recommender fits

In my anime recommender, I compare a candidate anime with anime the user has already rated. The basic idea is item-item collaborative filtering:

1. For a rated anime and a candidate anime, find users who rated both.
2. Represent each anime with its ratings from those shared users.
3. Use cosine similarity between the rating vectors to estimate how similarly the pair is rated.
4. Give the candidate a score based on its similarity to the anime the user rated, weighted by that user's rating. Combine contributions across the user's rated anime.

In rough form, a candidate's score can be thought of as a weighted sum:

\[
\text{score}(c) = \sum_{i \in I_u} \text{similarity}(i,c) \times \text{rating}(u,i)
\]

Here, (I_u) is the set of anime rated by user (u), and (c) is a candidate anime. The exact implementation may also need to account for rating scales, negative or low ratings, and how much data supports each similarity.

This is a way to rank candidates from historical rating patterns. On its own, it is not a contextual bandit: it does not necessarily choose what to show, observe a new response, and update its future choices. To make it contextual and feedback-driven, the system would need to use information about the user or situation, select an anime to recommend, observe a reward such as a click or rating, and use that feedback to improve later selections.

So the connection is a useful one, but the terms describe different parts of the problem. Collaborative filtering estimates which anime may suit a user from patterns in ratings. A contextual bandit adds a decision loop that learns from the outcomes of recommendations.
