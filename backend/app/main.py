from fastapi import FastAPI

from app.capabilities import router as CapabilityRouter
from app.follows import router as FollowRouter
from app.posts import router as PostRouter
from app.tasks import router as TaskRouter
from app.users import router as UserRouter

app = FastAPI()

app.include_router(UserRouter.router)
app.include_router(PostRouter.router)
app.include_router(FollowRouter.router)
app.include_router(CapabilityRouter.router)
app.include_router(TaskRouter.router)
