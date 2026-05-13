from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class SSHPolicy(Base):
    __tablename__ = "ssh_policies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, default="")
    enabled = Column(Boolean, default=True)
    kex_algorithms = Column(JSON, default=["curve25519-sha256", "hybrid-kex"])
    host_key_algorithms = Column(JSON, default=["ssh-ed25519", "ecdsa-sha2-nistp384"])
    cipher_algorithms = Column(JSON, default=["chacha20-poly1305@openssh.com"])
    mac_algorithms = Column(JSON, default=["hmac-sha2-256"])
    fail_closed = Column(Boolean, default=True)
    hybrid_mode = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    hosts = relationship("SSHHost", back_populates="policy")


class SSHHost(Base):
    __tablename__ = "ssh_hosts"

    id = Column(Integer, primary_key=True, index=True)
    hostname = Column(String, unique=True, index=True, nullable=False)
    ip_address = Column(String, nullable=True)
    status = Column(String, default="unknown", nullable=False)
    last_seen = Column(DateTime, default=datetime.utcnow)
    tags = Column(JSON, default=[])
    metadata_json = Column("metadata", JSON, default={})
    policy_id = Column(Integer, ForeignKey("ssh_policies.id"), nullable=True)

    policy = relationship("SSHPolicy", back_populates="hosts")


class SSHAuditEvent(Base):
    __tablename__ = "ssh_audit_events"

    id = Column(Integer, primary_key=True, index=True)
    host_id = Column(Integer, ForeignKey("ssh_hosts.id"), nullable=True)
    event_type = Column(String, nullable=False)
    details = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    host = relationship("SSHHost")
