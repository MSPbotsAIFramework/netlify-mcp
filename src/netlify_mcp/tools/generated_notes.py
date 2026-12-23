"""Netlify specifics for the common generated.py registrar (hooks read through generated._hook)."""

UNTESTED = True
PAGING_PARAMS = (("per_page", "page"), ("max", "page"), ("limit", "page"))
DROP_FIELDS = ['body', 'summary', 'human_fields', 'ordered_human_fields', 'raw_response', 'general', 'goal',
 'access_token',
 'affiliate_id',
 'auth_url',
 'billing_details',
 'billing_email',
 'billing_name',
 'connection_string',
 'data',
 'default_hooks_data',
 'deploy_hook',
 'deploy_key_id',
 'env',
 'external_attributes',
 'installation_id',
 'interactions',
 'jws_secret',
 'notification_email',
 'password',
 'payment_method_id',
 'prompt',
 'result_diff',
 'secret',
 'secretsscanmatches',
 'skew_protection_token',
 'snippets',
 'token',
 'upload_url',
 'user_metadata']
DROP_PATTERN = r"secret|passw|token|private_?key|connection_?string"
NEVER_SERVED = frozenset()
# Plain-text secret in the answer: only these tools return it, and each says so in its description.
SECRET_TOOLS = frozenset(['netlify_create_agent_runner_upload_url',
 'netlify_create_env_vars',
 'netlify_create_site_agent_runner_hook',
 'netlify_create_site_asset',
 'netlify_create_site_build_hook',
 'netlify_create_site_database',
 'netlify_create_site_database_branch',
 'netlify_create_site_dev_server_hook',
 'netlify_exchange_ticket',
 'netlify_get_account_aigateway_token',
 'netlify_get_aigateway_token',
 'netlify_get_env_var_8f97ba',
 'netlify_get_env_vars',
 'netlify_get_site_agent_runner_hook',
 'netlify_get_site_asset_public_signature',
 'netlify_get_site_build_hook',
 'netlify_get_site_database',
 'netlify_get_site_database_branch',
 'netlify_get_site_database_migration',
 'netlify_get_site_dev_server_hook',
 'netlify_get_site_env_vars',
 'netlify_list_service_instances_for_site',
 'netlify_list_site_agent_runner_hooks',
 'netlify_list_site_build_hooks',
 'netlify_list_site_database_branches',
 'netlify_list_site_dev_server_hooks',
 'netlify_reset_site_database_branch',
 'netlify_set_env_var_value_b47b15',
 'netlify_show_service_instance',
 'netlify_update_env_var'])
ADDITIVE = frozenset(['netlify_add_member_to_account',
 'netlify_configure_dnsfor_site',
 'netlify_create_account',
 'netlify_create_agent_runner',
 'netlify_create_agent_runner_session',
 'netlify_create_agent_runner_upload_url',
 'netlify_create_deploy_key',
 'netlify_create_dns_record_c53ca2',
 'netlify_create_dns_zone_5d776b',
 'netlify_create_env_vars',
 'netlify_create_hook_by_site_id',
 'netlify_create_plugin_run',
 'netlify_create_service_instance',
 'netlify_create_site_08dda3',
 'netlify_create_site_agent_runner',
 'netlify_create_site_agent_runner_hook',
 'netlify_create_site_asset',
 'netlify_create_site_build',
 'netlify_create_site_build_hook',
 'netlify_create_site_database',
 'netlify_create_site_database_branch',
 'netlify_create_site_database_snapshot',
 'netlify_create_site_deploy',
 'netlify_create_site_dev_server',
 'netlify_create_site_dev_server_hook',
 'netlify_create_site_in_team',
 'netlify_create_site_snippet',
 'netlify_create_split_test',
 'netlify_create_ticket',
 'netlify_exchange_ticket',
 'netlify_update_site_build_log'])
OVERWRITES = frozenset(['netlify_disable_site',
 'netlify_enable_site',
 'netlify_provision_site_tlscertificate',
 'netlify_reset_site_database_branch',
 'netlify_restore_site_database_snapshot',
 'netlify_rollback_site_deploy',
 'netlify_run_site_database_migrations',
 'netlify_set_env_var_value_b47b15',
 'netlify_set_site_database_branch_compute_settings',
 'netlify_set_site_database_compute_settings',
 'netlify_transfer_dns_zone',
 'netlify_unlink_site_repo',
 'netlify_update_account',
 'netlify_update_account_member',
 'netlify_update_agent_runner',
 'netlify_update_agent_runner_session',
 'netlify_update_deploy_validations',
 'netlify_update_dev_server_state',
 'netlify_update_env_var',
 'netlify_update_hook',
 'netlify_update_plugin',
 'netlify_update_service_instance',
 'netlify_update_site_63e1d4',
 'netlify_update_site_agent_runner_hook',
 'netlify_update_site_asset',
 'netlify_update_site_build_hook',
 'netlify_update_site_deploy',
 'netlify_update_site_dev_server_hook',
 'netlify_update_site_metadata',
 'netlify_update_site_snippet',
 'netlify_update_split_test',
 'netlify_upload_deploy_edge_function',
 'netlify_upload_deploy_file',
 'netlify_upload_deploy_function',
 'netlify_upload_deploy_server'])
