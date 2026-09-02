---
name: feedback-prefer-official-docs-over-account-probing
description: "For AWS service/region/model availability questions, read the official AWS docs rather than brute-force probing multiple 9fin accounts"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 2d904d57-6506-4600-a087-c52846eb2611
  modified: 2026-08-24T13:03:16.205Z
---

When a question is "is X available in region Y", check the official AWS documentation (model cards, regional-availability tables, pricing page) instead of looping `nine aws exec` across accounts and regions to see what answers.

**Why:** On 2026-08-24, while checking GLM 5 Bedrock availability, an org SCP (`p-wdtx0vg3`, org `o-1bhfg5p42a`) denied all API calls in eu-north-1 / eu-west-2 / eu-central-1. Rain interrupted a loop probing `production`, `staging`, and `core-platform-prod` for the same regions and said "check official doc with all eu regions". Probing is slow, triggers permission prompts, and an SCP deny tells you nothing about what AWS actually offers — the docs did, and they contradicted the conclusion I'd drawn from the denies.

**How to apply:** Use live AWS reads to establish *our* access and *our* config (what the SCP blocks, what quotas we hold, what's deployed). Use AWS docs to establish *AWS's* offering (which regions, which models, what price). Don't substitute one for the other. Per-model region tables live at `docs.aws.amazon.com/bedrock/latest/userguide/model-card-<provider>-<model>.html`. Related: [[general-instructions-and-constraints]] on never running cloud-mutating commands.
