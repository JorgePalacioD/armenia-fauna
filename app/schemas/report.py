from pydantic import BaseModel


class ComunaMetric(BaseModel):
    comuna: str | None
    total: int


class KPIReport(BaseModel):
    total_animals: int
    total_by_comuna: list[ComunaMetric]
    total_by_situation: dict[str, int]
    sterilization_rate: float
    sterilized_count: int
    vaccination_coverage: float
    vaccinated_animals: int
    active_deworming_coverage: float
    dewormed_animals: int
    adoption_rate: float
    adopted_count: int
