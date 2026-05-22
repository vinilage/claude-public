# Environment Variables Reference

All `${VAR_NAME}` placeholders used across the YAML templates, with default values sourced from each scenario's `env_variables.sh`.

Variables marked **derived** have a default that itself references another variable — the HTML form should compute these automatically unless the user overrides them.

---

## Core Identity

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `MDB_NS` | `mongodb` | | all |
| `K8S_CTX` | *(your cluster context)* | | all (shell only) |
| `MDB_RESOURCE_NAME` | `mdbc-rs` (community), `mdb-rs` (enterprise), `mdb-sh` (sharded) | | 01, 02, 09, 11 |
| `MDB_SEARCH_RESOURCE_NAME` | `ext-sh` (07), `ext-rs` (10), `mdbs` (04 default) | | 04, 07, 10 |
| `MDB_EXTERNAL_CLUSTER_NAME` | `ext-mdb-rs` (10), *(must set)* (07) | | 07, 10 |

---

## MongoDB Version & Sizing

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `MDB_VERSION` | `8.0.6` (community 01, 04), `8.2.0-ent` (enterprise 02, 07, 09, 10, 11) | | all |
| `MDB_MEMBERS` | `3` | | 01, 02 |
| `MDB_RS_MEMBERS` | `3` | | 10, 11 |
| `MDB_SHARD_COUNT` | `2` | | 09 |
| `MDB_MONGODS_PER_SHARD` | `1` | | 09 |
| `MDB_MONGOS_COUNT` | `1` | | 09 |
| `MDB_CONFIG_SERVER_COUNT` | `2` | | 09 |
| `MDB_MONGOT_REPLICAS` | `2` | | 07, 09, 10, 11 |
| `MDB_SHARD_0_NAME` | `${MDB_RESOURCE_NAME}-0` | yes | 09 |
| `MDB_SHARD_1_NAME` | `${MDB_RESOURCE_NAME}-1` | yes | 09 |

---

## Credentials & Passwords

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `MDB_ADMIN_USER_PASSWORD` | `admin-user-password-CHANGE-ME` | | all |
| `MDB_USER_PASSWORD` | `mdb-user-password-CHANGE-ME` | | all |
| `MDB_SEARCH_SYNC_USER_PASSWORD` | `search-sync-user-password-CHANGE-ME` | | all |

---

## Ops Manager (Enterprise only)

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `OPS_MANAGER_API_URL` | `https://cloud-qa.mongodb.com` (02), *(must set)* (07, 09, 10, 11) | | 02, 07, 09, 10, 11 |
| `OPS_MANAGER_API_USER` | *(must set)* | | 02, 07, 09, 10, 11 |
| `OPS_MANAGER_API_KEY` | *(must set)* | | 02, 07, 09, 10, 11 |
| `OPS_MANAGER_ORG_ID` | *(must set)* | | 02, 07, 09, 10, 11 |
| `OPS_MANAGER_PROJECT_NAME` | *(arbitrary project name)* | | 02, 07, 09, 10, 11 |

---

## TLS — Certificate Manager

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `CERT_MANAGER_NAMESPACE` | `cert-manager` | | 01, 02, 04 |
| `MDB_TLS_SELF_SIGNED_ISSUER` | `${MDB_RESOURCE_NAME}-selfsigned-cluster-issuer` (01), `selfsigned-bootstrap-issuer` (02, 07, 09, 10, 11) | yes (01) | all TLS |
| `MDB_TLS_CA_CERT_NAME` | `${MDB_RESOURCE_NAME}-selfsigned-ca` (01), `my-selfsigned-ca` (02, 07, 09, 10, 11) | yes (01) | all TLS |
| `MDB_TLS_CA_SECRET_NAME` | `${MDB_RESOURCE_NAME}-ca` (01), `root-secret` (02, 07, 09, 10, 11), `ca` (04) | yes (01) | all TLS |
| `MDB_TLS_CA_ISSUER` | `${MDB_RESOURCE_NAME}-cluster-issuer` (01), `my-ca-issuer` (02, 07, 09, 10, 11) | yes (01) | all TLS |
| `MDB_TLS_CA_CONFIGMAP` | `${MDB_RESOURCE_NAME}-ca-configmap` (01, 02, 04), `mongodb-ca` (07), `${MDB_RESOURCE_NAME}-ca` (09, 11) | yes | all |
| `MDB_TLS_CERT_SECRET_PREFIX` | `certs` | | 02, 07, 09, 10, 11 |
| `MDB_TLS_SERVER_CERT_SECRET_NAME` | `${MDB_RESOURCE_NAME}-tls` (01), `${MDB_TLS_CERT_SECRET_PREFIX}-${MDB_RESOURCE_NAME}-cert` (02) | yes | 01, 02, 04 |
| `MDB_SEARCH_TLS_SECRET_NAME` | `${MDB_RESOURCE_NAME}-search-tls` (01, 02), `mdbs-search-tls` (04) | yes (01, 02) | 01, 02, 04 |

