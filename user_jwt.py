from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt


def createToken(data: dict) -> str:
    token: str = jwt.encode(payload=data, key="misecret", algorithm="HS256")
    return token


def validateToken(token: str) -> dict:
    data: dict = jwt.decode(token, key="misecret", algorithms=["HS256"])
    return data


class JWTBearer(HTTPBearer):
    async def __call__(self, request: Request):
        auth: HTTPAuthorizationCredentials | None = await super().__call__(request)
        if auth is None:
            raise HTTPException(status_code=403, detail="Credenciales no enviadas")
        try:
            data = validateToken(auth.credentials)
            return data
        except jwt.PyJWTError:
            raise HTTPException(status_code=403, detail="Token inválido o expirado")