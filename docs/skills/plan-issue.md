# plan-issue

Turns an abstract parent ticket into independently shippable sub-tickets with explicit dependencies, backed by a design spec from architect, creates them once every gate has passed, and returns the dispatch order to the caller without starting implementation.

Source: [`skills/plan-issue/SKILL.md`](../../skills/plan-issue/SKILL.md). How to read and regenerate these diagrams: [README](README.md).

Usage: `/plan-issue <parent-ticket-link>`

![plan-issue flow](plan-issue/plan.svg)
