# Diagram colour palette

**Colour mermaid nodes by the system that operates them, nothing else.** Paste the classes a diagram needs at
the top of its block and attach them with `:::`. Which sections carry a diagram is
[`rfc-sections.md`](rfc-sections.md)'s call; the block itself is [`rfc-layout.md`](rfc-layout.md)'s notation.

```
classDef aws     fill:#B35C00,stroke:#FF9900,color:#FFF  %% RDS, ElastiCache, S3, SSM, SQS, ECS, Lambda
classDef k8s     fill:#326CE5,stroke:#7BA7F0,color:#FFF  %% EKS workloads, Flux, Helm, External Secrets
classDef github  fill:#43484D,stroke:#8B949E,color:#FFF  %% repos, PRs, Actions
classDef elastic fill:#00706B,stroke:#00BFB3,color:#FFF  %% Elasticsearch, Kibana
classDef vendor  fill:#5B3E96,stroke:#9B7FD4,color:#FFF  %% Langfuse, ClickHouse Cloud, Sentry, SigNoz
```

- **9fin's own service stays unstyled** — default is the subject; the colours are the systems around it.
- **`fill` never without `color`** — Linear renders light *and* dark, so a fill picked against one background
  leaves contrast to chance on the other; these pairs clear 4.5:1 either way.
- **Colour means system ownership only.** Unresolved placement is a dashed edge plus the ⚠️ line, never a
  colour — two meanings in one encoding reads as neither.
- **A single-system diagram stays unstyled**; colour that distinguishes nothing is decoration.
- **`classDef`, not external styling** — mermaid stamps `!important` on its own rules. No `%%{init}%%` needed.
