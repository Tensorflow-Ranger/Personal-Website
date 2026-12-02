# Writing a new post

1. Create a file in `content/posts/`, e.g. `my-new-post.md` (the filename becomes the URL).
2. Start it with this header, then write the article underneath:

```
---
title: My New Post
date: 2026-12-05
summary: One sentence shown on the Writing page and in link previews.
tags: AI, Verification
draft: false
---

The first paragraph becomes the larger intro line.

## A section heading

Normal paragraphs, **bold**, *italic*, [links](https://example.com),
- bullet lists

> A pull quote
```

3. Run `python3 build.py`
4. Commit and push (`git add -A && git commit -m "New post" && git push`).

Notes
- `draft: true` adds "· Draft" next to the date. `published: false` hides the post entirely.
- Never edit `posts/*.html` or the list in `writing.html` by hand; `build.py` overwrites them.
- Link to another post with `[text](other-post-slug.html)`. Images: put them in the repo and use `![alt](../logos/pic.png)`.
