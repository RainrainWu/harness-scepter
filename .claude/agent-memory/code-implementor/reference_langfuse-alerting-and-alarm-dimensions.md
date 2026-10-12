---
name: langfuse-alerting-and-alarm-dimensions
description: tfm-aws-rds-postgres' alerts SNS topic silently drops caller-declared alarms (ArnLike on a closed alarm list), and ElastiCache per-node alarms must use count, not for_each over member_clusters
metadata:
  type: reference
  repo: chat-retrieval
---

**1. Don't wire a caller's alarm to `module.<rds>.rds_alerts_sns_topic_arn`.** In
`tfm-aws-rds-postgres` (`alerting-sns-topic.tf`, unchanged through v1.10.6 as of 2026-10-12) the topic policy has two statements:
`sns:Publish` for `AWS:*` conditioned `ArnLike aws:SourceArn` on a `compact([...])` list of the
module's *own* alarm ARNs, and one for `events.amazonaws.com`. Nothing allows
`cloudwatch.amazonaws.com` generally, so an alarm declared in the caller root matches no value and
**fires to nobody, silently**. A caller-side `aws_sns_topic_policy` is not a fix — it is
authoritative per topic and fights the module's forever. Give the alarm its own topic
(`aws_sns_topic` + `aws_iam_policy_document` for `cloudwatch.amazonaws.com` + `aws_sns_topic_policy`),
as `terraform/chat/job_alerts.tf` does. `AVD-AWS-0095` fires on the new topic; the repo's accepted
answer is the inherited `# trivy:ignore:AVD-AWS-0095`, because CloudWatch cannot publish to a topic
encrypted with `alias/aws/sns`.

**2. `for_each = toset(aws_elasticache_replication_group.x.member_clusters)` will not plan.**
`member_clusters` is unknown until apply and `for_each` keys must be known at plan time. Use
`count = var.<num_cache_clusters>` and index inside the body —
`tolist(...member_clusters)[count.index]` — since only the meta-argument must be known. `tolist`
on a string set is lexicographic and ElastiCache's `-001`/`-002` names sort in node order, so the
indices are stable without hardcoding the naming convention.

`DatabaseMemoryUsagePercentage` is dimensioned `CacheClusterId` (per node); AWS documents no
`ReplicationGroupId` variant of it.

Related: [[langfuse-cache-naming-tiers]], [[langfuse-ingress-and-bootstrap-policy]].
