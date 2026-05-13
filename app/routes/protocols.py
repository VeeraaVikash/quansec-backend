from fastapi import APIRouter
from app.services.protocol_simulator import (
    get_protocol_overview,
    get_ipsec_tunnels,
)

router = APIRouter()


@router.get("/overview")
def protocol_overview():
    """Unified view of all 3 protocols — TLS, SSH, IPsec."""
    return get_protocol_overview()


@router.get("/ipsec/tunnels")
def ipsec_tunnels():
    """Active IPsec tunnels."""
    return get_ipsec_tunnels()