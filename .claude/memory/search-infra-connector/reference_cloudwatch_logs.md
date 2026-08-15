---
name: cloudwatch-logs
description: Pointer to the staging/prod CloudWatch log group, region, and account for the ECS ingestion consumer
type: reference
originSessionId: 64de89b6-092b-4e42-8e87-9ba9f7b5d37f
---
The ECS consumer's CloudWatch log group follows the `tfm-aws-ecs-app` module convention `/aws/ecs/<service>/<service>`.

- Staging log group: `/aws/ecs/es-ingestion-consumer/es-ingestion-consumer`
- Region: `eu-west-1` (NOT us-east-1 — the staging MCP defaults to us-east-1, which returns nothing)
- AWS account: `422697756335`
- Retention: 14 days
- Service name comes from `local.ecs_consumer_service_name` in `terraform/document_ingestion_infra/__locals.tf`

Use the `mcp__cloudwatch-staging__*` (or `-production__*`) tools with `region="eu-west-1"`. Prod likely follows the same `/aws/ecs/es-ingestion-consumer/es-ingestion-consumer` path — verify with `describe_log_groups` before querying.
