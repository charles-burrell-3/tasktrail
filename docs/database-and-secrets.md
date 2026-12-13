# Data and secrets

## Cloud SQL instance

| Setting             | Choice                      | Reason                                                  |
|---------------------|-----------------------------|---------------------------------------------------------|
| Name                | tasktrail-db                | Short, so the connection name stays under 71 characters |
| Version             | PostgreSQL 16               | Matches local development                               |
| Region              | `us-west1`                  | Same as Cloud Run                                       |
| Edition             | Enterprise                  | Enterprise Plus costs more and has no shared-core tier  |
| Machine             | `<a shared-core tier>`      | Cheapest, fine for learning                             |
| Availability        | One zone                    | High availability doubles the cost                      |
| Public IP           | Yes, no authorized networks | Cloud Run connects through the socket                   |
| Deletion protection | Off                         | So `terraform destroy` works. On for a real project     |

Estimated monthly cost of this instance: `<what I found on the pricing page>`

## Connection

postgresql+psycopg://tasktrail:<password>@/tasktrail?host=/cloudsql/<project>:<region>:tasktrail-db

## Secrets

| Secret                 | Holds                                | Read by       |
|------------------------|--------------------------------------|---------------|
| tasktrail-secret-key   | SECRET_KEY                           | tasktrail-run |
| tasktrail-database-url | DATABASE_URL, including the password | tasktrail-run |

## Rules

- Secrets are never in Git, in the image, or in `.env.example`
- Secret versions are pinned, not `latest`
- Terraform state is never committed and lives in a private bucket
- The instance is destroyed or stopped when I'm not using it