NOT_IDEMPOTENT = frozenset(['netlify_add_member_to_account',
 'netlify_agent_runner_commit_to_branch',
 'netlify_agent_runner_pull_request',
 'netlify_answer_agent_runner_session',
 'netlify_create_account',
 'netlify_create_agent_runner',
 'netlify_create_agent_runner_session',
 'netlify_create_agent_runner_upload_url',
 'netlify_create_deploy_key',
 'netlify_create_dns_record_c53ca2',
 'netlify_create_dns_zone_5d776b',
 'netlify_create_env_vars',
 'netlify_create_hook_by_site_id',
 'netlify_create_plugin_run',
 'netlify_create_service_instance',
 'netlify_create_site_08dda3',
 'netlify_create_site_agent_runner',
 'netlify_create_site_agent_runner_hook',
 'netlify_create_site_asset',
 'netlify_create_site_build',
 'netlify_create_site_build_hook',
 'netlify_create_site_database_snapshot',
 'netlify_create_site_deploy',
 'netlify_create_site_dev_server',
 'netlify_create_site_dev_server_hook',
 'netlify_create_site_in_team',
 'netlify_create_site_snippet',
 'netlify_create_split_test',
 'netlify_create_ticket',
 'netlify_exchange_ticket',
 'netlify_lock_deploy',
 'netlify_notify_build_start',
 'netlify_provision_site_tlscertificate',
 'netlify_purge_cache',
 'netlify_reset_site_database_branch',
 'netlify_restore_site_database_snapshot',
 'netlify_restore_site_deploy',
 'netlify_rollback_site_deploy',
 'netlify_run_site_database_migrations',
 'netlify_set_env_var_value_b47b15',
 'netlify_update_dev_server_state',
 'netlify_update_site_build_log'])
