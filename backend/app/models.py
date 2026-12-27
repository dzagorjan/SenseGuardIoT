from sqlalchemy import (
    Column,
    String,
    Integer,
    BigInteger,
    Float,
    DateTime,
    Boolean,
    Text,
    ForeignKey,
    UniqueConstraint,
    Index,
    func,
    false
)

from app.database import Base


# Model industrijskog uredaja
class Device(Base):

    __tablename__ = "devices"

    id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    device_type = Column(String(50), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# Model senzora
class Sensor(Base):

    __tablename__ = "sensors"

    id = Column(
        Integer,
        primary_key=True
    )

    device_id = Column(
        String(50),
        ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False
    )

    sensor_type = Column(
        String(50),
        nullable=False
    )

    unit = Column(
        String(20),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint("device_id", "sensor_type"),
    )


# Model senzorskog ocitanja
class Reading(Base):

    __tablename__ = "readings"

    id = Column(
        BigInteger,
        primary_key=True
    )

    sensor_id = Column(
        Integer,
        ForeignKey("sensors.id", ondelete="CASCADE"),
        nullable=False
    )

    value = Column(
        Float,
        nullable=False
    )

    timestamp = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    received_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint("sensor_id", "timestamp"),
    )


# Model upozorenja o detektiranoj anomaliji
class Alert(Base):

    __tablename__ = "alerts"

    id = Column(
        BigInteger,
        primary_key=True
    )

    sensor_id = Column(
        Integer,
        ForeignKey("sensors.id", ondelete="CASCADE"),
        nullable=False
    )

    anomaly_type = Column(
        String(50),
        nullable=False
    )

    severity = Column(
        String(20),
        nullable=False
    )

    message = Column(
        Text,
        nullable=False
    )

    value = Column(
        Float,
        nullable=True
    )

    timestamp = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    is_resolved = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false()
    )

    resolved_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    __table_args__ = (

        UniqueConstraint(
            "sensor_id",
            "anomaly_type",
            "timestamp",
            name="uq_alert_sensor_type_timestamp"
        ),

        Index(
            "ix_alerts_sensor_status",
            "sensor_id",
            "is_resolved"
        ),
    )