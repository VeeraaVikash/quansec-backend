from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, Field


class SSHPolicyBase(BaseModel):
    name: str
    description: Optional[str] = ""
    enabled: bool = True
    kex_algorithms: List[str] = Field(default_factory=lambda: ["curve25519-sha256", "hybrid-kex"])
    host_key_algorithms: List[str] = Field(default_factory=lambda: ["ssh-ed25519", "ecdsa-sha2-nistp384"])
    cipher_algorithms: List[str] = Field(default_factory=lambda: ["chacha20-poly1305@openssh.com"])
    mac_algorithms: List[str] = Field(default_factory=lambda: ["hmac-sha2-256"])
    fail_closed: bool = True
    hybrid_mode: bool = True


class SSHPolicyCreate(SSHPolicyBase):
    pass


class SSHPolicyUpdate(BaseModel):
    description: Optional[str] = None
    enabled: Optional[bool] = None
    kex_algorithms: Optional[List[str]] = None
    host_key_algorithms: Optional[List[str]] = None
    cipher_algorithms: Optional[List[str]] = None
    mac_algorithms: Optional[List[str]] = None
    fail_closed: Optional[bool] = None
    hybrid_mode: Optional[bool] = None


class SSHPolicyResponse(SSHPolicyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SSHHostBase(BaseModel):
    hostname: str
    ip_address: Optional[str] = None
    tags: Optional[List[str]] = Field(default_factory=list)
    metadata_json: Optional[Any] = Field(default_factory=dict)


class SSHHostCreate(SSHHostBase):
    pass


class SSHHostUpdate(BaseModel):
    status: Optional[str] = None
    ip_address: Optional[str] = None
    tags: Optional[List[str]] = None
    metadata_json: Optional[Any] = None
    policy_id: Optional[int] = None


class SSHHostResponse(SSHHostBase):
    id: int
    status: str
    last_seen: datetime
    policy_id: Optional[int] = None

    class Config:
        from_attributes = True


class SSHAuditBase(BaseModel):
    host_id: Optional[int] = None
    event_type: str
    details: Optional[Any] = Field(default_factory=dict)


class SSHAuditCreate(SSHAuditBase):
    pass


class SSHAuditResponse(SSHAuditBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