EFFECTS = {'netlify_add_member_to_account': 'Adds a member to the team by email and role; Netlify sends an invitation and the '
                                  "person gets access to the team's sites. Can be undone with "
                                  'netlify_remove_account_member (the invitation email cannot be recalled).',
 'netlify_agent_runner_commit_to_branch': "Queues a commit of the run's diff to target_branch in the connected Git "
                                          'repository, which can trigger a production or branch deploy. A pushed '
                                          'commit is not undone by this API; revert it in Git.',
 'netlify_agent_runner_pull_request': "Queues a pull request on the connected Git repository for the run's diff; the "
                                      'PR is created in the background. A PR cannot be removed through this API, only '
                                      'closed in the Git provider. Returns 409 if one already exists.',
 'netlify_answer_agent_runner_session': 'Answers or skips the pending interaction (refId) of a session in await_input '
                                        'state and resumes the agent. The answer cannot be retracted once sent.',
 'netlify_archive_agent_runner': 'Archives the agent run so it is hidden from the default run list. The run is kept '
                                 'and listed again with state=archived.',
 'netlify_cancel_account': 'Cancels the team and its subscription; its sites and data become unavailable. Treat as not '
                           'recoverable through this API; contact Netlify support to reverse it.',
 'netlify_cancel_site_deploy': 'Cancels a deploy that is still building or queued. A finished deploy is not changed; '
                               'the cancelled deploy cannot be resumed (start a new build).',
 'netlify_clear_site_database_compute_settings': 'Resets the project-level compute settings to tier defaults; custom '
                                                 'values are lost but can be set again.',
 'netlify_configure_dnsfor_site': "Creates any missing DNS zones and records for the site's custom domain and aliases. "
                                  'Only adds missing items; created records can be removed with the DNS record delete '
                                  'tools.',
 'netlify_create_account': 'Creates a new team (account) with the given plan and may attach a payment method, which '
                           'starts billing. A team cannot be deleted by this API, only cancelled with '
                           'netlify_cancel_account.',
 'netlify_create_agent_runner': 'Starts a new agent run on a site (the run can edit code and trigger deploy previews, '
                                'and consumes credits). Not idempotent: each call starts another run. Stop it with '
                                'netlify_stop_agent_runner.',
 'netlify_create_agent_runner_session': 'Starts a follow-up session on the run with a new prompt, which makes the '
                                        'agent edit code and spend credits. Not idempotent; stop it with '
                                        'netlify_stop_agent_runner_session.',
 'netlify_create_agent_runner_upload_url': 'Creates a presigned upload URL and storage key for a file that agent runs '
                                           'can use. Returns a signed URL in plain text; nothing on the site changes '
                                           'until a file is uploaded.',
 'netlify_create_deploy_key': 'Creates a new SSH deploy key pair and returns its public key. Adds a key only; can be '
                              'undone with netlify_delete_deploy_key.',
 'netlify_create_dns_record_c53ca2': 'Adds one DNS record to a zone; it can redirect live traffic or mail for that '
                                     'hostname. Can be undone with netlify_delete_dns_record_2f63bb.',
 'netlify_create_dns_zone_5d776b': "Creates a DNS zone for a domain on the given team; the domain's name servers must "
                                   "then be switched to Netlify's, and a zone existing for a domain can affect its "
                                   'resolution. Can be undone with netlify_delete_dns_zone_dd7e44 (records in it are '
                                   'lost).',
 'netlify_create_env_vars': 'Adds new environment variables (key, scopes, values per context, is_secret) to the '
                            'account or site; the response echoes the values. Can be undone with '
                            'netlify_delete_env_var_8562f1.',
 'netlify_create_hook_by_site_id': 'Creates an outgoing hook (a new object each time) for the site; the hook then '
                                   'sends data to the configured URL or email on its event. Can be undone with '
                                   'netlify_delete_hook.',
 'netlify_create_plugin_run': 'Records a build plugin run on a deploy (package, version, state, title, summary, text; '
                              'internal-only endpoint). Adds a record; no way to delete it.',
 'netlify_create_service_instance': 'Creates an add-on instance on the site; it may inject env variables or snippets '
                                    'and start billing from the provider. Not idempotent; remove with '
                                    'netlify_delete_service_instance.',
 'netlify_create_site_08dda3': 'Creates a new site (and optionally configures DNS with configure_dns). Can be undone '
                               'by deleting the site with netlify_delete_site_e04f69.',
 'netlify_create_site_agent_runner': 'Starts a new agent run on the site from a prompt (agent, model, branch, mode). '
                                     'The run can edit code and consumes credits. Not idempotent; stop it with '
                                     'netlify_stop_agent_runner.',
 'netlify_create_site_agent_runner_hook': 'Returns a webhook secret in plain text (shown only in this response) and '
                                          'creates an agent runner hook (title, branch, prompt, agent). Can be undone '
                                          'with netlify_delete_site_agent_runner_hook.',
 'netlify_create_site_asset': 'Registers a new asset (name, size, content_type, visibility) and returns an upload form '
                              'with url and signed fields for the file upload. Can be undone with '
                              'netlify_delete_site_asset.',
 'netlify_create_site_build': 'Starts a build of the site (branch, commit_sha, clear_cache, draft, title; optional zip '
                              'of files). Uses build minutes and, if not a draft, can publish a new production deploy. '
                              'Cannot be cancelled by this tool set; the old deploy can be restored by '
                              'netlify_restore_site_deploy.',
 'netlify_create_site_build_hook': 'Creates a build hook (title, branch) and returns its secret trigger URL in plain '
                                   'text. Can be undone with netlify_delete_site_build_hook.',
 'netlify_create_site_database': "Returns a connection string with credentials in plain text and creates the site's "
                                 'database if none exists (region optional); if it exists, returns the existing '
                                 'string. Can be undone with netlify_delete_site_database, which destroys the data.',
 'netlify_create_site_database_branch': 'Returns a branch connection string with credentials in plain text and creates '
                                        'a database branch (optionally forked from parent_branch_id); if it exists, '
                                        'returns the existing one. Can be undone with '
                                        'netlify_delete_site_database_branch.',
 'netlify_create_site_database_snapshot': 'Creates a point-in-time snapshot of a database branch (default production); '
                                          'uses storage and expires later unless manual. Can be undone with '
                                          'netlify_delete_site_database_snapshot.',
 'netlify_create_site_deploy': 'Starts a new deploy from a file digest/zip, optionally with env values '
                               '(environment[].value) and publishes it unless draft is set. Can be rolled back by '
                               'restoring a previous deploy (not in this scope); the new deploy is not deleted.',
 'netlify_create_site_dev_server': 'Starts a cloud dev server for a branch of the site (uses build/compute capacity). '
                                   'Can be stopped with netlify_delete_site_dev_servers.',
 'netlify_create_site_dev_server_hook': 'Creates a dev server hook (title, branch, type) and returns a trigger url. '
                                        'Can be undone with netlify_delete_site_dev_server_hook.',
 'netlify_create_site_in_team': 'Creates a new site in the team (a new site each time, also if the name repeats) and '
                                'may configure DNS (configure_dns). Response secrets (password, deploy_hook, '
                                'default_hooks_data.access_token, build_settings.env) are withheld. Can be undone only '
                                'by deleting the site (not offered here).',
 'netlify_create_site_snippet': "Adds a script snippet injected into the site's pages. Can be undone with "
                                'netlify_delete_site_snippet.',
 'netlify_create_split_test': 'Creates a split test (branch traffic split) on the site, with the given branch_tests '
                              'percentages. Does not publish it; netlify_enable_split_test does that. Not idempotent.',
 'netlify_create_ticket': 'Creates an OAuth ticket for a client_id (the first step to get an access token). Returns '
                          'ticket id and authorized flag only; no token. A ticket expires unused.',
 'netlify_delete_agent_runner': "Stops the agent run's active session (alias of the stop endpoint). It does not delete "
                                'the run or its history. The stopped session cannot be resumed, but a follow-up '
                                'session can be started.',
 'netlify_delete_agent_runner_session': 'Stops the session (alias of the stop endpoint). It does not delete the '
                                        'session or its history.',
 'netlify_delete_deploy': 'Marks the deploy for deletion. Cannot be recovered through this API.',
 'netlify_delete_deploy_key': 'Permanently deletes the deploy key; repositories that use it lose access. Cannot be '
                              'recovered (create a new key and add it to the repo).',
 'netlify_delete_dns_record_2f63bb': 'Permanently deletes one DNS record; the hostname stops resolving to that value. '
                                     'Not recoverable, but a record can be re-created with the same values.',
 'netlify_delete_dns_zone_dd7e44': 'Permanently deletes the DNS zone and all its records; the domain stops resolving '
                                   'through Netlify DNS. Cannot be recovered, only re-created by hand.',
 'netlify_delete_env_var_8562f1': 'Permanently deletes the environment variable and all its values; cannot be '
                                  'recovered (the values are not returned beforehand).',
 'netlify_delete_env_var_value': 'Permanently deletes one value (by id) of an environment variable; cannot be '
                                 'recovered.',
 'netlify_delete_hook': 'Permanently deletes the outgoing hook; cannot be recovered (create a new one).',
 'netlify_delete_service_instance': 'Permanently deletes the add-on instance and its configuration, and may remove its '
                                    'env variables; cannot be recovered through this API.',
 'netlify_delete_site_agent_runner_hook': 'Permanently deletes an agent runner hook; its trigger url stops working. '
                                          'Can be re-created, but with a new url and secret.',
 'netlify_delete_site_asset': 'Permanently deletes the asset; cannot be recovered.',
 'netlify_delete_site_build_hook': 'Permanently deletes the build hook; its URL stops working and cannot be recovered.',
 'netlify_delete_site_database': "Permanently deletes the site's database with all branches and snapshots; cannot be "
                                 'recovered.',
 'netlify_delete_site_database_branch': 'Permanently deletes a database branch and its data; cannot be recovered '
                                        'unless a snapshot exists.',
 'netlify_delete_site_database_snapshot': 'Permanently deletes a snapshot; cannot be recovered.',
 'netlify_delete_site_deploy': "Marks the deploy for deletion and removes it from the site's deploy list. Cannot be "
                               'recovered through this API.',
 'netlify_delete_site_dev_server_hook': 'Permanently deletes a dev server hook; its trigger url stops working. Can be '
                                        're-created, but with a new url.',
 'netlify_delete_site_dev_servers': 'Stops all dev servers of a branch in the background; unsaved work in them is '
                                    'lost. A new one can be started with netlify_create_site_dev_server.',
 'netlify_delete_site_e04f69': 'Permanently deletes the site with its deploys, forms and settings; cannot be '
                               'recovered.',
 'netlify_delete_site_form': 'Permanently deletes the form and all its submissions; cannot be recovered.',
 'netlify_delete_site_snippet': 'Permanently deletes the snippet; cannot be recovered.',
 'netlify_delete_submission_0e7b71': 'Permanently deletes the form submission and its data; cannot be recovered.',
 'netlify_disable_site': 'Disables the site so it stops serving content (visitors see an error). Can be undone with '
                         'netlify_enable_site.',
 'netlify_disable_split_test': 'Unpublishes the split test so all traffic goes back to the production branch deploy. '
                               'Can be undone with netlify_enable_split_test.',
 'netlify_enable_hook': 'Re-enables an outgoing hook that was disabled after repeated delivery errors; it starts '
                        'sending again. Can be undone with netlify_update_hook (disabled=true).',
 'netlify_enable_site': 'Re-enables a site the user disabled, so it serves content again. Can be undone with '
                        'netlify_disable_site; sites disabled for usage or spam cannot be re-enabled.',
 'netlify_enable_split_test': 'Publishes the split test so live traffic is divided across the branch deploys. Can be '
                              'undone with netlify_disable_split_test.',
 'netlify_exchange_ticket': 'Exchanges an authorized OAuth ticket for an access token (also returns user_id and '
                            'user_email). Creates a new credential for the user; revoke it in the Netlify account (not '
                            'possible through this tool). The ticket cannot be exchanged again.',
 'netlify_get_account_aigateway_token': 'Returns an AI Gateway token in plain text for the team, with its url and '
                                        "expiry; the token lets the holder call AI providers at the team's expense.",
 'netlify_get_account_member': 'Returns one team member: full name, email, role and avatar (personal data).',
 'netlify_get_aigateway_token': 'Returns an AI Gateway token in plain text for the site, with its url and expiry; the '
                                "token lets the holder call AI providers at the site's expense.",
 'netlify_get_all_certificates': 'Returns certificate state, domains and expiry dates for a domain used by the site; '
                                 'the spec shows no private key or certificate body.',
 'netlify_get_current_user': "Returns the authenticated user's profile: email, full name, avatar, affiliate_id, login "
                             'providers and last login. Personal data; no token is returned.',
 'netlify_get_deploy_992482': "Returns one deploy's details including build and commit info, URLs and the "
                              'skew_protection_token. The skew_protection_token is withheld.',
 'netlify_get_deploy_key': 'Returns one deploy key (id, public_key, created_at). Only the public key.',
 'netlify_get_dns_records': 'Returns all DNS records of a zone (hostname, type, value, ttl, priority); values such as '
                            'TXT can carry verification tokens. Nothing is withheld except internal ids.',
 'netlify_get_dns_zone_9b0a57': 'Returns one DNS zone with all its records and name servers; TXT record values may '
                                'hold verification or SPF/DKIM material. Withheld: user_id and other internal ids are '
                                'dropped.',
 'netlify_get_dns_zones': 'Returns DNS zones with every embedded record (hostname, type, value, TTL), name servers and '
                          'account ids. Withheld: nothing secret in the schema, but TXT values can hold verification '
                          'tokens, so the whole listing is restricted.',
 'netlify_get_dnsfor_site': 'Returns the DNS zone(s) of the site: zone ids, account ids, name servers and all DNS '
                            'records (hostname, type, value, ttl). Nothing is withheld by the API; the tool keeps it '
                            'default-off because it exposes infrastructure and account ids.',
 'netlify_get_env_var_8f97ba': 'Returns one environment variable with all its values in plain text and updated_by '
                               'email/name.',
 'netlify_get_env_vars': 'Returns environment variables with all their values in plain text (values[].value), scopes, '
                         'and updated_by user email/name. Secret values are returned as the API gives them.',
 'netlify_get_hook': 'Returns one outgoing hook (type, event, data, disabled). The data object may hold URLs, emails '
                     'and signing secrets; secret-like values are withheld.',
 'netlify_get_identity_user': 'Returns an Identity user (email, role, sign-in and reset timestamps, app_metadata, and '
                              'user_metadata which is free-form profile data). Personal data; no password hash is in '
                              'the schema.',
 'netlify_get_individual_dns_record': 'Returns one DNS record (hostname, type, value, ttl); TXT values may hold '
                                      'verification tokens.',
 'netlify_get_site_agent_runner_hook': 'Returns one agent runner hook with prompt, agent and trigger url; the url lets '
                                       'anyone start an agent run.',
 'netlify_get_site_asset_public_signature': 'Returns the asset URL; for non-public assets this is a signed, '
                                            'time-limited URL that grants read access to the file.',
 'netlify_get_site_build_hook': 'Returns one build hook including its secret trigger url in plain text.',
 'netlify_get_site_ca3ced': 'Returns one site record, including secret-bearing fields (password, deploy_hook, '
                            'build_settings.env, default_hooks_data.access_token, skew_protection_token). Those fields '
                            'are withheld.',
 'netlify_get_site_database': 'Returns the database connection string (host, user, password) in plain text; the '
                              "optional role chooses which database role's credentials are returned.",
 'netlify_get_site_database_branch': "Returns one branch's connection string with credentials in plain text; role "
                                     'chooses the database role.',
 'netlify_get_site_database_migration': 'Returns the SQL text of a named migration, which exposes the database schema '
                                        'and may contain data or credentials.',
 'netlify_get_site_deploy': 'Returns one deploy record, including skew_protection_token (withheld), commit info and '
                            'error message.',
 'netlify_get_site_dev_server_hook': 'Returns one dev server hook with its trigger url; anyone holding the url can '
                                     'trigger it.',
 'netlify_get_site_env_vars': 'Returns all environment variables of a site with values in plain text and updated_by '
                              'email/name.',
 'netlify_list_account_audit_events': 'Returns the team audit log, including the actor name and email of each event. '
                                      'Request-side filters (query, log_type) only narrow the events; nothing is '
                                      'withheld except what Netlify itself omits.',
 'netlify_list_deploy_keys': "Returns the account's deploy keys (id, public_key, created_at). Only public keys; the "
                             'private key is never returned.',
 'netlify_list_form_submission': "Returns a form submission with the submitter's name, email, company, message body "
                                 'and all form data fields (personal data). Withholds nothing; the query filter only '
                                 'matches inside this data.',
 'netlify_list_form_submissions_b0b6bd': 'Returns visitor form submissions: name, email, company, free-text body and '
                                         'all submitted data fields (personal data of site visitors). Submission body '
                                         'and data are returned only here; other tools never return them.',
 'netlify_list_hook_types': 'Returns the available outgoing hook types, events and field names (catalog only, no '
                            'secrets). Kept default-off together with the hook tools.',
 'netlify_list_hooks_by_site_id': "Returns the site's outgoing hooks (type, event, disabled, data). The data object "
                                  'holds the target URL, emails or secrets (for example a webhook signing secret); '
                                  'secret-like values in data are withheld.',
 'netlify_list_members_for_account': 'Returns team members: full name, email, role and avatar (personal data). Nothing '
                                     'else is withheld.',
 'netlify_list_payment_methods_for_user': "Returns the user's saved payment methods: type, state, card type, last4 and "
                                          'billing email (financial and personal data). Full card numbers are never '
                                          'returned by the API.',
 'netlify_list_service_instances_for_site': "Returns the site's add-on instances including env variables, config, "
                                            'auth_url and snippets, which may hold API keys and secrets in plain text. '
                                            'Returns secrets in plain text.',
 'netlify_list_site_agent_runner_hooks': 'Returns agent runner hooks with prompt, agent, branch and trigger url; the '
                                         'url lets anyone start an agent run. Hook secrets are never returned by list '
                                         'or get.',
 'netlify_list_site_build_hooks': 'Returns build hooks; each url is a secret trigger URL (anyone with it can start a '
                                  'build). URLs are returned in plain text.',
 'netlify_list_site_database_branches': 'Returns all database branches with connection strings (credentials in plain '
                                        'text), state, size and compute status.',
 'netlify_list_site_database_migrations': 'Returns migration names, versions and applied flags for a branch (database '
                                          'schema history). No SQL content.',
 'netlify_list_site_database_snapshots': 'Returns snapshot ids, source branch, timestamps, expiry and metadata (deploy '
                                         'info). No data or credentials.',
 'netlify_list_site_deploys': 'Returns deploy records, including skew_protection_token, commit info, error messages '
                              'and the user_id; the token is withheld.',
 'netlify_list_site_dev_server_hooks': 'Returns dev server hooks including their trigger url; anyone holding the url '
                                       'can start a dev server. The url is returned only by this restricted tool.',
 'netlify_list_site_submissions_b11bde': 'Returns form submissions: visitor name, email, company, message body and the '
                                         'raw data map (personal data). Nothing is withheld; paged with page/per_page.',
 'netlify_list_sites_dc496a': 'Returns site records for the account, including fields that can hold secrets (site '
                              'password, deploy_hook URL, build_settings.env, default_hooks_data.access_token, '
                              'published_deploy.skew_protection_token). Those fields are withheld.',
 'netlify_list_sites_for_account': "Returns the team's sites with settings. The site password, build hook URL "
                                   '(deploy_hook), hook access token, build env, repo details and session_id are '
                                   'withheld.',
 'netlify_lock_deploy': 'Locks the deploy so later deploys are built but not published; if the deploy is not published '
                        'it is published first (changes the live site). Can be undone with netlify_unlock_deploy (an '
                        'earlier publish is not undone by it). May return 202 when publishing is gated.',
 'netlify_lookup_identity_user': 'Looks up an Identity user by exact email and returns the same personal data as '
                                 'netlify_get_identity_user. It is a POST used only for lookup and changes nothing. '
                                 'Confirms whether an email is registered.',
 'netlify_mark_dev_server_activity': 'Records activity on a dev server, which extends its idle timeout. No other '
                                     'change.',
 'netlify_notify_build_start': 'Marks a build as started and records buildbot/build version and task id. Changes build '
                               'state; not meant for normal use; cannot be reverted.',
 'netlify_provision_site_tlscertificate': "Provisions a Let's Encrypt certificate, or installs/replaces the site's "
                                          'custom TLS certificate (certificate, private key, CA chain sent in query). '
                                          'The previous certificate is replaced and cannot be restored by this API.',
 'netlify_purge_cache': 'Purges CDN cached content for the site (by cache_tags). Cache refills on demand; nothing is '
                        'lost, but the next requests hit the origin.',
 'netlify_remove_account_member': 'Removes the member from the team and ends their access. Can be undone only by '
                                  'adding the member again with netlify_add_member_to_account.',
 'netlify_reset_site_database_branch': 'Overwrites a non-production branch by re-forking it from a source branch '
                                       '(default production); all data in the branch is lost, and the new connection '
                                       'string is returned in plain text. Not recoverable unless a snapshot exists; '
                                       'force skips the in-sync check.',
 'netlify_restore_site_database_snapshot': 'Overwrites a database branch (default production) with the snapshot; all '
                                           'later changes in that branch are lost unless a new snapshot is taken '
                                           'first.',
 'netlify_restore_site_deploy': "Publishes an older deploy as the site's live production deploy, changing what "
                                'visitors see at once. Undo by restoring the previous deploy '
                                '(netlify_restore_site_deploy) or with netlify_rollback_site_deploy.',
 'netlify_rollback_site_deploy': 'Rolls the production deploy back to the deploy referenced by its rollback_id; does '
                                 'nothing if there is none. Changes the live site at once; undo by restoring the newer '
                                 'deploy with netlify_restore_site_deploy.',
 'netlify_run_site_database_migrations': "Runs the deploy's SQL migrations on the matching database branch; schema and "
                                         'data change and cannot be rolled back automatically (restore a snapshot to '
                                         'go back). dry_run=true only checks.',
 'netlify_set_env_var_value_b47b15': 'Adds or updates the value of one context on an existing environment variable; '
                                     'the previous value for that context is overwritten and cannot be recovered. The '
                                     'response returns all values.',
 'netlify_set_site_database_branch_compute_settings': "Overwrites one branch's compute settings (min_cu, max_cu, "
                                                      'sleep_timeout_seconds), which affect cost and performance. Can '
                                                      'be undone by setting the old values again.',
 'netlify_set_site_database_compute_settings': "Overwrites the site's project-level database compute settings (applies "
                                               'to new branches); affects cost. Can be undone with '
                                               'netlify_clear_site_database_compute_settings or by setting old values.',
 'netlify_show_service_instance': 'Returns one add-on instance including env variables, config, auth_url and snippets, '
                                  'which may hold API keys and secrets in plain text.',
 'netlify_show_site_tlscertificate': 'Returns certificate state, domains and expiry dates for the site; the spec shows '
                                     'no private key or certificate body.',
 'netlify_show_ticket': 'Returns an OAuth ticket (id, client_id, authorized, created_at). No token is returned here.',
 'netlify_stop_agent_runner': "Stops the run's active session; stopping happens in the background. Work done so far is "
                              'kept; start a follow-up with netlify_create_agent_runner_session.',
 'netlify_stop_agent_runner_session': 'Stops the session; stopping happens in the background. The session cannot be '
                                      'resumed but a new follow-up session can be started.',
 'netlify_transfer_dns_zone': 'Moves the DNS zone to another team (account_id, transfer_account_id, transfer_user_id '
                              'in the query). The old team loses access; only the new owner can transfer it back.',
 'netlify_unlink_site_repo': 'Unlinks the Git repository from the site and also deletes the deploy keys, the outgoing '
                             "webhooks for the repo and the site's build hooks. The deleted keys, hooks and build hook "
                             'URLs cannot be recovered; the repo can be linked again only by new setup.',
 'netlify_unlock_deploy': 'Unlocks a locked deploy so new deploys can be published again. Can be undone with '
                          'netlify_lock_deploy.',
 'netlify_update_account': "Overwrites the team's name, slug, plan type (type_id), seat block and billing "
                           'contact/details with the supplied values. Previous values are not kept; set them back by '
                           'calling it again with the old values.',
 'netlify_update_account_member': "Changes a member's role and site access (role, site_access, site_ids); the previous "
                                  'values are overwritten. Can be undone by setting the old values again (note them '
                                  'with netlify_get_account_member first).',
 'netlify_update_agent_runner': 'Updates an agent run. The spec defines no request body or query params, so as defined '
                                'it sends an empty PATCH and has no useful effect.',
 'netlify_update_agent_runner_session': 'Sets is_published on the session (publishes or unpublishes its result). Can '
                                        'be undone by calling it again with the opposite value.',
 'netlify_update_deploy_validations': 'Updates (merges/overwrites) the secrets-scan validation report of a deploy '
                                      '(body secrets_scan). The previous report is replaced and cannot be recovered; '
                                      'the response contains only scan counts and matches.',
 'netlify_update_dev_server_state': "Sets a dev server's state (state, task_id, error); an invalid transition returns "
                                    '409. Meant for the dev server runtime; a wrong state can make the server look '
                                    'stopped or failed.',
 'netlify_update_env_var': 'Replaces an environment variable and ALL of its values with the values sent; old values '
                           'are lost and cannot be recovered. The response echoes the new values.',
 'netlify_update_hook': 'Replaces the configuration of an outgoing hook with the request body. The previous settings '
                        '(target URL, event, data) are overwritten and cannot be recovered.',
 'netlify_update_plugin': 'Overwrites the pinned version of a build plugin on the site (internal-only endpoint); '
                          'affects later builds. Can be undone by setting the old pinned_version.',
 'netlify_update_service_instance': "Replaces the add-on instance's configuration with the given JSON body (PUT, no "
                                    'response body). The old config is not kept; resend the previous config to revert.',
 'netlify_update_site_63e1d4': 'Changes site settings (name, custom domains, password, force_ssl, build settings, '
                               'etc.); only the sent fields change but old values are not kept. Can be reverted only '
                               'by sending the old values again.',
 'netlify_update_site_agent_runner_hook': "Overwrites an agent runner hook's title, branch, prompt and agent. The "
                                          'previous values are not kept.',
 'netlify_update_site_asset': "Sets the state of an asset (e.g. uploaded) via the 'state' query param; the previous "
                              'state is overwritten. Can be set back by calling it again.',
 'netlify_update_site_build_hook': 'Replaces title and branch of a build hook; old values are overwritten. The URL is '
                                   'unchanged.',
 'netlify_update_site_build_log': "Appends a message (message, error, section) to a build's log. Entries cannot be "
                                  'removed afterwards.',
 'netlify_update_site_deploy': 'Changes an existing deploy (files, functions, config, env) by PUT with the body sent; '
                               'the previous deploy definition is overwritten and cannot be recovered.',
 'netlify_update_site_dev_server_hook': "Overwrites a dev server hook's title, branch and type. The previous values "
                                        'are not kept.',
 'netlify_update_site_metadata': "Replaces the site's whole metadata object with the body sent; old metadata is lost "
                                 'and cannot be recovered.',
 'netlify_update_site_snippet': "Replaces the snippet's fields (title, general, goal and positions) with the body "
                                'sent; old content is overwritten and cannot be recovered.',
 'netlify_update_split_test': "Overwrites the split test's branch_tests configuration with the given values. Previous "
                              'values are not kept; set them back by calling again with the old values.',
 'netlify_upload_deploy_edge_function': 'Uploads the edge functions bundle (binary) for a pending deploy, addressed by '
                                        'code_sha; overwrites an earlier upload.',
 'netlify_upload_deploy_file': 'Uploads one file (binary) into a deploy that is awaiting files; overwrites an earlier '
                               'upload at the same path. Only valid before the deploy is ready.',
 'netlify_upload_deploy_function': 'Uploads one function bundle (binary) into a pending deploy; overwrites an earlier '
                                   'upload of the same name. Runtime, timeout and invocation_mode are set via the '
                                   'query.',
 'netlify_upload_deploy_server': 'Uploads the Netlify Server bundle (binary) for a pending deploy, addressed by '
                                 'code_sha; overwrites an earlier upload.'}
