# refine-rfc

Drafts an RFC from requirements, revises one from review comments, or reviews someone else's design document, has architect do the analysis with the design spec as the source of truth, and returns drafts to the caller without ever changing the original document.

Source: [`skills/refine-rfc/SKILL.md`](../../skills/refine-rfc/SKILL.md). How to read and regenerate these diagrams: [README](README.md).

Usage: `/refine-rfc draft <requirements-link> | revise <rfc-link> | review <doc-link>`

## draft

![refine-rfc draft flow](refine-rfc/draft.svg)

## revise

![refine-rfc revise flow](refine-rfc/revise.svg)

## review

![refine-rfc review flow](refine-rfc/review.svg)
