from fastapi import HTTPException
from fastapi import status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.encoders import jsonable_encoder

async def success_response(message="Success", data=None):
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=jsonable_encoder({
            "success": True,
            "message": message,
            "data": data,
        }),
    )

async def error_response(message="Error", data=None):
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail = {
            "success": False,
            "message": message,
            "data": data,
        }
    )


async def validation_error_response(message="Validation failed", data=None):
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail={
            "success": False,
            "message": message,
            "data": data,
        }
    )


async def not_found_response(message="Resource not found", data=None):
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail = {
            "success": False,
            "message": message,
            "data": data,
        }
    )

async def unauthorized_response(message="Unauthorized", data=None):
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail = {
            "success": False,
            "message": message,
            "data": data,
        }
    )

async def redirect_response(url: str):
    return RedirectResponse(
        url=url, 
        status_code=status.HTTP_302_FOUND
    )



async def forbidden_response(message="Forbidden", data=None):
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={
            "success": False,
            "message": message,
            "data": data,
        },
    )

async def conflict_response(message="Conflict", data=None):
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "success": False,
            "message": message,
            "data": data,
        },
    )


async def http_exception_handler(request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder({
            "success": False,
            "message": exc.detail if isinstance(exc.detail, str) else "Request failed",
            "data": None if isinstance(exc.detail, str) else exc.detail,
        }),
    )


async def validation_exception_handler(request, exc: RequestValidationError):
    return await validation_error_response(
        message="Validation failed",
        data=exc.errors(),
   )
