import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError, ScholarshipNotFoundError
from app.core.security.deps import require_staff
from app.schemas.scholarship import ScholarshipCreate, ScholarshipOut, ScholarshipUpdate
from app.services.scholarship_admin_service import ScholarshipAdminService
from app.use_cases.scholarships import get_scholarship_admin_service

router = APIRouter(dependencies=[Depends(require_staff)])


@router.get("/programs/{program_id}/scholarships", response_model=list[ScholarshipOut])
async def list_scholarships(
    program_id: uuid.UUID,
    service: ScholarshipAdminService = Depends(get_scholarship_admin_service),
) -> list[ScholarshipOut]:
    try:
        scholarships = await service.list_all(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [ScholarshipOut.model_validate(item) for item in scholarships]


@router.post(
    "/programs/{program_id}/scholarships",
    response_model=ScholarshipOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_scholarship(
    program_id: uuid.UUID,
    body: ScholarshipCreate,
    service: ScholarshipAdminService = Depends(get_scholarship_admin_service),
) -> ScholarshipOut:
    try:
        scholarship = await service.create(program_id, body.model_dump())
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return ScholarshipOut.model_validate(scholarship)


@router.patch("/scholarships/{scholarship_id}", response_model=ScholarshipOut)
async def update_scholarship(
    scholarship_id: uuid.UUID,
    body: ScholarshipUpdate,
    service: ScholarshipAdminService = Depends(get_scholarship_admin_service),
) -> ScholarshipOut:
    try:
        scholarship = await service.update(
            scholarship_id, body.model_dump(exclude_unset=True)
        )
    except ScholarshipNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return ScholarshipOut.model_validate(scholarship)


@router.delete("/scholarships/{scholarship_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scholarship(
    scholarship_id: uuid.UUID,
    service: ScholarshipAdminService = Depends(get_scholarship_admin_service),
) -> None:
    try:
        await service.delete(scholarship_id)
    except ScholarshipNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
