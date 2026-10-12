---
name: chat-retrieval-secret-handling
description: Adding a secret to chat-retrieval is a two-repo change invisible from inside the repo - the SSM parameter shell is declared in aws-ssm-parameters, the value is populated out of band, and IAM comes from terraform_remote_state outputs.
metadata:
  type: reference
  repo: chat-retrieval
---

Three steps across two repos; nothing about step 1 or 2 is visible from inside `chat-retrieval`.

1. **Declare the shell in `aws-ssm-parameters`**, not here — a key in the
   `chat_retrieval_parameters` local of `terraform/ssm-classic/service-chat-retrieval.tf`. That map
   feeds `tfm-aws-ssm-parameters`, which owns the parameter, the KMS CMK and the key policy.
   `key_service_roles` is a list of IAM role-ARN **wildcards** (`role/chat*`, `role/agents*`, …) —
   a new workload with a new role prefix needs a line added there or its decrypt calls fail.
2. **Populate the value out of band.** No Terraform resource ever holds the plaintext, so secrets
   never enter git or `config.tfvars`. This is why a connection string built from RDS outputs is
   still hand-copied rather than composed in HCL.
3. **Consume it here.** Read with `data "aws_ssm_parameter"` in `__data.tf`, reference the ARN in
   the ECS container definition's `secrets` block, and grant access by pulling
   `data.terraform_remote_state.ssm.outputs.chat_retrieval_parameter_arns` and `…_kms_key_arn` into
   the task policy. Grant via the remote-state output, never by hand-writing the parameter ARN.

Secrets Manager appears only where a paved-road module puts it there itself (e.g.
`tfm-aws-rds-postgres` writing `${service_name}/rds/master`); it is not this repo's mechanism for
application secrets. See [[tfm-rds-postgres-traps]].
