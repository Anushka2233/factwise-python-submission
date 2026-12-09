import json
import tempfile
import unittest
from pathlib import Path

import storage
from user import User
from team import Team
from project_board import ProjectBoard


class PlannerServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_db_dir = storage.DB_DIR
        storage.DB_DIR = Path(self.temp_dir.name)
        self.users, self.teams, self.boards = User(), Team(), ProjectBoard()
        self.user_id = json.loads(self.users.create_user(json.dumps({
            "name": "sam", "display_name": "Sam"
        })))["id"]
        self.team_id = json.loads(self.teams.create_team(json.dumps({
            "name": "Platform", "description": "Core team", "admin": self.user_id
        })))["id"]

    def tearDown(self):
        storage.DB_DIR = self.old_db_dir
        self.temp_dir.cleanup()

    def test_board_lifecycle(self):
        board_id = json.loads(self.boards.create_board(json.dumps({
            "name": "Release", "description": "Release work", "team_id": self.team_id
        })))["id"]
        task_id = json.loads(self.boards.add_task(json.dumps({
            "board_id": board_id, "title": "Ship API",
            "description": "Finish API", "user_id": self.user_id
        })))["id"]
        with self.assertRaises(ValueError):
            self.boards.close_board(json.dumps({"id": board_id}))
        self.boards.update_task_status(json.dumps({
            "id": task_id, "status": "COMPLETE"
        }))
        self.boards.close_board(json.dumps({"id": board_id}))
        self.assertEqual(json.loads(self.boards.list_boards(
            json.dumps({"id": self.team_id})
        )), [])

    def test_duplicate_user_name_is_rejected(self):
        with self.assertRaises(ValueError):
            self.users.create_user(json.dumps({
                "name": "SAM", "display_name": "Another Sam"
            }))

    def test_task_cannot_be_added_to_closed_board(self):
        board_id = json.loads(self.boards.create_board(json.dumps({
            "name": "Empty", "description": "", "team_id": self.team_id
        })))["id"]
        self.boards.close_board(json.dumps({"id": board_id}))
        with self.assertRaises(ValueError):
            self.boards.add_task(json.dumps({
                "board_id": board_id, "title": "Late task",
                "description": "", "user_id": self.user_id
            }))


if __name__ == "__main__":
    unittest.main()
