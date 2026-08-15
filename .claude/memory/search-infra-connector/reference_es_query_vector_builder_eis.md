---
name: reference-es-query-vector-builder-eis
description: "ES kNN `query_vector_builder.text_embedding` accepts EIS inference endpoint IDs (not just trained-model IDs) on the 9fin cluster — verified with `.jina-embeddings-v3`"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 7faaf235-ac71-460e-9e2a-7f82ba6c1abf
---

On the 9fin Elasticsearch cluster, `knn.query_vector_builder.text_embedding.model_id` accepts **EIS-hosted inference endpoint IDs** (e.g. `.jina-embeddings-v3`), not just natively-deployed trained model IDs.

This works despite the index-time code branching between `inference.inference(inference_id=...)` for EIS and `ml.infer_trained_model(model_id=...)` for trained models (see [[cloudwatch-logs]] context — same gateway: [src/externals/elasticsearch.py:524-546](src/externals/elasticsearch.py#L524-L546)). At query time, ES resolves the ID against both registries.

Verified 2026-05-14 with a direct `POST type_agnostic-primary-alias/_search` using `query_vector_builder.text_embedding.model_id = ".jina-embeddings-v3"` — returned hits.

**How to apply:** Don't recommend the "precompute the vector caller-side" workaround for EIS-hosted models on this cluster. The simpler `query_vector_builder` pattern is fine. (Different clusters / older ES versions may still require precompute — re-test before assuming.)
