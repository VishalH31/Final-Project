from fastapi import Header, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.domain.models.manufacturer import Manufacturer


def verify_api_key(
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: Session = Depends(get_db),
) -> Manufacturer:
    """
    Validates X-API-Key header against registered manufacturer keys.
    """
    if not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-API-Key header",
        )

    mfg = db.query(Manufacturer).filter(Manufacturer.api_key == x_api_key).first()
    if not mfg:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Manufacturer API Key",
        )

    return mfg