---

## External MongoDB Connectivity (04 — External mongod)

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `MDB_SEARCH_SERVICE_NAME` | `mdbs-search` | | 04 |
| `MDB_SEARCH_HOSTNAME` | `mdbs-search.example.com` | | 04 |
| `MDB_SEARCH_IP` | *(computed from LoadBalancer at runtime)* | | 04 |
| `MDB_EXTERNAL_HOST_0` | `${MDB_RESOURCE_NAME}-0.${MDB_RESOURCE_NAME}-svc.${MDB_NS}.svc.cluster.local:27017` | yes | 04, 10 |
| `MDB_EXTERNAL_HOST_1` | `${MDB_RESOURCE_NAME}-1.${MDB_RESOURCE_NAME}-svc.${MDB_NS}.svc.cluster.local:27017` | yes | 04, 10 |
| `MDB_EXTERNAL_HOST_2` | `${MDB_RESOURCE_NAME}-2.${MDB_RESOURCE_NAME}-svc.${MDB_NS}.svc.cluster.local:27017` | yes | 04, 10 |

---

## External Sharded Cluster (07 — External Sharded mongod + Managed LB)

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `MDB_EXTERNAL_DOMAIN` | *(must set)* | | 07 |
| `MDB_EXTERNAL_SHARD_0_NAME` | *(must set)* | | 07 |
| `MDB_EXTERNAL_SHARD_0_HOST` | *(must set — host:27017)* | | 07 |
| `MDB_EXTERNAL_SHARD_1_NAME` | *(must set)* | | 07 |
| `MDB_EXTERNAL_SHARD_1_HOST` | *(must set — host:27017)* | | 07 |
| `MDB_EXTERNAL_MONGOS_HOST` | *(must set)* | | 07 |
| `MDB_PROXY_HOST_SHARD_0` | `${MDB_SEARCH_RESOURCE_NAME}-search-0-${MDB_EXTERNAL_SHARD_0_NAME}-proxy-svc.${MDB_NS}.svc.cluster.local:27028` | yes | 07 |
| `MDB_PROXY_HOST_SHARD_1` | `${MDB_SEARCH_RESOURCE_NAME}-search-0-${MDB_EXTERNAL_SHARD_1_NAME}-proxy-svc.${MDB_NS}.svc.cluster.local:27028` | yes | 07 |
| `HOSTS_ENTRIES` | *(computed dynamically from pod IPs at runtime)* | | 07 |

---

## Managed Load Balancer — Replica Set (10, 11)

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `MDB_PROXY_HOST` | `${MDB_SEARCH_RESOURCE_NAME}-search-0-proxy-svc.${MDB_NS}.svc.cluster.local:27028` | yes | 10, 11 |
| `ENVOY_PROXY_PORT` | `27028` | | 10, 11 (shell only) |

---

## Query Usage Tools Pod (03, 08)

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `TOOLS_IMAGE` | *(enterprise image, set from MDB_VERSION)* | yes | 08 |

---

## Auto-Embedding (01 — Community, optional)

| Variable | Default | Derived | Used In |
|---|---|---|---|
| `AUTO_EMBEDDING_API_KEY_SECRET_NAME` | `voyage-api-keys` | | 01 |
| `AUTO_EMBEDDING_API_INDEXING_KEY` | *(must set)* | | 01 (shell only) |
| `AUTO_EMBEDDING_API_QUERY_KEY` | *(must set)* | | 01 (shell only) |
| `PROVIDER_ENDPOINT` | `https://ai.mongodb.com/v1/embeddings` | | 01 |
| `EMBEDDING_MODEL` | `voyage-4` | | 01 (shell only) |

---

## Operator Installation (shell-only, not in YAMLs)

| Variable | Default | Used In |
|---|---|---|
| `OPERATOR_HELM_CHART` | `mongodb/mongodb-kubernetes` (01, 02, 04), `oci://quay.io/mongodb/helm-charts/mongodb-kubernetes` (09, 10, 11) | all |
| `OPERATOR_ADDITIONAL_HELM_VALUES` | *(empty — passed as `${VAR:+--set ${VAR}}`)* | all |
| `PRERELEASE_IMAGE_PULLSECRET` | *(optional, base64 docker config)* | 01, 02, 04 |

---

## Summary counts

- **47** YAML template files across 9 scenario folders
- **~55** unique environment variables total
- **~20** derived variables (default references another variable)
- **~10** runtime-computed variables (set by shell logic, not static defaults)
