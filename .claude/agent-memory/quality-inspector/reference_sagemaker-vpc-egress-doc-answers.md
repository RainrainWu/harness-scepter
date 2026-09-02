---
name: sagemaker-vpc-egress-doc-answers
description: The AWS doc pages that settle "what egress does a VPC-attached SageMaker endpoint/training job actually need" - network isolation still routes artefact downloads through your ENIs, ECR pull and DNS do not.
metadata:
  type: reference
---

Recurring review question at 9fin (chat-retrieval `open_weight_model`/`rerank`, document-extraction):
someone narrows or widens a SageMaker ENI security group and nobody can prove what breaks.
These pages answer it without a cloud call, and a bot reviewer has already been wrong about it once.

- **Isolation does not idle the ENIs.** `dg/mkt-algo-model-internet-free.html`, section *Network
  isolation with a VPC*: "the download and upload of customer data and model artifacts are routed
  through your VPC subnet" while the container stays cut off. So egress rules on the model SG are
  load-bearing for the platform-side S3 fetch — a claim that "nothing traverses these ENIs" is wrong.
- **ECR image pull is platform-side.** `dg/train-vpc.html`: "You don't need to specify the subnet for
  the container … SageMaker AI automatically pulls the training container image from Amazon ECR."
  Only `ImageConfig.RepositoryAccessMode = "Vpc"` (private registry,
  `dg/your-algorithms-containers-inference-private.html`) crosses your VPC. Neither `host-vpc.html`
  nor `train-vpc.html` asks for an ECR or CloudWatch Logs endpoint — **S3 gateway endpoint only**.
- **DNS can never be the culprit.** `vpc/latest/userguide/AmazonDNS-concepts.html`, *Rules and
  considerations*: "You cannot filter traffic to or from the Amazon DNS server using network ACLs or
  security groups." A 443-only egress rule does not break name resolution.
- **S3 managed prefix list.** Weight 1 (`working-with-aws-managed-prefix-lists.html`), so no SG rule
  quota concern, and it holds S3's regional public ranges — it matches whether the packet exits via
  the gateway endpoint or via NAT, so the rule does not actually depend on the gateway endpoint
  existing. `egress` + `prefix_list_ids` + tcp/443 is the provider's own documented example in
  `website/docs/r/security_group_rule.html.markdown`.
- **`cloudwatch:PutMetricData` namespace conditions.** The API reference only says you *should not*
  use an `AWS/`-prefixed namespace; it is not rejected. So an `AWS/SageMaker` value in a
  `cloudwatch:namespace` condition is inert-but-harmless, not an apply-time error.

Related: [[chat-retrieval-qa-harness-limits]] — tflint here has no AWS ruleset and nothing runs
`terraform validate`, so provider-schema questions like these must be settled from the docs by hand.
