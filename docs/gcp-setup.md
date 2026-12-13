# Google Cloud setup record

## Done by hand

| Date       | What                                                                              | Why it can't be automated                                                 |
|------------|-----------------------------------------------------------------------------------|---------------------------------------------------------------------------|
| 2026-12-11 | Created a billing account                                                         | It's my payment details                                                   |
| 2026-12-11 | Created the project `<project ID>` and linked billing                             | Terraform needs a project to exist                                        |
| 2026-12-11 | Created a budget alert: 20 USD, alerts at 50%, 90% and 100%                       | I wanted it in place before anything costs money                          |
| 2026-12-11 | Installed `gcloud` and signed in (twice)                                          | The tools need credentials to start                                       |
| 2026-12-11 | Enabled `serviceusage.googleapis.com` and `cloudresourcemanager.googleapis.com`   | Terraform needs them to enable other APIs                                 |
| 2026-12-12 | Created the state bucket (uniform access, public access prevented, versioning on) | Terraform needs somewhere to keep its state before it can create anything |

## Choices

- Project ID: `gaboli-e63b1`
- Region: `us-west1`
- Why this region: Geographically closest to Seattle

## Services enabled
| NAME                                  | TITLE                                     |
|---------------------------------------|-------------------------------------------|
| `appengine.googleapis.com`            | App Engine Admin API                      |
| `appenginereporting.googleapis.com`   | App Engine                                |
| `artifactregistry.googleapis.com`     |                                           |
| `bigquery.googleapis.com`             | BigQuery API                              |
| `bigquerystorage.googleapis.com`      | BigQuery Storage API                      |
| `billingbudgets.googleapis.com`       | Cloud Billing Budget API                  |
| `cloudapis.googleapis.com`            | Google Cloud APIs                         |
| `cloudbuild.googleapis.com`           |                                           |
| `cloudresourcemanager.googleapis.com` | Cloud Resource Manager API                |
| `cloudtrace.googleapis.com`           | Cloud Trace API                           |
| `datastore.googleapis.com`            | Cloud Datastore API                       |
| `firebase.googleapis.com`             | Firebase Management API                   |
| `firebasedatabase.googleapis.com`     | Firebase Realtime Database Management API |
| `firebasedynamiclinks.googleapis.com` | Firebase Dynamic Links API                |
| `firebaseremoteconfig.googleapis.com` | Firebase Remote Config API                |
| `firebaserules.googleapis.com`        | Firebase Rules API                        |
| `googlecloudmessaging.googleapis.com` | Cloud Messaging                           |
| `identitytoolkit.googleapis.com`      | Identity Toolkit API                      |
| `logging.googleapis.com`              | Cloud Logging API                         |
| `monitoring.googleapis.com`           | Cloud Monitoring API                      |
| `run.googleapis.com`                  |                                           |
| `secretmanager.googleapis.com`        |                                           |
| `securetoken.googleapis.com`          | Token Service API                         |
| `servicemanagement.googleapis.com`    | Service Management API                    |
| `serviceusage.googleapis.com`         | Service Usage API                         |
| `sql-component.googleapis.com`        | Cloud SQL                                 |
| `storage-api.googleapis.com`          | Google Cloud Storage JSON API             |
| `storage-component.googleapis.com`    | Cloud Storage                             |
| `telemetry.googleapis.com`            | Telemetry API                             |
| `testing.googleapis.com`              | Cloud Testing API                         |

## What Terraform will create (Module 12)

- APIs: Artifact Registry, Cloud Run, Cloud SQL Admin, Secret Manager
- Service accounts: tasktrail-run, tasktrail-build, with roles from `iam-plan.md`
- An Artifact Registry repository
- A Cloud SQL instance, a database and a user
- Two secrets, with their access rules
- A Cloud Run service, public, on port 8000
- A Cloud Build trigger on pushes to `main`