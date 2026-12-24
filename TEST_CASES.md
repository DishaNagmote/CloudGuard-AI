# CloudGuard — Test Cases (46)

Every case below is automated; the last column is the pytest test that runs it.
Priority: P0 = must pass for release, P1 = important, P2 = nice to have.

## VM lifecycle — `tests/test_vm.py` (8)
| ID | Pri | Case | Steps | Expected | Automated test |
|---|---|---|---|---|---|
| VM-01 | P0 | Create VM | create_vm("vm-1") | 201, state=running, IP assigned | test_create_vm_returns_201_running |
| VM-02 | P1 | Empty name | create_vm("") | 400 | test_create_vm_empty_name_rejected |
| VM-03 | P0 | Duplicate VM | create same name twice | 2nd = 409 | test_duplicate_vm_rejected_409 |
| VM-04 | P0 | Get missing VM | get_vm("nope") | 404 | test_get_missing_vm_404 |
| VM-05 | P1 | List + filter | create 2, stop 1, list by state | counts 2 / 1 running / 1 stopped | test_list_vms_filtered_by_state |
| VM-06 | P0 | Stop/start | stop then start vm-1 | stopped → running | test_stop_and_start_vm |
| VM-07 | P1 | Double stop | stop an already-stopped VM | 409 | test_stop_already_stopped_vm_409 |
| VM-08 | P0 | Delete | delete, get, delete again | 204, then 404, 404 | test_delete_vm_then_get_404 |

## IAM — `tests/test_iam.py` (8)
| ID | Pri | Case | Steps | Expected | Automated test |
|---|---|---|---|---|---|
| IAM-01 | P0 | Viewer can read | viewer → read | allowed | test_role_permissions[viewer-read] |
| IAM-02 | P0 | Viewer cannot delete | viewer → delete | denied | test_role_permissions[viewer-delete] |
| IAM-03 | P0 | Editor can write | editor → write | allowed | test_role_permissions[editor-write] |
| IAM-04 | P0 | Admin can delete | admin → delete | allowed | test_role_permissions[admin-delete] |
| IAM-05 | P1 | Bad role | create user role="superuser" | 400 | test_iam_bad_role_rejected |
| IAM-06 | P1 | Duplicate user | create same user twice | 409 (no silent role upgrade) | test_duplicate_iam_user_409 |
| IAM-07 | P1 | Assign role | viewer→editor; assign to ghost | write allowed; ghost 404 | test_assign_role_upgrades_permissions |
| IAM-08 | P0 | Admin-only delete | viewer deletes user; admin deletes | 403; then 204 | test_only_admin_can_delete_iam_user |

## API security — `tests/test_api_security.py` (13)
| ID | Pri | Case | Steps | Expected | Automated test |
|---|---|---|---|---|---|
| SEC-01 | P0 | Valid token | issue + authenticate | 200, user+role returned | test_valid_token_authenticates |
| SEC-02 | P0 | Missing token | no/wrong-scheme header | 401 | test_missing_token_401 |
| SEC-03 | P0 | Invalid token | Bearer fake | 403 | test_invalid_token_403 |
| SEC-04 | P0 | Expired token | ttl already passed | 401 | test_expired_token_401 |
| SEC-05 | P0 | Role gate | viewer vs admin on admin action | 403 / 200 | test_require_role_blocks_viewer… |
| SEC-06 | P1 | Rate limit | 6th request (limit 5); other client | 429; other client 200 | test_rate_limit_returns_429_after_limit |
| SEC-07 | P1 | Security headers | all present / one present | 200 / 400 + missing list | test_security_headers_missing_reported |
| SEC-08 | P0 | SQLi probe | `' OR 1=1` payload | 400 flagged | test_suspicious_payload_flagged[…] |
| SEC-09 | P0 | DROP TABLE | `; DROP TABLE users` | 400 flagged | test_suspicious_payload_flagged[…] |
| SEC-10 | P0 | XSS probe | `<script>alert(1)</script>` | 400 flagged | test_suspicious_payload_flagged[…] |
| SEC-11 | P0 | Path traversal | `../../etc/passwd` | 400 flagged | test_suspicious_payload_flagged[…] |
| SEC-12 | P1 | Clean + required fields | clean payload; missing region | 200; missing=["region"] | test_clean_payload_and_required_fields |
| SEC-13 | P2 | Password policy | "weak" vs strong password | 400 with problems / 200 | test_password_policy |

## Database (DBaaS) — `tests/test_db.py` (6)
| ID | Pri | Case | Steps | Expected | Automated test |
|---|---|---|---|---|---|
| DB-01 | P0 | Create DB | create_db("orders") | 201, available, postgres | test_create_db_available |
| DB-02 | P1 | Bad engine | engine="oracle" | 400 | test_create_db_unsupported_engine_400 |
| DB-03 | P0 | Duplicate DB | create twice | 409 | test_duplicate_db_409 |
| DB-04 | P1 | Connect | connect twice; connect ghost | connections 1→2; 404 | test_connect_db_counts_connections |
| DB-05 | P1 | Backups | backup twice; backup ghost | backup-1, backup-2; 404 | test_backup_db_creates_numbered_snapshots |
| DB-06 | P0 | Delete DB | delete then get | 204 then 404 | test_delete_db_then_get_404 |

## Monitoring — `tests/test_monitoring.py` (11)
| ID | Pri | Case | Steps | Expected | Automated test |
|---|---|---|---|---|---|
| MON-01..05 | P0 | Service health | health(vm/vpc/iam/kubernetes/dbaas) | healthy, latency set | test_known_service_healthy[…] |
| MON-06 | P1 | Unknown service | health("unknown") | unhealthy | test_unknown_service_unhealthy |
| MON-07 | P1 | Below threshold | cpu=40% | no alerts | test_metric_below_threshold_no_alert |
| MON-08 | P0 | Warning+critical | cpu=80%, memory=97% | warning + critical | test_warning_and_critical_alerts |
| MON-09 | P2 | Unknown metric | record disk_iops | 400 | test_unknown_metric_rejected |
| MON-10 | P1 | Uptime % | 3 pass / 1 fail; no checks | 75.0%; None | test_uptime_percent |
| MON-11 | P0 | Summary rollup | healthy/warning/critical services | correct status each | test_health_summary_status_rollup |
