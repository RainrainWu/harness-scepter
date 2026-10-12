---
name: eks-staging-pod-identity-standard
description: EKS Pod Identity (not IRSA) is the platform standard for granting AWS permissions to eks-staging workloads, and because the association is an AWS-side resource a workload can provision its whole credential path from its own Terraform root.
metadata:
  type: reference
---

`eks-staging` (eu-west-1, account `422697756335`) runs the `eks-pod-identity-agent` addon, with one
`aws_eks_pod_identity_association` per platform addon (16 files in `module-pod-identity/` as of
2026-10-12: external-secrets, karpenter, flux, alb-controller, cert-manager, cilium, renovate, …). Their
roles trust `Principal: {Service: pods.eks.amazonaws.com}` with `sts:AssumeRole` + `sts:TagSession`.
An IAM OIDC provider for the cluster also exists, so IRSA is technically possible — but nothing
uses it. **Prefer Pod Identity.**

The platform pattern is `9fin/infra-tf` `terraform/eks-clusters/module-pod-identity/<addon>.tf`,
one `terraform-aws-modules/eks-pod-identity/aws` block per workload.

Two properties that decide design choices:

- The association is an **AWS-side** resource keyed on (cluster, namespace, service account).
  Unlike IRSA it needs **no Kubernetes annotation**, so a workload's whole credential path can be
  provisioned from that workload's own Terraform root without touching any GitOps repo.
- `infra-tf/module-pod-identity` is scoped to cluster **addons** (it takes a `clusters` list).
  Product workloads can legitimately declare their own module block in their own repo instead —
  `github-deploy` is not denied `iam:CreateRole` or `eks:*`.

Note GitHub code search returns zero results for the GitOps repos even on control terms; inspect
the git tree instead of trusting search.

Related: [[github-deploy-role-iam-deny]], [[k8s-flux-conventions-and-gate]]
