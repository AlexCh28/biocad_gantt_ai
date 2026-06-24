from app.api.openapi import XLSX_MEDIA_TYPE
from app.main import app

EXPECTED_API_ROUTES = {
    ("get", "/health"),
    ("get", "/api/plan/seed"),
    ("post", "/api/plan/recalculate"),
    ("post", "/api/plan/import-excel"),
    ("post", "/api/plan/export-excel"),
    ("post", "/api/plan/chat"),
}


def _openapi_routes() -> set[tuple[str, str]]:
    routes: set[tuple[str, str]] = set()
    for path, operations in app.openapi()["paths"].items():
        for method in operations:
            if method in {"get", "post", "put", "patch", "delete"}:
                routes.add((method, path))
    return routes


def test_openapi_covers_all_api_routes() -> None:
    assert _openapi_routes() == EXPECTED_API_ROUTES


def test_export_excel_response_is_binary_xlsx() -> None:
    operation = app.openapi()["paths"]["/api/plan/export-excel"]["post"]
    success_response = operation["responses"]["200"]
    content = success_response["content"]

    assert XLSX_MEDIA_TYPE in content
    schema = content[XLSX_MEDIA_TYPE]["schema"]
    assert schema["type"] == "string"
    assert schema["format"] == "binary"
    assert "application/json" not in content


def test_plan_routes_document_bad_request() -> None:
    schema = app.openapi()
    for path in (
        "/api/plan/seed",
        "/api/plan/recalculate",
        "/api/plan/import-excel",
        "/api/plan/export-excel",
    ):
        method = "get" if path.endswith("/seed") else "post"
        responses = schema["paths"][path][method]["responses"]
        assert "400" in responses
        assert responses["400"]["content"]["application/json"]["schema"]["$ref"].endswith(
            "/ErrorResponse"
        )


def test_chat_route_documents_upstream_errors() -> None:
    responses = app.openapi()["paths"]["/api/plan/chat"]["post"]["responses"]
    assert {"400", "500", "502"}.issubset(responses.keys())
