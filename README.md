# Blog API for RESTgym

The integration of Blog API in [RESTgym](https://github.com/restgym/restgym). It is a Git submodule of RESTgym (`apis/blog/`) and does not work on its own.

## The API

Management of a blog, with posts, comments, categories, tags, albums, photos, todos and users.

- **Version:** 0.0.1-SNAPSHOT (commit `29a2558`)
- **Original repository:** https://github.com/osopromadze/Spring-Boot-Blog-REST-API
- **License:** AGPL-3.0
- **Domain:** Content management
- **Technology:** Java 11, Spring Boot 2.1.8, MySQL
- **Original specification:** OpenAPI 3.0, written for the WebFuzzing Dataset
- **Operations:** 52
- **Authentication:** JWT, handled by the proxy
- **External services:** None

## How RESTgym runs it

The API runs on port 8080, with MySQL in the same container. The database is created when the image is built, with the schema of the original repository (`database/`). It has no data, except the two roles.

## Authentication

At the first request, the proxy signs up a user, signs in, and adds its token to all the requests of the tools. The first user of the API is also an administrator, so the proxy can use all the operations. The tokens last 24 days instead of 1 hour (`jwtExpirationInMs` in `entrypoint.sh`), so that of the proxy never expires during a run.

The proxy blocks the deletion of its own user (`DELETE /api/users/{username}`), and answers `471 Blocked by RESTgym`. The other deletions are forwarded.

## Changes to the API

None. `blog-api.jar` is built from the code of the original repository, without changes. RESTgym only sets the address and credentials of the database, in `entrypoint.sh`.

## Specifications

| Folder in `specifications/` | Content | Operations |
|---|---|---|
| `original/` | As provided by the WebFuzzing Dataset, unchanged | 52 |
| `standardized/` | The original adapted to RESTgym, given to the tools by default | 52 |
| `corrected/` | The standardized one, fixed to match the implementation | 52 |

### Original

OpenAPI 3.0.0 in JSON. We found no specification in the original repository, so RESTgym uses the one written by the developers of the WebFuzzing Dataset. It does not describe two operations, `POST /api/auth/signup` and `POST /api/auth/signin`.

Source: [`blogapi.json`](https://github.com/WebFuzzing/Dataset/blob/915859080da033fc36feae54bab3ad4a7b04e872/jdk_8_maven/cs/rest/original/blogapi/src/main/resources/static/blogapi.json) in the WebFuzzing Dataset.

### Standardized

Changes from the original:

- **Server:** `http://localhost:8080` instead of `http://localhost:30120`.

### Corrected

Changes from the standardized specification:

- **Data of the signed-in user removed:** 11 operations have the properties of the signed-in user (e.g., `authorities` and `password`) as query parameters, and `PUT /api/todos/{id}/complete` and `PUT /api/todos/{id}/unComplete` have them as a body. The API does not read them from the request.
- **`PUT /api/users/setOrUpdateInfo`:** the body has the address, the company and the contacts of the user (e.g., `street` and `companyName`). In the original, it has the properties of the signed-in user, and the API answers 400.
- **Bodies:** they are required, with their required fields and the lengths that the API checks. `address` and `company` are objects and `tags` is an array, not strings. The fields that the API ignores or sets by itself (e.g., `id` and `createdAt`) are removed.
- **Query parameters:** `email` and `username` are required to check their availability, and `size` is from 1 to 30.

Some behaviors are not described:

- The fields of the responses: as in the original, the response schemas are objects without properties.

## Known behavior

These behaviors come from the original API, and RESTgym keeps them:

- 20 operations on posts, comments, categories and tags always answer 500, except to invalid requests, and so does `GET /api/tags` as soon as a tag exists. The code needs the table `categories` and the column `category_id` of `posts`, which are not in the database of the original repository.
- `PUT /api/users/{username}/giveAdmin` and `PUT /api/users/{username}/takeAdmin` always answer 500 for an existing user, for an error in the code.
- A user can only delete itself: for the other users, `DELETE /api/users/{username}` answers 403, also to an administrator.
- `PUT /api/users/{username}` does not change the username and the email.
- The API answers 404 without a body for something that does not exist.
- `GET /api/albums` answers 500 as soon as an album exists, unless its user has an address (see the next point).
- When a user has an address, some operations answer 200 with a body that is not valid JSON (e.g., `GET /api/users/{username}/profile`, `GET /api/albums` and `PUT /api/albums/{id}`). The address contains its position, which contains the address again, without end: the API stops after more than 100,000 characters, and adds the error to the response already started. RESTgym does not count these responses as 5XX.

## Changes since RESTgym 2

- **Authentication:** the token of the proxy no longer expires during a run. It lasted 1 hour, so the last requests of a run of 60 minutes could be rejected.
- **User of the proxy:** the proxy blocks its deletion. In RESTgym 2 a tool could delete it, and lose the access to the operations that need it.

The specification has the same operations.

The results of this API in RESTgym 3 are not comparable with those in RESTgym 2.

Other changes, common to all the APIs, are in [the list of the APIs of RESTgym](https://github.com/restgym/restgym/blob/main/apis/README.md#changes-since-restgym-2).
