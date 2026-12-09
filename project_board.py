from pathlib import Path
import re

from project_board_base import ProjectBoardBase
from services.common import (bounded_text, collection, dump_response, get_record,
                             new_id, now, parse_request, save)

OUT_DIR = Path(__file__).resolve().parent / "out"


class ProjectBoard(ProjectBoardBase):
    def create_board(self, request: str):
        data = parse_request(request)
        name = bounded_text(data, "name", 64)
        description = bounded_text(data, "description", 128, required_field=False)
        team_id = data.get("team_id")
        team = get_record(collection("teams"), team_id, "Team")
        boards = collection("boards")
        if any(board["team_id"] == team_id and board["name"].casefold() == name.casefold()
               for board in boards.values()):
            raise ValueError("Board name must be unique for a team.")
        board_id = new_id()
        boards[board_id] = {
            "id": board_id, "name": name, "description": description,
            "team_id": team_id, "creation_time": data.get("creation_time") or now(),
            "status": "OPEN", "end_time": None, "tasks": []
        }
        save("boards", boards)
        return dump_response({"id": board_id})

    def close_board(self, request: str) -> str:
        data = parse_request(request)
        boards = collection("boards")
        board = get_record(boards, data.get("id"), "Board")
        if any(task["status"] != "COMPLETE" for task in board["tasks"]):
            raise ValueError("A board can only be closed when all tasks are COMPLETE.")
        board["status"] = "CLOSED"
        board["end_time"] = now()
        save("boards", boards)
        return dump_response({})

    def add_task(self, request: str) -> str:
        data = parse_request(request)
        board_id = data.get("board_id")
        boards = collection("boards")
        board = get_record(boards, board_id, "Board")
        if board["status"] != "OPEN":
            raise ValueError("Tasks can only be added to an OPEN board.")
        title = bounded_text(data, "title", 64)
        description = bounded_text(data, "description", 128, required_field=False)
        user_id = data.get("user_id")
        team = get_record(collection("teams"), board["team_id"], "Team")
        if user_id not in team["users"]:
            raise ValueError("Task assignee must be a member of the board's team.")
        if any(task["title"].casefold() == title.casefold() for task in board["tasks"]):
            raise ValueError("Task title must be unique for a board.")
        task_id = new_id()
        board["tasks"].append({
            "id": task_id, "title": title, "description": description,
            "user_id": user_id, "creation_time": data.get("creation_time") or now(),
            "status": "OPEN"
        })
        save("boards", boards)
        return dump_response({"id": task_id})

    def update_task_status(self, request: str):
        data = parse_request(request)
        status = data.get("status")
        if status not in ("OPEN", "IN_PROGRESS", "COMPLETE"):
            raise ValueError("Status must be OPEN, IN_PROGRESS, or COMPLETE.")
        boards = collection("boards")
        for board in boards.values():
            for task in board["tasks"]:
                if task["id"] == data.get("id"):
                    if board["status"] != "OPEN":
                        raise ValueError("Tasks on a closed board cannot be updated.")
                    task["status"] = status
                    save("boards", boards)
                    return dump_response({})
        raise ValueError("Task not found.")

    def list_boards(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")
        get_record(collection("teams"), team_id, "Team")
        return dump_response([
            {"id": board["id"], "name": board["name"]}
            for board in collection("boards").values()
            if board["team_id"] == team_id and board["status"] == "OPEN"
        ])

    def export_board(self, request: str) -> str:
        data = parse_request(request)
        board = get_record(collection("boards"), data.get("id"), "Board")
        users = collection("users")
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", board["name"]).strip("_") or "board"
        filename = f"{safe_name}_{board['id'][:8]}.txt"
        lines = [
            "=" * 72, f"PROJECT BOARD: {board['name']}", "=" * 72,
            f"Description : {board['description'] or '-'}",
            f"Status      : {board['status']}",
            f"Created     : {board['creation_time']}",
            f"Closed      : {board['end_time'] or '-'}",
            f"Tasks       : {len(board['tasks'])}", "-" * 72
        ]
        if not board["tasks"]:
            lines.append("No tasks have been added to this board.")
        for index, task in enumerate(board["tasks"], 1):
            assignee = users.get(task["user_id"], {}).get("display_name", "Unknown user")
            lines.extend([
                f"{index}. {task['title']} [{task['status']}]",
                f"   Assigned to : {assignee}",
                f"   Description: {task['description'] or '-'}",
                f"   Created    : {task['creation_time']}", ""
            ])
        lines.append("=" * 72)
        (OUT_DIR / filename).write_text("\n".join(lines), encoding="utf-8")
        return dump_response({"out_file": filename})
