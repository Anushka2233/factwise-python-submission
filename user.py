from user_base import UserBase
from services.common import (bounded_text, collection, dump_response, get_record,
                             new_id, now, parse_request, save)


class User(UserBase):
    def create_user(self, request: str) -> str:
        data = parse_request(request)
        name = bounded_text(data, "name", 64)
        display_name = bounded_text(data, "display_name", 64)
        users = collection("users")
        if any(item["name"].casefold() == name.casefold() for item in users.values()):
            raise ValueError("User name must be unique.")
        user_id = new_id()
        users[user_id] = {
            "id": user_id, "name": name, "display_name": display_name,
            "creation_time": now()
        }
        save("users", users)
        return dump_response({"id": user_id})

    def list_users(self) -> str:
        users = collection("users")
        return dump_response([
            {key: user[key] for key in ("name", "display_name", "creation_time")}
            for user in users.values()
        ])

    def describe_user(self, request: str) -> str:
        data = parse_request(request)
        user = get_record(collection("users"), data.get("id"), "User")
        return dump_response({key: user[key] for key in
                              ("name", "display_name", "creation_time")})

    def update_user(self, request: str) -> str:
        data = parse_request(request)
        users = collection("users")
        user = get_record(users, data.get("id"), "User")
        changes = data.get("user")
        if not isinstance(changes, dict):
            raise ValueError("'user' must be an object.")
        if "name" in changes and changes["name"] != user["name"]:
            raise ValueError("User name cannot be updated.")
        if "display_name" in changes:
            user["display_name"] = bounded_text(changes, "display_name", 128)
        save("users", users)
        return dump_response({})

    def get_user_teams(self, request: str) -> str:
        data = parse_request(request)
        get_record(collection("users"), data.get("id"), "User")
        teams = collection("teams")
        result = []
        for team in teams.values():
            if data["id"] in team["users"]:
                result.append({key: team[key] for key in
                               ("name", "description", "creation_time")})
        return dump_response(result)
