from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from fastapi.responses import FileResponse

from src.api.deps import get_file_service
from src.schemas import FileItem, FileUpdate
from src.services.files import FileService
from src.workers.tasks import enqueue_file_processing

router = APIRouter(tags=["files"])


@router.get("/files", response_model=list[FileItem])
async def list_files_view(
    file_service: FileService = Depends(get_file_service),
) -> list[FileItem]:
    return await file_service.list_files()


@router.post("/files", response_model=FileItem, status_code=status.HTTP_201_CREATED)
async def create_file_view(
    title: str = Form(...),
    file: UploadFile = File(...),
    file_service: FileService = Depends(get_file_service),
) -> FileItem:
    file_item = await file_service.create_file(title=title, upload_file=file)
    enqueue_file_processing(file_item.id)
    return file_item


@router.get("/files/{file_id}", response_model=FileItem)
async def get_file_view(
    file_id: str,
    file_service: FileService = Depends(get_file_service),
) -> FileItem:
    return await file_service.get_file(file_id)


@router.patch("/files/{file_id}", response_model=FileItem)
async def update_file_view(
    file_id: str,
    payload: FileUpdate,
    file_service: FileService = Depends(get_file_service),
) -> FileItem:
    return await file_service.update_file(file_id=file_id, title=payload.title)


@router.get("/files/{file_id}/download")
async def download_file(
    file_id: str,
    file_service: FileService = Depends(get_file_service),
) -> FileResponse:
    file_item, stored_path = await file_service.get_download(file_id)
    return FileResponse(
        path=stored_path,
        media_type=file_item.mime_type,
        filename=file_item.original_name,
    )


@router.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file_view(
    file_id: str,
    file_service: FileService = Depends(get_file_service),
) -> None:
    await file_service.delete_file(file_id)
