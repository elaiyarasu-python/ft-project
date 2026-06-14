from pydantic import BaseModel, ConfigDict


class ReportMetricSchema(BaseModel):
    label: str
    value: int

    model_config = ConfigDict(extra="forbid")


class ReportActivitySchema(BaseModel):
    patient_name: str
    module: str
    status: str
    date: str

    model_config = ConfigDict(extra="forbid")


class ReportsSummarySchema(BaseModel):
    metrics: list[ReportMetricSchema]
    recent_activity: list[ReportActivitySchema]

    model_config = ConfigDict(extra="forbid")