EFFECTS.update({
    "netlify_list_accounts_for_user": "Returns team accounts with billing contact details, plan and payment fields; payment method ids and prices are withheld.",
    "netlify_get_account_09623e": "Returns one team account with billing contact details and plan; payment method ids and prices are withheld.",
    "netlify_get_agent_runner_diff": "Returns the code diff produced by an agent runner (source code); may be large, use page and per_page.",
    "netlify_list_agent_runner_sessions": "Returns agent runner sessions; prompts, interactions and result diffs are withheld.",
    "netlify_get_agent_runner_session": "Returns one agent runner session; prompt, interactions and result diff are withheld.",
})
EFFECTS.update({
    "netlify_upload_deploy_function": "Text content only: the body is sent as UTF-8, so binary (zip) bundles cannot be uploaded with this tool. Replaces the function in the draft deploy.",
    "netlify_upload_deploy_server": "Text content only: the body is sent as UTF-8, so binary bundles cannot be uploaded with this tool. Replaces the server code in the draft deploy.",
    "netlify_upload_deploy_edge_function": "Text content only: the body is sent as UTF-8, so binary bundles cannot be uploaded with this tool. Replaces the edge function in the draft deploy.",
})
EFFECTS.update({
    "netlify_get_site_file_by_path_name": "With raw=true the file body is not returned (it would bypass withholding); only file metadata comes back.",
    "netlify_get_deploy_file_by_path_name": "With raw=true the file body is not returned (it would bypass withholding); only file metadata comes back.",
    "netlify_list_site_submissions_b11bde": "Returns form submissions; submitted content (body, summary, data, human-readable fields) is withheld.",
    "netlify_list_form_submissions_b0b6bd": "Returns form submissions; submitted content (body, summary, data, human-readable fields) is withheld.",
    "netlify_list_form_submission": "Returns a form submission; submitted content (body, summary, data, human-readable fields) is withheld.",
})
EFFECTS["netlify_upload_deploy_file"] = "Text content only: the body is sent as UTF-8, so binary files cannot be uploaded with this tool. Adds or replaces one file in the draft deploy."
