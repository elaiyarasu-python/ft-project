from fastapi import FastAPI

from app.api.addons.router import AddOnRouter
from app.api.admissions.router import AdmissionRouter
from app.api.auth.router import AuthRouter
from app.api.communication.router import CommunicationRouter
from app.api.config.router import ConfigRouter
from app.api.dashboard.router import DashboardRouter
from app.api.discharges.router import DischargeRouter
from app.api.reports.router import ReportsRouter
from app.api.rtas.router import RtaRouter
from app.api.scheduling.router import SchedulingRouter
from app.api.tenants.router import TenantRouter
from app.api.users.router import UserRouter


class RouterManager:
    def __init__(self, app: FastAPI) -> None:
        self.app = app

    def setup_routers(self) -> list:
        return [
            AuthRouter(),
            UserRouter(),
            TenantRouter(),
            AdmissionRouter(),
            RtaRouter(),
            DischargeRouter(),
            AddOnRouter(),
            DashboardRouter(),
            ConfigRouter(),
            SchedulingRouter(),
            CommunicationRouter(),
            ReportsRouter(),
        ]

    def register_routers(self) -> None:
        for router in self.setup_routers():
            self.app.include_router(router)

