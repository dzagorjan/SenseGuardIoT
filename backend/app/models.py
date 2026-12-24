from sqlalchemy import (
    Column,
    String,
    Integer,
    BigInteger,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)

from app.database import Base


# Model industrijskog uređaja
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

    id = Column(Integer, primary_key=True)

    device_id = Column(
        String(50),
        ForeignKey("devices.id", ondelete="CASCADE"),
        nullable=False
    )

    sensor_type = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)

    __table_args__ = (
        UniqueConstraint("device_id", "sensor_type"),
    )


# Model senzorskog očitanja
class Reading(Base):

    __tablename__ = "readings"

    id = Column(BigInteger, primary_key=True)

    sensor_id = Column(
        Integer,
        ForeignKey("sensors.id", ondelete="CASCADE"),
        nullable=False
    )

    value = Column(Float, nullable=False)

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