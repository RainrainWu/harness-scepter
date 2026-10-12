---
name: chat-retrieval-s3-trivy-baseline
description: The three trivy findings a deliberately SSE-S3, unversioned, unlogged S3 bucket raises in chat-retrieval, and which block each suppression must sit on
metadata:
  type: reference
  repo: chat-retrieval
---

`terraform_trivy` fires exactly three checks on a plain bucket with SSE-S3 encryption, no
versioning and no server access logging. Trivy attributes a finding to a *block*, so a directive
above `aws_s3_bucket` does not cover the encryption one:

| Check | Directive goes above |
| --- | --- |
| `AVD-AWS-0089` (LOW, logging disabled) | `resource "aws_s3_bucket"` |
| `AVD-AWS-0090` (MEDIUM, versioning disabled) | same block |
| `AVD-AWS-0132` (HIGH, no customer-managed key) | `aws_s3_bucket_server_side_encryption_configuration` |

One `# trivy:ignore:AVD-…` per check; stacked lines on one block work, and a
`#trivy-ignore-reason:` line above them does not break the attachment. Both spaced
(`# trivy:ignore:`, `terraform/langfuse`) and unspaced (`#trivy:ignore:`, `terraform/agents-agentcore`)
forms exist — match the file you are in.
Having `aws_s3_bucket_public_access_block` and `aws_s3_bucket_ownership_controls` present is what
keeps the public-access checks quiet.

Add suppressions only after the gate reports them — a pre-emptive guess covers a check that never
fires and reads as noise in review. Rain wants a reason line on any suppression covering an
*audit* control, stating only what you can establish; leave an open decision in the README's Known
Gaps rather than inventing a justification.

Related: [[chat-retrieval-worktree-precommit]].
