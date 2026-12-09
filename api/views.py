
import json

from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt

from user import User
from team import Team
from project_board import ProjectBoard


SERVICES = {
    "users": User(),
    "teams": Team(),
    "boards": ProjectBoard(),
}

# Only expose supported API methods.
ALLOWED_ACTIONS = {
    "users": {
        "create_user",
        "list_users",
        "describe_user",
        "update_user",
        "get_user_teams",
    },
    "teams": {
        "create_team",
        "list_teams",
        "describe_team",
        "update_team",
        "add_users_to_team",
        "remove_users_from_team",
        "list_team_users",
    },
    "boards": {
        "create_board",
        "close_board",
        "add_task",
        "update_task_status",
        "list_boards",
        "export_board",
    },
}

NO_PAYLOAD_ACTIONS = {"list_users", "list_teams"}


@csrf_exempt
def dispatch(request, resource, action):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    service = SERVICES.get(resource)

    if service is None or action not in ALLOWED_ACTIONS.get(resource, set()):
        return JsonResponse(
            {"error": "Unknown API endpoint."},
            status=404
        )

    try:
        if action in NO_PAYLOAD_ACTIONS:
            result = getattr(service, action)()
        else:
            payload = request.body.decode("utf-8") or "{}"
            result = getattr(service, action)(payload)

        # Convert JSON strings into Python objects.
        if isinstance(result, str):
            result = json.loads(result)

        if result is None:
            result = {}

        return JsonResponse(
            result,
            safe=not isinstance(result, list)
        )

    except (ValueError, KeyError, TypeError) as exc:
        return JsonResponse({"error": str(exc)}, status=400)
