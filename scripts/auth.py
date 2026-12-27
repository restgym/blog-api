"""
Blog - Authentication script of the proxy
Signs up at the first request (the first user of the API is also an administrator), signs in, and adds the access token
to every request. The token lasts for the whole run (see entrypoint.sh). The only request that would end the session is
the deletion of the user of the proxy: it is blocked (471), however it is written
"""
import json
import re
import unicodedata
from urllib.parse import unquote

import requests
from mitmproxy import ctx, http

SIGN_UP_URL = "http://localhost:8080/api/auth/signup"
SIGN_IN_URL = "http://localhost:8080/api/auth/signin"
USER = {"firstName": "RESTgym", "lastName": "Proxy", "username": "restgymproxy", "password": "Password123", "email": "restgym-proxy@restgym.com"}
USER_PATH = re.compile(r"^/api/users/([^/]+)/?$")


# A username as the database compares it: without case, accents and trailing spaces
def normalize_username(username):
    text = unicodedata.normalize("NFKD", username)
    return "".join(c for c in text if not unicodedata.combining(c)).casefold().rstrip()


# Whether the API reads the request as a DELETE: also a POST with the parameter _method=delete (a feature of Spring)
def is_delete(request):
    if request.method == "DELETE":
        return True
    if request.method != "POST":
        return False
    text = request.path.partition("?")[2] + "&" + (request.get_text(strict=False) or "")
    return "_method" in unquote(text)


class Authenticate:
    def __init__(self):
        self.token = None

    def sign_in(self):
        try:
            requests.post(SIGN_UP_URL, json=USER, timeout=30)
            response = requests.post(SIGN_IN_URL, json={"usernameOrEmail": USER["username"], "password": USER["password"]}, timeout=30)
            self.token = response.json()["accessToken"]
            ctx.log.info("[AUTH] Signed in")
        except (requests.RequestException, ValueError, KeyError) as e:
            ctx.log.warn(f"[AUTH] Sign-in failed: {e}")

    def request(self, flow):
        if self.token is None:
            self.sign_in()
        match = USER_PATH.match(unquote(flow.request.path.partition("?")[0]))
        if match and normalize_username(match.group(1)) == USER["username"] and is_delete(flow.request):
            flow.response = http.HTTPResponse.make(
                471,
                json.dumps({"message": "Blocked by RESTgym: the request would end the session of the proxy (deletion of its user)"}),
                {"Content-Type": "application/json", "X-RESTgym-Blocked": "true"})
            flow.response.reason = "Blocked by RESTgym"
            return
        if self.token:
            flow.request.headers["Authorization"] = "Bearer " + self.token


addons = [Authenticate()]
