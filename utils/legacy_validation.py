"""Preserve the public v3 validation envelope after moving to Pydantic 2."""

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

LEGACY_ERRORS = {
    "missing": ("value_error.missing", "field required"),
    "string_type": ("type_error.str", "str type expected"),
    "int_parsing": ("type_error.integer", "value is not a valid integer"),
    "int_type": ("type_error.integer", "value is not a valid integer"),
    "int_from_float": ("type_error.integer", "value is not a valid integer"),
    "float_parsing": ("type_error.float", "value is not a valid float"),
    "float_type": ("type_error.float", "value is not a valid float"),
    "model_attributes_type": ("type_error.dict", "value is not a valid dict"),
    "model_type": ("type_error.dict", "value is not a valid dict"),
}


async def legacy_request_validation(_request: Request, exception: RequestValidationError) -> JSONResponse:
    details = []
    for error in exception.errors():
        kind = error["type"]
        if kind == "json_invalid":
            # This error is built by FastAPI rather than Pydantic. The
            # original v3 response included an empty input and a parser reason.
            details.append({"loc": error["loc"], "msg": error["msg"], "type": kind,
                            "input": {}, "ctx": {"error": error.get("ctx", {}).get("error", "Invalid JSON")}})
            continue
        code, message = LEGACY_ERRORS.get(kind, (kind, error["msg"]))
        if kind in {"string_type", "int_type", "float_type"} and error.get("input") is None:
            code, message = "type_error.none.not_allowed", "none is not an allowed value"
        # Model validation errors in v3 did not echo the original input.
        details.append({"loc": error["loc"], "msg": message, "type": code})
    return JSONResponse({"detail": details}, status_code=422)
