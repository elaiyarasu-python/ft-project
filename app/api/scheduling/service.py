import uuid
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.config.models import ScheduleEntry
from app.api.scheduling.schema import ScheduleEntrySchema, ScheduledProviderSchema, WeeklyScheduleSchema
from app.api.tenants.repository import TenantRepository
from app.api.users.models import User


class SchedulingService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_weekly_schedule(
        self,
        tenant_id: uuid.UUID,
        week_start: date | None = None,
    ) -> WeeklyScheduleSchema:
        start = week_start or date.today() - timedelta(days=date.today().weekday())
        end = start + timedelta(days=6)
        days = [(start + timedelta(days=offset)).isoformat() for offset in range(7)]

        statement = (
            select(ScheduleEntry)
            .where(
                ScheduleEntry.tenant_id == tenant_id,
                ScheduleEntry.schedule_date >= start,
                ScheduleEntry.schedule_date <= end,
            )
            .order_by(ScheduleEntry.schedule_date, ScheduleEntry.facility_group)
        )
        entries = list(self.db.scalars(statement).all())
        tenant = TenantRepository(self.db).get_by_id(tenant_id)
        tenant_code = tenant.code if tenant else None

        mapped_entries: list[ScheduleEntrySchema] = []
        provider_names: dict[uuid.UUID, str] = {}

        for entry in entries:
            provider = self.db.get(User, entry.provider_id)
            provider_name = provider.email if provider is None else " ".join(
                part for part in [provider.first_name, provider.last_name] if part
            ).strip() or provider.email
            provider_names[entry.provider_id] = provider_name

            mapped_entries.append(
                ScheduleEntrySchema(
                    id=entry.id,
                    tenant_id=entry.tenant_id,
                    tenant_code=tenant_code,
                    provider_id=entry.provider_id,
                    provider_name=provider_name,
                    schedule_date=entry.schedule_date,
                    facility_group=entry.facility_group,
                    notes=entry.notes,
                )
            )

        providers = sorted(set(provider_names.values()))
        cells: dict[str, dict[str, list[ScheduleEntrySchema]]] = {
            provider: {day: [] for day in days} for provider in providers
        }

        for entry in mapped_entries:
            day_key = entry.schedule_date.isoformat()
            cells.setdefault(entry.provider_name, {day: [] for day in days})
            cells[entry.provider_name].setdefault(day_key, [])
            cells[entry.provider_name][day_key].append(entry)

        return WeeklyScheduleSchema(
            week_start=start,
            week_end=end,
            providers=providers,
            days=days,
            cells=cells,
        )

    def get_providers_on_date(
        self,
        tenant_id: uuid.UUID,
        schedule_date: date,
    ) -> list[ScheduledProviderSchema]:
        statement = (
            select(ScheduleEntry)
            .where(
                ScheduleEntry.tenant_id == tenant_id,
                ScheduleEntry.schedule_date == schedule_date,
                ScheduleEntry.facility_group != "Off",
            )
            .order_by(ScheduleEntry.facility_group)
        )
        entries = list(self.db.scalars(statement).all())
        providers: list[ScheduledProviderSchema] = []
        seen_provider_ids: set[uuid.UUID] = set()

        for entry in entries:
            if entry.provider_id in seen_provider_ids:
                continue

            provider = self.db.get(User, entry.provider_id)
            if provider is None or provider.user_type != "provider":
                continue

            seen_provider_ids.add(entry.provider_id)
            provider_name = " ".join(
                part for part in [provider.first_name, provider.last_name] if part
            ).strip() or provider.email
            providers.append(
                ScheduledProviderSchema(
                    id=provider.id,
                    name=provider_name,
                    email=provider.email,
                )
            )

        return sorted(providers, key=lambda item: item.name.lower())
