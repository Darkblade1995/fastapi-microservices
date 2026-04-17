import os
import httpx
from jose import JWTError, jwt
from fastapi import APIRouter, Request, Response, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

ITEM_SERVICE_URL = os.getenv("ITEM_SERVICE_URL", "http://127.0.0.1:8001")
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://127.0.0.1:8002")
SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey123")
ALGORITHM = "HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")

router = APIRouter()

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

async def forward_request(request: Request, base_url: str) -> Response:
    url = f"{base_url}{request.url.path}"
    if request.url.query:
        url += f"?{request.url.query}"

    body = await request.body()

    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=url,
                headers=dict(request.headers),
                content=body,
            )
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.headers.get("content-type"),
            )
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail="Service unavailable")

# Rutas públicas — no requieren token
@router.api_route("/users/login", methods=["POST"])
async def login(request: Request):
    return await forward_request(request, USER_SERVICE_URL)

@router.api_route("/users", methods=["POST"])
async def register(request: Request):
    return await forward_request(request, USER_SERVICE_URL)

# Rutas protegidas — requieren token
@router.api_route("/items/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def items_gateway(request: Request, path: str, token: str = Depends(oauth2_scheme)):
    verify_token(token)
    return await forward_request(request, ITEM_SERVICE_URL)

@router.api_route("/items", methods=["GET", "POST"])
async def items_gateway_root(request: Request, token: str = Depends(oauth2_scheme)):
    verify_token(token)
    return await forward_request(request, ITEM_SERVICE_URL)

@router.api_route("/users/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def users_gateway(request: Request, path: str, token: str = Depends(oauth2_scheme)):
    verify_token(token)
    return await forward_request(request, USER_SERVICE_URL)

@router.api_route("/users", methods=["GET"])
async def users_gateway_root(request: Request, token: str = Depends(oauth2_scheme)):
    verify_token(token)
    return await forward_request(request, USER_SERVICE_URL)