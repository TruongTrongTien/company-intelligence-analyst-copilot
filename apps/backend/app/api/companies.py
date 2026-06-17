from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.schemas import CompanyCoverageResponse
from app.db.repositories import CompanyRepository
from app.db.session import get_session


router = APIRouter(tags=["companies"])


@router.get("/api/companies", response_model=list[CompanyCoverageResponse])
def list_companies(
    session: Session = Depends(get_session),
) -> list[CompanyCoverageResponse]:
    return [
        CompanyCoverageResponse.model_validate(company)
        for company in CompanyRepository(session).list_company_coverage()
    ]
