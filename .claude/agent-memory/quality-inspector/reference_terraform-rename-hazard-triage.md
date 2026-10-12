---
name: terraform-rename-hazard-triage
description: How to settle "will this Terraform rename force a replacement?" with no cloud read — apply is gated on push to main, so a resource file absent from origin/main has no state entry — plus the global-uniqueness trap that short S3 bucket names introduce.
metadata:
  type: reference
  repo: chat-retrieval
---

**Triage without a cloud read.** Every chat-retrieval Terraform root plans on PR
(`tf_apply_enabled: false`) and applies only from a `*deploy-staging.yml` on `push: [main]` (or a
dispatch on `main`); prod deploys are dispatched from `main` too. **State can therefore only
contain what has been merged.** To decide whether renaming a resource's *name argument* forces
replacement of something that already exists:

```
git -C <worktree> ls-tree --name-only origin/main terraform/<root>/
```

If the file is new on the branch, the resource has never been applied, no state entry exists, and
the rename is a plain create — `prevent_destroy` cannot error, because there is nothing to
destroy. Only a hand-run laptop `apply` could falsify this; ask rather than assume.

**The hazard a rename actually introduces.** Shortening a bucket to a `<service>-<environment>`-style
name (the house style Rain asks for in review) makes the name far more likely
to already be owned by *another AWS account* — S3 names are globally unique and the first apply
fails `BucketAlreadyExists` with nothing in the repo hinting why. One read-only probe settles it;
`404` means free, `403` means taken:

```
curl -sI https://<bucket>.s3.eu-west-1.amazonaws.com
```

Related: [[verify-claims-at-the-source]], [[chat-retrieval-qa-harness-limits]].
