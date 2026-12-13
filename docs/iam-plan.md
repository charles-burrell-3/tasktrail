# IAM plan

## Identities

| Identity                                               | Type                      | Roles                                     | On what                 | Why                                       |
|--------------------------------------------------------|---------------------------|-------------------------------------------|-------------------------|-------------------------------------------|
| Me                                                     | User                      | Owner                                     | Project                 | I'm doing the setup. Terraform runs as me |
| `tasktrail-run@gaboli-e63b1.iam.gserviceaccount.com`   | Service account (runtime) | Cloud SQL Client                          | Project                 | Connect to the database                   |
| `tasktrail-run@...`                                    |                           | Secret Manager Secret Accessor            | Each secret it reads    | Read SECRET_KEY and the database password |
| `tasktrail-build@gaboli-e63b1.iam.gserviceaccount.com` | Service account (build)   | Artifact Registry Writer                  | The repository          | Push images                               |
| `tasktrail-build@...`                                  |                           | A Cloud Run deploy role (to be confirmed) | The service or project  | Deploy a new revision                     |
| `tasktrail-build@...`                                  |                           | Service Account User                      | `tasktrail-run`         | Deploy a service that runs as it          |
| `tasktrail-build@...`                                  |                           | Logs Writer                               | Project                 | Write build logs                          |
| Cloud Build service agent                              | Google-managed            | Secret Manager Secret Accessor            | The GitHub token secret | Talk to GitHub                            |

## Rules I'm following

- No service account keys, ever
- No basic roles (Owner, Editor, Viewer) for software
- Roles are granted on the narrowest resource I can
- Runtime and build use different accounts