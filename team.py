from team_base import TeamBase
from services.common import (bounded_text, collection, dump_response, get_record,
                             new_id, now, parse_request, save)


class Team(TeamBase):
    def create_team(self, request: str) -> str:
        data = parse_request(request)
        name = bounded_text(data, "name", 64)
        description = bounded_text(data, "description", 128, required_field=False)
        admin_id = data.get("admin")
        users = collection("users")
        get_record(users, admin_id, "Admin user")
        teams = collection("teams")
        if any(team["name"].casefold() == name.casefold() for team in teams.values()):
            raise ValueError("Team name must be unique.")
        team_id = new_id()
        teams[team_id] = {
            "id": team_id, "name": name, "description": description,
            "creation_time": now(), "admin": admin_id, "users": [admin_id]
        }
        save("teams", teams)
        return dump_response({"id": team_id})

    def list_teams(self) -> str:
        return dump_response([
            {key: team[key] for key in ("name", "description", "creation_time", "admin")}
            for team in collection("teams").values()
        ])

    def describe_team(self, request: str) -> str:
        data = parse_request(request)
        team = get_record(collection("teams"), data.get("id"), "Team")
        return dump_response({key: team[key] for key in
                              ("name", "description", "creation_time", "admin")})

    def update_team(self, request: str) -> str:
        data = parse_request(request)
        teams = collection("teams")
        team = get_record(teams, data.get("id"), "Team")
        changes = data.get("team")
        if not isinstance(changes, dict):
            raise ValueError("'team' must be an object.")
        if "name" in changes:
            name = bounded_text(changes, "name", 64)
            if any(tid != data["id"] and item["name"].casefold() == name.casefold()
                   for tid, item in teams.items()):
                raise ValueError("Team name must be unique.")
            team["name"] = name
        if "description" in changes:
            team["description"] = bounded_text(changes, "description", 128,
                                                required_field=False)
        if "admin" in changes:
            get_record(collection("users"), changes["admin"], "Admin user")
            if changes["admin"] not in team["users"]:
                raise ValueError("Team admin must be a member of the team.")
            team["admin"] = changes["admin"]
        save("teams", teams)
        return dump_response({})

    def add_users_to_team(self, request: str):
        data = parse_request(request)
        teams = collection("teams")
        team = get_record(teams, data.get("id"), "Team")
        members = data.get("users")
        if not isinstance(members, list) or len(members) > 50:
            raise ValueError("'users' must be a list containing at most 50 user IDs.")
        users = collection("users")
        for user_id in members:
            get_record(users, user_id, "User")
        updated = list(dict.fromkeys(team["users"] + members))
        if len(updated) > 50:
            raise ValueError("A team cannot contain more than 50 users.")
        team["users"] = updated
        save("teams", teams)
        return dump_response({})

    def remove_users_from_team(self, request: str):
        data = parse_request(request)
        teams = collection("teams")
        team = get_record(teams, data.get("id"), "Team")
        members = data.get("users")
        if not isinstance(members, list) or len(members) > 50:
            raise ValueError("'users' must be a list containing at most 50 user IDs.")
        if team["admin"] in members:
            raise ValueError("The team admin cannot be removed; assign another admin first.")
        for user_id in members:
            if user_id not in team["users"]:
                raise ValueError("User is not a member of this team.")
        team["users"] = [user_id for user_id in team["users"] if user_id not in members]
        save("teams", teams)
        return dump_response({})

    def list_team_users(self, request: str):
        data = parse_request(request)
        team = get_record(collection("teams"), data.get("id"), "Team")
        users = collection("users")
        return dump_response([
            {"id": user_id, "name": users[user_id]["name"],
             "display_name": users[user_id]["display_name"]}
            for user_id in team["users"]
        ])
