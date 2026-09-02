---
name: xray-otlp-endpoint-iam-contract
description: IAM actions and account prerequisite required to export OTel spans to the AWS X-Ray OTLP /v1/traces endpoint (CloudWatch Transaction Search)
metadata:
  type: reference
---

Exporting OTel spans to the X-Ray OTLP endpoint `https://xray.<region>.amazonaws.com/v1/traces` (SigV4, service `xray`) requires:

- **IAM actions: `xray:PutTraceSegments` + `xray:PutTelemetryRecords`** — equivalent to the managed policy `AWSXrayWriteOnlyPolicy`. This is per the official AWS doc (CloudWatch-OTLP-UsingADOT) and aws-samples/sample-otel-cloudwatch-no-collector. There is **no** `xray:PutSpans` / `xray:PutSpansForIndexing` requirement for the OTLP endpoint — that is a common but incorrect assumption. If a reviewer claims the OTLP endpoint needs PutSpans, push back with the doc.
- **Account prerequisite: CloudWatch Transaction Search must be enabled** before spans are accepted; otherwise the endpoint rejects spans regardless of IAM. This is an account-level setting, not managed by per-service IAM/Terraform — verify separately.
- Spans land in a fixed `aws/spans` CloudWatch log group. The `x-aws-log-group` header belongs to the *logs* OTLP endpoint (`logs.<region>…/v1/logs`), not the X-Ray traces endpoint.

Source: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-OTLP-UsingADOT.html
