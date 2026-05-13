from fastapi import APIRouter
from app.services.attack_simulator import (
    simulate_rsa_attack,
    simulate_kyber_attack,
    simulate_downgrade_attack,
)
from app.services.audit_service import log_event

router = APIRouter()


@router.post("/rsa")
def attack_rsa(bits: int = 256):
    """Factor a real RSA key live. Accepts bit sizes: 64, 128, 256, 512."""
    if bits > 512:
        return {"error": "Bit size capped at 512 for demo safety. Real RSA-2048 takes quantum computer."}
    if bits < 32:
        bits = 32

    result = simulate_rsa_attack(bits)

    log_event(
        event_type="ATTACK_SIMULATION",
        description=f"RSA-{bits} factoring attack: {result['status']} in {result['timing']['total_seconds']}s",
        severity="WARNING",
        actor="security_lab",
        source="attack_simulator"
    )

    return result


@router.post("/kyber")
def attack_kyber():
    """Attempt lattice attack on Kyber768 — proves quantum resistance."""
    result = simulate_kyber_attack()

    log_event(
        event_type="ATTACK_SIMULATION",
        description=f"Kyber768 lattice attack: {result['status']} — estimated {result['attack_simulation']['estimated_time_readable']}",
        severity="INFO",
        actor="security_lab",
        source="attack_simulator"
    )

    return result


@router.post("/downgrade")
def attack_downgrade():
    """Simulate MITM downgrade attack stripping PQC from handshake."""
    result = simulate_downgrade_attack()

    severity = "CRITICAL" if result["status"] == "DETECTED" else "WARNING"
    log_event(
        event_type="DOWNGRADE_ATTACK",
        description=f"MITM downgrade attempt: {result['status']} — PQC algorithms stripped from ClientHello",
        severity=severity,
        actor="attacker_simulation",
        source="attack_simulator"
    )

    return result


@router.get("/comparison")
def attack_comparison():
    """Side-by-side: how long to break each algorithm."""
    return {
        "algorithms": [
            {
                "name": "RSA-256",
                "type": "Classical",
                "status": "BROKEN",
                "estimated_break_time": "< 1 second",
                "break_time_seconds": 0.01,
                "method": "Integer factorization (Pollard's rho)",
                "quantum_vulnerable": True,
            },
            {
                "name": "RSA-512",
                "type": "Classical",
                "status": "BROKEN",
                "estimated_break_time": "2-5 seconds",
                "break_time_seconds": 3,
                "method": "Integer factorization (Pollard's rho)",
                "quantum_vulnerable": True,
            },
            {
                "name": "RSA-1024",
                "type": "Classical",
                "status": "WEAK",
                "estimated_break_time": "~30 seconds (demo) / hours (full)",
                "break_time_seconds": 30,
                "method": "Number Field Sieve",
                "quantum_vulnerable": True,
            },
            {
                "name": "RSA-2048",
                "type": "Classical",
                "status": "VULNERABLE",
                "estimated_break_time": "Billions of years (classical) / hours (quantum)",
                "break_time_seconds": None,
                "method": "Shor's algorithm on quantum computer (~4000 qubits)",
                "quantum_vulnerable": True,
            },
            {
                "name": "Kyber512 (ML-KEM-512)",
                "type": "PQC — NIST Level 1",
                "status": "SECURE",
                "estimated_break_time": "2^128 operations (~10^23 years)",
                "break_time_seconds": None,
                "method": "No known efficient attack",
                "quantum_vulnerable": False,
            },
            {
                "name": "Kyber768 (ML-KEM-768)",
                "type": "PQC — NIST Level 3",
                "status": "SECURE",
                "estimated_break_time": "2^182 operations (~10^40 years)",
                "break_time_seconds": None,
                "method": "No known efficient attack",
                "quantum_vulnerable": False,
            },
            {
                "name": "Kyber1024 (ML-KEM-1024)",
                "type": "PQC — NIST Level 5",
                "status": "SECURE",
                "estimated_break_time": "2^256 operations (~10^60 years)",
                "break_time_seconds": None,
                "method": "No known efficient attack",
                "quantum_vulnerable": False,
            },
        ],
    }
