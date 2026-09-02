---
name: jumpstart-sdk-config-name-semantics
description: In the SageMaker SDK there is no "default" JumpStart deployment config - omitting config_name selects the top-ranked one, and an invalid name raises from types.py, not from factory/model.py.
metadata:
  type: reference
---

Cost two review rounds of wrong prose on RTV-1214, and I got the raise site wrong the first time.
Verified in the real wheel (`sagemaker 2.257.6`, unpacked under `~/.cache/uv/archive-v0/<hash>/`),
not a stub — line numbers drift between versions, so grep the symbols rather than trusting these.

- **There is no separate "default" spec.** `jumpstart/factory/model.py:_add_config_name_to_init_kwargs`
  does `kwargs.config_name = kwargs.config_name or get_top_ranked_config_name(...)`. Omitting the
  argument and passing the top-ranked name explicitly therefore produce *byte-identical* output —
  which is evidence about ranking, **not** evidence that a value is config-independent.
- **The raise for a bad config name is `JumpStartModelSpecs.set_config` in `jumpstart/types.py`**
  ("Cannot find Jumpstart config name …", and it enumerates the model's valid names — that listing
  is how you check a claim like "config X isn't published for this model"). The early
  `return kwargs` in `factory/model.py` when `config_name not in specs.inference_configs.configs`
  sits in instance-type handling and *skips* the check; it is not a validation.
- **The resolved env set is instance-type dependent**: `_add_env_to_kwargs` calls
  `environment_variables.retrieve_default(..., instance_type=kwargs.instance_type)` and merges with
  `update_dict_if_key_not_present`, so constructor-supplied `env` wins over spec values. Two
  consequences to police in prose: a claim that some env value (e.g. `SM_VLLM_MAX_MODEL_LEN`)
  "cannot change on re-resolve" overreaches unless the instance type is held fixed, and injecting
  local env into the resolver call would make its printed output self-fulfilling.

Related: [[chat-retrieval-qa-harness-limits]] for the stub-vs-wheel rule this depends on.
