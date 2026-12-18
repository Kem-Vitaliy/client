import base64, secrets, hashlib, requests
from urllib.parse import urlencode
from django.shortcuts import redirect, render
from django.http import JsonResponse
from django.conf import settings as cfg
from django.db import transaction
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
from .models import External, User
from .identity import Pair


@never_cache
@require_GET
def start(request):
    if not cfg.GITHUB_ID or not cfg.GITHUB_SECRET:
        return JsonResponse({"status": 503, "title": "OAuth unavailable"}, status=503)
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(48)
    request.session.cycle_key()
    request.session["oauth"] = [state, verifier]
    request.session["oauth_web"] = request.GET.get("web") == "1"
    request.session.set_expiry(600)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .decode()
        .rstrip("=")
    )
    return redirect(
        "https://github.com/login/oauth/authorize?"
        + urlencode(
            dict(
                client_id=cfg.GITHUB_ID,
                redirect_uri=cfg.CALLBACK,
                state=state,
                code_challenge=challenge,
                code_challenge_method="S256",
            )
        )
    )


@never_cache
@require_GET
def callback(request):
    state, verifier = request.session.pop("oauth", ["", ""])
    web = request.session.pop("oauth_web", False)
    code = request.GET.get("code", "")
    if (
        not state
        or not secrets.compare_digest(
            state.encode(), request.GET.get("state", "").encode()
        )
        or not 1 <= len(code) <= 512
    ):
        return JsonResponse({"status": 400, "title": "Invalid callback"}, status=400)
    try:
        r = requests.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data=dict(
                client_id=cfg.GITHUB_ID,
                client_secret=cfg.GITHUB_SECRET,
                code=code,
                redirect_uri=cfg.CALLBACK,
                code_verifier=verifier,
            ),
            timeout=5,
            allow_redirects=False,
        )
        r.raise_for_status()
        token = r.json()["access_token"]
        profile = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": "Bearer " + token},
            timeout=5,
            allow_redirects=False,
        )
        profile.raise_for_status()
        uid = int(profile.json()["id"])
    except (KeyError, ValueError, TypeError, requests.RequestException):
        return JsonResponse(
            {"status": 502, "title": "Provider unavailable"}, status=502
        )
    with transaction.atomic():
        identity = External.objects.filter(github_id=uid).first()
        if identity is None:
            user = User.objects.create_user(
                username="gh_" + secrets.token_hex(16), password=None
            )
            identity = External.objects.create(github_id=uid, user=user)
        if not identity.user.is_active:
            return JsonResponse({"status": 403}, status=403)
        refresh = Pair.get_token(identity.user)
    tokens = {"access": str(refresh.access_token), "refresh": str(refresh)}
    if web:
        return render(request, "learn/oauth.html", {"tokens": tokens})
    return JsonResponse(tokens)
