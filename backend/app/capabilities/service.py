from app.database.models import User, Capabilities
from app.schemas.capabilities import CreateCapabilities, ShowCapabilities, ShowUserCapability, UpdateUserCapability
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import update
from app.capabilities.repository import (save_capability,
                                         get_user_capabilities,
                                         get_user,
                                         get_capability_with_id,
                                         remove_capability,
                                         capability_update)

def create_capability(capability_data: CreateCapabilities, db: Session, current_user: User)-> ShowCapabilities:

    db_capabilities = Capabilities(
        user_id = current_user.id,
        capability = capability_data.capability
    )
    try:
       db_capabilities = save_capability(db_capabilities, db)
    except IntegrityError:
        raise HTTPException(status_code = 422, detail = "capability already exists")
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "couldn't create capability")
    
    show_capabilities = ShowCapabilities(
        id = db_capabilities.id,
        user_id = db_capabilities.user_id,
        capability = db_capabilities.capability
    )
    return show_capabilities

def show_user_capabilities(user_id: int, db: Session)-> list[ShowUserCapability]:
    try:
        user = get_user(user_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if user is None:
        raise HTTPException(status_code = 404, detail = "User doesn't Exist")
    try:
        capabilities = get_user_capabilities(user_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    capabilities_list = []
    for cap in capabilities:
        show_capability = ShowUserCapability(
            id = cap.id,
            capability = cap.capability
        ) 
        capabilities_list.append(show_capability)

    return capabilities_list

def delete_capability(capability_id: int, db: Session, current_user: User)-> None:
    try:
        capability = get_capability_with_id(capability_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if capability is None:
        raise HTTPException(status_code = 404, detail = "capability does not exist")
    
    if current_user.id != capability.user_id:
        raise HTTPException(status_code = 403, detail = "Unauthorized user")
    
    try:
        remove_capability(capability, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500 , detail = "couldn't delete capability")
       
def update_capability(capability_id: int, capability_data: UpdateUserCapability, db: Session, current_user: User)-> ShowUserCapability:
    
    capability_data = capability_data.model_dump(exclude_unset = True)
    
    if not capability_data:
        raise HTTPException(status_code = 400, detail = "empty json")
    if not capability_data.get("capability"):
        raise HTTPException(status_code=400, detail="capability cannot be null")
    try:
        capability = get_capability_with_id(capability_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if capability is None:
        raise HTTPException(status_code = 404, detail = "capability does not exist")
    
    if current_user.id != capability.user_id:
        raise HTTPException(status_code = 403, detail = "Unauthorized user")
    
    db_query = (update(Capabilities)
                .where(Capabilities.id == capability_id,
                       Capabilities.user_id  == current_user.id)
                .values(capability = capability_data.get("capability")))

    try:
       capability = capability_update(capability, db_query, db)
    except RuntimeError:
        raise HTTPException(status_code=404, detail = "capability update affect no rows")
    except IntegrityError:
        raise HTTPException(status_code = 409, detail = "capability already Exist")
    except SQLAlchemyError:
        raise HTTPException(status_code = 500 , detail = "couldn't update capability")
    
    show_capability = ShowUserCapability(
        id = capability.id,
        capability = capability.capability
    )
    return show_capability
