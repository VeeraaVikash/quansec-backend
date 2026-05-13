from fastapi import APIRouter
from app.database import SessionLocal
from app.models.key_models import Key
from app.services.kms_service import get_key_metrics, manual_rotate_key

router = APIRouter()

# Real NIST FIPS 203/204/205 specifications
STRENGTH_MAP = {
    "Kyber512": {
        "nist_level": 1, "security_bits": 128, "standard": "FIPS 203 (ML-KEM)",
        "public_key_bytes": 800, "ciphertext_bytes": 768, "shared_secret_bytes": 32,
        "quantum_safe": True, "category": "KEM",
        "description": "ML-KEM-512 — lightweight key encapsulation for constrained environments",
    },
    "Kyber768": {
        "nist_level": 3, "security_bits": 192, "standard": "FIPS 203 (ML-KEM)",
        "public_key_bytes": 1184, "ciphertext_bytes": 1088, "shared_secret_bytes": 32,
        "quantum_safe": True, "category": "KEM",
        "description": "ML-KEM-768 — recommended default for TLS/SSH key exchange",
    },
    "Kyber1024": {
        "nist_level": 5, "security_bits": 256, "standard": "FIPS 203 (ML-KEM)",
        "public_key_bytes": 1568, "ciphertext_bytes": 1568, "shared_secret_bytes": 32,
        "quantum_safe": True, "category": "KEM",
        "description": "ML-KEM-1024 — highest security for IPsec and classified networks",
    },
    "Dilithium3": {
        "nist_level": 3, "security_bits": 192, "standard": "FIPS 204 (ML-DSA)",
        "public_key_bytes": 1952, "signature_bytes": 3293, "secret_key_bytes": 4000,
        "quantum_safe": True, "category": "Signature",
        "description": "ML-DSA-65 — recommended default for digital signatures",
    },
    "Dilithium5": {
        "nist_level": 5, "security_bits": 256, "standard": "FIPS 204 (ML-DSA)",
        "public_key_bytes": 2592, "signature_bytes": 4595, "secret_key_bytes": 4864,
        "quantum_safe": True, "category": "Signature",
        "description": "ML-DSA-87 — highest security digital signature",
    },
    "SPHINCS+-SHA256": {
        "nist_level": 3, "security_bits": 192, "standard": "FIPS 205 (SLH-DSA)",
        "public_key_bytes": 48, "signature_bytes": 16224, "secret_key_bytes": 96,
        "quantum_safe": True, "category": "Signature",
        "description": "SLH-DSA-SHA2-192s — hash-based, conservative fallback signature",
    },
    "Falcon-512": {
        "nist_level": 1, "security_bits": 128, "standard": "Round 3 (pending FIPS)",
        "public_key_bytes": 897, "signature_bytes": 666, "secret_key_bytes": 1281,
        "quantum_safe": True, "category": "Signature",
        "description": "Falcon-512 — compact lattice-based signature (pending standardization)",
    },
    "RSA-2048 (Legacy)": {
        "nist_level": 0, "security_bits": 112, "standard": "Classical (vulnerable)",
        "public_key_bytes": 256, "ciphertext_bytes": 256, "shared_secret_bytes": 0,
        "quantum_safe": False, "category": "KEM",
        "description": "RSA-2048 — quantum-vulnerable, scheduled for deprecation by CNSA 2.0",
    },
    "RSA-2048": {
        "nist_level": 0, "security_bits": 112, "standard": "Classical (vulnerable)",
        "public_key_bytes": 256, "ciphertext_bytes": 256, "shared_secret_bytes": 0,
        "quantum_safe": False, "category": "KEM",
        "description": "RSA-2048 — quantum-vulnerable, scheduled for deprecation by CNSA 2.0",
    },
}


def get_strength(algorithm):
    """Look up real NIST strength data for an algorithm."""
    return STRENGTH_MAP.get(algorithm, {
        "nist_level": 0, "security_bits": 0, "standard": "Unknown",
        "quantum_safe": False, "category": "Unknown",
        "description": "Algorithm not in NIST PQC standards",
    })


@router.get("/metrics")
def key_metrics():
    return get_key_metrics()


@router.get("/keys")
def list_keys():
    db = SessionLocal()
    keys = db.query(Key).all()
    result = []
    for k in keys:
        strength = get_strength(k.algorithm)
        result.append({
            "id": k.key_id,
            "type": k.key_type,
            "algorithm": k.algorithm,
            "usage": k.usage,
            "status": k.status,
            "rotations": k.rotation_count,
            "auto_rotate": k.auto_rotate,
            "created": k.created_at.isoformat() if k.created_at else None,
            "expires": k.expires_at.strftime("%Y-%m-%d") if k.expires_at else None,
            "strength": strength,
        })
    db.close()
    return result


@router.post("/rotate/{key_id}")
def rotate_key(key_id: str):
    return manual_rotate_key(key_id)