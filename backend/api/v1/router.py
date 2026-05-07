from fastapi import APIRouter
from backend.api.v1.routers import environment, motion, tension, heatmap, docking, decision, jetty

router = APIRouter(prefix="/api/v1")
router.include_router(environment.router)
router.include_router(motion.router)
router.include_router(tension.router)
router.include_router(heatmap.router)
router.include_router(docking.router)
router.include_router(decision.router)
router.include_router(jetty.router)
