# FactWise Team Project Planner

A Django-based project planner with JSON APIs for users, teams, project boards, and tasks. Data is persisted in local JSON files under `db/`; board exports are written to `out/`.

## Design choices

- **Starter interfaces:** `User`, `Team`, and `ProjectBoard` extend the supplied base classes and implement every documented method. The original base files remain unchanged.
- **Django API layer:** A small Django application exposes the service methods through POST endpoints. The service classes can also be called directly with JSON strings, matching the supplied interfaces.
- **Persistence:** JSON files keep the assignment self-contained and easy to inspect. Writes use a temporary file followed by an atomic replace to reduce the chance of partially written data.
- **Identifiers and timestamps:** UUIDs avoid collisions; timestamps use timezone-aware ISO 8601 strings.
- **Validation:** Invalid JSON, missing records, duplicate names, invalid lengths, membership violations, and invalid task statuses raise `ValueError` in the service layer. HTTP requests receive a 400 response with an error message.

## Assumptions

1. `add_task` needs a `board_id`, although the sample task payload in the starter docstring omits it. The API accepts `board_id` along with `title`, `description`, `user_id`, and optional `creation_time`.
2. A team's admin is automatically its first member. The admin must remain a member; assign a different existing team member as admin before removing the current admin.
3. Task assignees must belong to the board's team.
4. Creation timestamps are generated when omitted. Supplied timestamps are stored as provided.
5. Names are compared case-insensitively for uniqueness. Re-adding a team member is harmless and does not create duplicates.
6. Empty descriptions are accepted. The stated maximum lengths are enforced.
7. The supplied interface does not define authentication or authorization, so this prototype does not add them.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

## API usage

All HTTP endpoints accept JSON via POST at `/api/<resource>/<action>/`.

Examples:
- `POST /api/users/create_user/`
- `POST /api/users/list_users/`
- `POST /api/users/describe_user/`
- `POST /api/users/update_user/`
- `POST /api/users/get_user_teams/`
- `POST /api/teams/create_team/`
- `POST /api/teams/list_teams/`
- `POST /api/teams/describe_team/`
- `POST /api/teams/update_team/`
- `POST /api/teams/add_users_to_team/`
- `POST /api/teams/remove_users_from_team/`
- `POST /api/teams/list_team_users/`
- `POST /api/boards/create_board/`
- `POST /api/boards/close_board/`
- `POST /api/boards/add_task/`
- `POST /api/boards/update_task_status/`
- `POST /api/boards/list_boards/`
- `POST /api/boards/export_board/`

The service classes can also be used directly:

```python
import json
from user import User

users = User()
created = json.loads(users.create_user(json.dumps({
    "name": "alex",
    "display_name": "Alex"
})))
print(created["id"])
```

## Storage and submission

Runtime data files are created in `db/`; exported text files are created in `out/`. Both directories are excluded from the submission ZIP. Install dependencies from `requirements.txt`; do not include virtual environments or installed libraries.
