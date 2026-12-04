from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core import cache_publico
from app.core.database import get_db
from app.schemas.cobertura import CoberturaResponse
from app.services import cobertura_service

router = APIRouter(prefix="/api/cobertura", tags=["cobertura"])


@router.get("", response_model=CoberturaResponse)
def obter_cobertura(session: Annotated[Session, Depends(get_db)]) -> CoberturaResponse:
    return cache_publico.obter_ou_carregar(
        ("cobertura",), lambda: cobertura_service.obter_painel(session)
    )
