import json
from functools import wraps
from typing import Any, Callable

from django.contrib.auth import authenticate, login, logout
from django.forms import BaseForm
from django.forms.models import model_to_dict
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import ProfileForm, SignupForm
from .models import User

ViewFunc = Callable[..., JsonResponse]

PROFILE_FIELDS = ("username", "email", "date_of_birth")


def user_to_dict(user: User) -> dict[str, Any]:
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "date_of_birth": user.date_of_birth.isoformat() if user.date_of_birth else None,
    }


def error_response(message: str, status: int) -> JsonResponse:
    return JsonResponse({"errors": {"__all__": [message]}}, status=status)


def form_error_response(form: BaseForm) -> JsonResponse:
    errors = {
        field: [error["message"] for error in field_errors]
        for field, field_errors in form.errors.get_json_data().items()
    }
    return JsonResponse({"errors": errors}, status=400)


def parse_json(request: HttpRequest) -> dict[str, Any] | None:
    try:
        data = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def api_login_required(view: ViewFunc) -> ViewFunc:
    @wraps(view)
    def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> JsonResponse:
        if not request.user.is_authenticated:
            return error_response("Authentication required.", 401)
        return view(request, *args, **kwargs)

    return wrapper


@require_GET
@ensure_csrf_cookie
def csrf(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"detail": "CSRF cookie set."})


@require_POST
def signup(request: HttpRequest) -> JsonResponse:
    data = parse_json(request)
    if data is None:
        return error_response("Request body must be a JSON object.", 400)
    form = SignupForm(data)
    if not form.is_valid():
        return form_error_response(form)
    user = form.save()
    login(request, user)
    return JsonResponse({"user": user_to_dict(user)}, status=201)


@require_POST
def login_view(request: HttpRequest) -> JsonResponse:
    data = parse_json(request)
    if data is None:
        return error_response("Request body must be a JSON object.", 400)
    user = authenticate(
        request,
        username=str(data.get("username", "")),
        password=str(data.get("password", "")),
    )
    if user is None:
        return error_response("Invalid username or password.", 401)
    login(request, user)
    return JsonResponse({"user": user_to_dict(user)})


@require_POST
def logout_view(request: HttpRequest) -> JsonResponse:
    logout(request)
    return JsonResponse({"detail": "Logged out."})


@require_GET
def me(request: HttpRequest) -> JsonResponse:
    if not request.user.is_authenticated:
        return JsonResponse({"user": None})
    return JsonResponse({"user": user_to_dict(request.user)})


@require_http_methods(["GET", "PATCH"])
@api_login_required
def profile(request: HttpRequest) -> JsonResponse:
    user = request.user
    if request.method == "GET":
        return JsonResponse({"user": user_to_dict(user)})
    data = parse_json(request)
    if data is None:
        return error_response("Request body must be a JSON object.", 400)
    current = model_to_dict(user, fields=PROFILE_FIELDS)
    form = ProfileForm({**current, **data}, instance=user)
    if not form.is_valid():
        return form_error_response(form)
    form.save()
    return JsonResponse({"user": user_to_dict(user)})