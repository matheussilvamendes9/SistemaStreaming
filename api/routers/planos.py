
from fastapi import APIRouter

from api.schemas import PlanoOut
from services import plano_service

router = APIRouter(prefix="/planos", tags=["Planos"])


@router.get("", response_model=list[PlanoOut])
def listar():
    return plano_service.listar_planos()


ROTEADORES = [router]
