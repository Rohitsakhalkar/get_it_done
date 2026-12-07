from fastapi import APIRouter, Depends
from app.database.models import User
from app.database.connection import get_db
from app.dependencies import get_current_user
from sqlalchemy.orm import Session
from app.schemas.capabilities import (CreateCapabilities,
                                      UpdateUserCapability,
                                      ShowUserCapability,
                                      ShowCapabilities)
from app.capabilities.service import (create_capability,
                                      show_user_capabilities,
                                      delete_capability,
                                      update_capability)


router = APIRouter()

@router.post("/users/capabilities", response_model=ShowCapabilities)
def create_capability_router(Create_Capability: CreateCapabilities ,
                        db: Session = Depends(get_db), 
                        current_user: User = Depends(get_current_user)):

    return create_capability(Create_Capability, db, current_user)
    
@router.get("/users/{user_id}/capabilities", response_model=list[ShowUserCapability])
def show_capabilities_router(user_id: int, 
                      db: Session = Depends(get_db)):
    return show_user_capabilities(user_id, db)

@router.delete("/users/capabilities/{capability_id}", status_code = 204, response_model=None)
def delete_capabilty_router(capability_id: int ,
                            db: Session = Depends(get_db),
                            current_user: User = Depends(get_current_user)):
    delete_capability(capability_id, db, current_user)

@router.patch("/users/capabilities/{capability_id}", response_model=ShowUserCapability)
def update_capability_router(capability_id: int, 
                        update_data: UpdateUserCapability,
                        db: Session = Depends(get_db), 
                        current_user: User = Depends(get_current_user)):
    return update_capability(capability_id, update_data, db, current_user)
