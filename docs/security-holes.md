# Holes found in TaskTrail, and how they were fixed

## 1. Anyone could list everyone's projects
- **How:** Log in as any user, and open /projects.
- **Cause:** list_projects() had no filter on the owner.
- **Fix:** Added `where(Project.user_id == user.id)`. Commit: "Scope the project list..."

## 2. Anyone could read, edit and delete anyone's project and tasks
- **How:** Change the id in the address, e.g. /projects/4.
- **Cause:** get_project_or_404() only checked that the project existed.
- **Fix:** It now also checks that the project belongs to the current user.
  Everything goes through that one function. Commit: "Only look up projects..."

## 3. New projects were given to user 1
- **How:** Log in as grace, create a project, and see it belongs to ada.
- **Cause:** A temporary patch in add_project().
- **Fix:** Pass the current user in. Commit: "Give new projects to..."

## Not exploitable yet, but guarded
- Tags could be mixed between users. add_tag_to_task() derives the tag's
  owner from the task.