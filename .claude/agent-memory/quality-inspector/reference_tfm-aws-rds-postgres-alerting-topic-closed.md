---
name: tfm-aws-rds-postgres-alerting-topic-closed
description: The module's rds_alerts_sns_topic_arn output cannot be reused by an outside alarm — its policy scopes sns:Publish to an ArnLike list of the module's own nine alarm ARNs, so a foreign publish is silently denied.
metadata:
  type: reference
  repo: chat-retrieval
---

`alerting-sns-topic.tf` in `9fin/tfm-aws-rds-postgres` builds `aws_sns_topic.this`
(`"${var.service_name}-db-alerting"`) with a policy of two statements:

- `principals { type = "AWS", identifiers = ["*"] }` narrowed by
  `condition { test = "ArnLike", variable = "aws:SourceArn", values = compact([...]) }` — a
  **closed list of nine `try(aws_cloudwatch_metric_alarm.<name>[0].arn, null)` entries**, all the
  module's own alarms.
- A second statement allowing the `events.amazonaws.com` service principal.

**Consequence:** an alarm declared in the calling root that points `alarm_actions` at the module's
`rds_alerts_sns_topic_arn` output does **not** match `aws:SourceArn`, so the publish is denied —
and a denied SNS publish from CloudWatch is silent, so the alarm looks healthy while notifying
nobody. A root that needs its own alarms must create its own topic. Note the module's policy is
*stricter* than this repo's own convention: `terraform/chat/job_alerts.tf` grants
`cloudwatch.amazonaws.com` `sns:Publish` with **no** `aws:SourceArn`/`aws:SourceAccount`
condition, so both patterns exist in-house and the tighter one is the module's.

Two smaller details, useful when reviewing an SNS addition:

- The module carries `#trivy-ignore-reason: …` on the line **above** the
  `#trivy:ignore:AVD-AWS-0095`. That reason-line convention exists in 9fin modules even though
  `chat/job_alerts.tf` uses a bare ignore.
- `AVD-AWS-0095` ("topic does not have encryption enabled") **cannot** be fixed with
  `kms_master_key_id = "alias/aws/sns"` on a topic CloudWatch must publish to: the AWS-managed SNS
  key's policy can't be edited to grant the service principal `kms:GenerateDataKey*`/`kms:Decrypt`,
  so alarm notifications would fail. A real fix needs a CMK with a key policy for
  `cloudwatch.amazonaws.com` — which is why the suppression is defensible.

Related: [[tfm-aws-rds-postgres-ingress-model]],
[[tfm-aws-rds-postgres-parameter-group-facts]].
