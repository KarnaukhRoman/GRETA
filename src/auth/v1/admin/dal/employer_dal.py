from sqlalchemy.ext.asyncio import AsyncSession

from dal.generic_dal import GenericDAL
from models import Employer, EmployerProfile
from auth.v1.admin.schemas.employer_schema import (
    EmployerCreateSchema,
    EmployerUpdateSchema,
)


class EmployerDAL(
    GenericDAL[Employer, EmployerProfile, EmployerCreateSchema, EmployerUpdateSchema]
):
    def __init__(self, db: AsyncSession):
        super().__init__(
            db=db,
            model_class=Employer,
            profile_class=EmployerProfile,
            profile_relation_name="employer_profile",
        )
