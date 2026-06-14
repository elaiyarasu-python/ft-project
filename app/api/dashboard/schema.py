from pydantic import BaseModel, ConfigDict


class DashboardAlertSchema(BaseModel):
    patient_name: str
    message: str
    severity: str
    href: str

    model_config = ConfigDict(extra="forbid")


class DashboardStatsSchema(BaseModel):
    new_admissions_today: int
    pending_72h_visits: int
    pending_30d_addons: int
    active_rtas: int
    upcoming_discharges: int
    open_tasks: int
    alerts: list[DashboardAlertSchema]

    model_config = ConfigDict(extra="forbid")
