# TaskTrail

## Description

TaskTrail is a web app for organizing projects and tasks. Each user
has their own projects, and each project has its own tasks. I'm
building it while learning web development with Python and Flask.

## Features

- Create, edit and delete projects and tasks
- Tasks have a status, a priority and an optional due date
- Tags, with a many-to-many link to tasks
- User accounts: register, log in and log out, with hashed passwords
- Every user sees only their own projects and tasks
- Data is saved in a SQLite database, and survives restarts
- Forms with validation and CSRF protection

## Sample accounts (development only)

After `make seed`, you can log in with:

| Email             | Password         |
|-------------------|------------------|
| ada@example.com   | ada-password-1   |
| grace@example.com | grace-password-1 |

These passwords are public. Never use anything like them on a real site.

## Known limitations

- The `SECRET_KEY` is a development placeholder in the code. **Do not deploy this
  app yet.**
- No password reset, "remember me", email confirmation or rate limiting
- Tags can't be added or removed from the pages yet

## Getting started

*"After installing, run `make hooks` once to turn on the pre-commit test check."*
1. Install the dependencies: `uv sync`
2. Build the database: `make upgrade`
3. Load the sample data: `make seed`
4. Run the app: `make run`, then open http://localhost:8000

## Author

Charles Burrell

## Contact

- Email: [deltafront@gmail.com](mailto:deltafront@gmail.com)
- GitHub: [charles-burrell-3](https://github.com/charles-burrell-3)

## Installation
The following details how to install all the prerequisites for this project:
* [Python](https://www.python.org/) (3.13)
* [Make](https://www.gnu.org/software/make/)
* [Git Command Line Client](https://git-scm.com/downloads)
* [UV](https://docs.astral.sh/uv/)
* [Terraform](https://www.hashicorp.com/en/products/terraform)
* Package Managers:
  * MacOS: [Homebrew](https://brew.sh/)
  * Windows:[Chocolatey](https://chocolatey.org/)
  * Linux: [Homebrew](https://brew.sh/)

## Database design

TaskTrail's data model is described in `docs/er-diagram.md`.

The `sql/` folder has practice scripts that build a small TaskTrail database in
SQLite. To build it and run the tag queries:

    sqlite3 practice.db ".read sql/04-tags.sql"

### Package managers
#### MacOS
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
Here's what to expect:

- It explains what it's about to do, and asks you to press `Return` to
  continue.
- It asks for your password. Type it and press `Return`. Nothing shows as
  you type, which is normal.
- It may install Apple's **Command Line Tools** first. That can take a few
  minutes. Be patient and let it finish.
- At the very end, it prints a section called **Next steps**, with two
  lines to run so your Terminal can find Homebrew. **Copy and run those two
  lines.** They're easy to miss, and skipping them is the most common
  reason Homebrew "doesn't work" after installing.

When it's done, close Terminal completely and open a new one.

### Windows (PowerShell, Administrator)
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = `
  [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString(
  'https://community.chocolatey.org/install.ps1'))
```
It prints a lot of text and finishes by telling you Chocolatey is ready.
When it's done, close PowerShell and open a new Administrator window.

### Python
#### macOS:
```bash
brew install python
brew install --cask visual-studio-code
```
#### Windows (PowerShell, Administrator):
```powershell
choco install python vscode -y
```
### UV
#### MacOS
```bash
brew install uv
```
#### Windows
```powershell
choco install uv -y
```

## Python dependencies
* [Ruff](https://docs.astral.sh/ruff/formatter/) - Code linter and formatter
* [PyTest](https://docs.pytest.org/en/stable/) - Python testing framework
* [PyTest-Cov](https://pypi.org/project/pytest-cov/) - Code coverage report for Pytest
* [Flask](https://flask.palletsprojects.com/en/stable/) - A lightweight WSGI web application framework


## Make Targets

| Command              | Purpose                                                                                                  |
|----------------------|----------------------------------------------------------------------------------------------------------|
| `help`               | Prints out all available targets                                                                         |
| `update`             | Locks any newly added dependencies and syncs them                                                        |
| `hello`              | Runs the initial `hello.py` test script                                                                  |
| `lint`               | Checks source code files for correct syntax and bug smells                                               |
| `install`            | Installs all required Python dependencies                                                                |
| `test`               | Runs all tests  and opens test coverage report                                                           |
| `coverage`           | Opens the coverage report (when coverage has failed)                                                     |
| `run`                | Runs the local dev server                                                                                |
| `routes`             | Prints out all of the available routes                                                                   |
| `seed`               | Creates and populates database                                                                           |
| `upgrade`            | Applies upgrades to the DB                                                                               |
| `downgrade`          | Applies downgrades to the DB                                                                             |
| `hooks`              | Installs the GitHub precommit hooks                                                                      |
| `up`                 | Builds and runs the Docker image and container for this application                                      |
| `up-dev`             | Builds and runs the Docker image and container for this application in DEV mode                          |
| `logs`               | Tails the logs for the Docker started using `docker-dev` above                                           |
| `shell`              | Opens a shell to the running dev Docker instance                                                         |
| `down`               | Stops running Docker instances                                                                           |
| `docker-build`       | Builds the docker image                                                                                  |
| `docker-build-amd64` | Builds the docker image for AMD64                                                                        |
| `docker-stop`        | Stop the app's containers, but keep them (and their data) so they can be started again                   |
| `docker-clean`       | Removes the project's containers and network, and the tasktrail image while keeping any database volumes |
| `docker-clean-all`   | `docker-clean` plus removes database volumes                                                             |
| `psql`               | Starts a Docker Container with PostGres                                                                  |
| `docker-upgrade`     | Applies any migrations that haven't run yet                                                              | 
| `docker-seed`        | Wipes the app's sample data and reloads it (the seed command deletes users and recreates them)           | 
| `docker-reset-data`  | Deletes the volume, restarts everything, then runs the migrations and the seed                           | 
                                                                               |
