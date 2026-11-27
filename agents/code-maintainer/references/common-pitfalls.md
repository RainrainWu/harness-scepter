# Common pitfalls

- Fixing symptoms instead of causes.
- Over-engineering: abstractions, options and configuration nobody asked for.
- Swallowing errors, or catching broad exceptions that hide real failures.
- Retrying or skipping flaky tests instead of fixing them.
- Silencing a checker with a suppression comment instead of fixing the code.
- Assuming a data format without checking real examples.
- Changing shared code without checking its other consumers.
- Trusting a green build that never exercised the change.
