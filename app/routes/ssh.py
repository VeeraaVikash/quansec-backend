from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.ssh_models import SSHPolicy, SSHHost, SSHAuditEvent
from app.schemas.ssh_schemas import (
    SSHPolicyCreate, SSHPolicyUpdate, SSHPolicyResponse,
    SSHHostCreate, SSHHostUpdate, SSHHostResponse,
    SSHAuditCreate, SSHAuditResponse,
)

router = APIRouter()


# ── Policies ──

@router.post("/policies", response_model=SSHPolicyResponse, status_code=status.HTTP_201_CREATED)
def create_policy(policy: SSHPolicyCreate, db: Session = Depends(get_db)):
    existing = db.query(SSHPolicy).filter(SSHPolicy.name == policy.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Policy name already exists")
    db_policy = SSHPolicy(**policy.dict())
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    return db_policy


@router.get("/policies", response_model=list[SSHPolicyResponse])
def list_policies(db: Session = Depends(get_db)):
    return db.query(SSHPolicy).order_by(SSHPolicy.id).all()


@router.get("/policies/{policy_id}", response_model=SSHPolicyResponse)
def get_policy(policy_id: int, db: Session = Depends(get_db)):
    policy = db.query(SSHPolicy).filter(SSHPolicy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.put("/policies/{policy_id}", response_model=SSHPolicyResponse)
def update_policy(policy_id: int, update: SSHPolicyUpdate, db: Session = Depends(get_db)):
    policy = db.query(SSHPolicy).filter(SSHPolicy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    for field, value in update.dict(exclude_unset=True).items():
        setattr(policy, field, value)
    db.commit()
    db.refresh(policy)
    return policy


@router.get("/policies/{policy_id}/render")
def render_policy_config(policy_id: int, db: Session = Depends(get_db)):
    policy = db.query(SSHPolicy).filter(SSHPolicy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return {
        "policy_id": policy.id,
        "hybrid_mode": policy.hybrid_mode,
        "config_snippet": {
            "sshd_config": {
                "KexAlgorithms": ",".join(policy.kex_algorithms),
                "HostKeyAlgorithms": ",".join(policy.host_key_algorithms),
                "Ciphers": ",".join(policy.cipher_algorithms),
                "MACs": ",".join(policy.mac_algorithms),
                "PermitRootLogin": "no",
                "AllowTcpForwarding": "no",
            }
        },
    }


# ── Hosts ──

@router.post("/hosts", response_model=SSHHostResponse, status_code=status.HTTP_201_CREATED)
def create_host(host: SSHHostCreate, db: Session = Depends(get_db)):
    existing = db.query(SSHHost).filter(SSHHost.hostname == host.hostname).first()
    if existing:
        raise HTTPException(status_code=400, detail="Host already exists")
    db_host = SSHHost(**host.dict())
    db.add(db_host)
    db.commit()
    db.refresh(db_host)
    return db_host


@router.get("/hosts", response_model=list[SSHHostResponse])
def list_hosts(db: Session = Depends(get_db)):
    return db.query(SSHHost).order_by(SSHHost.id).all()


@router.get("/hosts/{host_id}", response_model=SSHHostResponse)
def get_host(host_id: int, db: Session = Depends(get_db)):
    host = db.query(SSHHost).filter(SSHHost.id == host_id).first()
    if not host:
        raise HTTPException(status_code=404, detail="Host not found")
    return host


@router.patch("/hosts/{host_id}", response_model=SSHHostResponse)
def update_host(host_id: int, update: SSHHostUpdate, db: Session = Depends(get_db)):
    host = db.query(SSHHost).filter(SSHHost.id == host_id).first()
    if not host:
        raise HTTPException(status_code=404, detail="Host not found")
    for field, value in update.dict(exclude_unset=True).items():
        setattr(host, field, value)
    db.commit()
    db.refresh(host)
    return host


@router.post("/hosts/{host_id}/assign-policy", response_model=SSHHostResponse)
def assign_policy(host_id: int, policy_id: int, db: Session = Depends(get_db)):
    host = db.query(SSHHost).filter(SSHHost.id == host_id).first()
    policy = db.query(SSHPolicy).filter(SSHPolicy.id == policy_id).first()
    if not host or not policy:
        raise HTTPException(status_code=404, detail="Host or policy not found")
    host.policy_id = policy.id
    db.commit()
    db.refresh(host)
    return host


@router.get("/hosts/{host_id}/config")
def get_host_config(host_id: int, db: Session = Depends(get_db)):
    host = db.query(SSHHost).filter(SSHHost.id == host_id).first()
    if not host:
        raise HTTPException(status_code=404, detail="Host not found")
    if not host.policy_id:
        raise HTTPException(status_code=422, detail="Host has no assigned policy")
    policy = db.query(SSHPolicy).filter(SSHPolicy.id == host.policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return {
        "host_id": host.id,
        "hostname": host.hostname,
        "policy": policy.name,
        "sshd_config_snippet": {
            "KexAlgorithms": ",".join(policy.kex_algorithms),
            "HostKeyAlgorithms": ",".join(policy.host_key_algorithms),
            "Ciphers": ",".join(policy.cipher_algorithms),
            "MACs": ",".join(policy.mac_algorithms),
            "FailClosed": str(policy.fail_closed).lower(),
        },
    }


# ── Audit ──

@router.post("/audit", response_model=SSHAuditResponse, status_code=status.HTTP_201_CREATED)
def create_audit(event: SSHAuditCreate, db: Session = Depends(get_db)):
    db_event = SSHAuditEvent(**event.dict())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


@router.get("/audit", response_model=list[SSHAuditResponse])
def list_audit(db: Session = Depends(get_db)):
    return db.query(SSHAuditEvent).order_by(SSHAuditEvent.created_at.desc()).limit(200).all()


# ── Metrics (aggregated from DB) ──

@router.get("/metrics")
def ssh_metrics(db: Session = Depends(get_db)):
    total_hosts = db.query(SSHHost).count()
    active_hosts = db.query(SSHHost).filter(SSHHost.status == "active").count()
    total_policies = db.query(SSHPolicy).count()
    enabled_policies = db.query(SSHPolicy).filter(SSHPolicy.enabled == True).count()
    hosts_with_policy = db.query(SSHHost).filter(SSHHost.policy_id != None).count()
    audit_count = db.query(SSHAuditEvent).count()

    return {
        "total_hosts": total_hosts,
        "active_hosts": active_hosts,
        "hosts_without_policy": total_hosts - hosts_with_policy,
        "total_policies": total_policies,
        "enabled_policies": enabled_policies,
        "audit_events": audit_count,
        "source": "Live DB",
    }