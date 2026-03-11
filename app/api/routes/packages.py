"""
Package routes — CRUD and on-demand scan triggers for monitored packages.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.api.dependencies import get_db
from app.repositories.package_repo import PackageRepository
from app.models.package import PackageCreate, PackageRead

router = APIRouter()


@router.get("/", response_model=List[PackageRead], summary="List all monitored packages")
async def list_packages(db: AsyncSession = Depends(get_db)):
    repo = PackageRepository(db)
    return await repo.get_all()


@router.post("/", response_model=PackageRead, status_code=status.HTTP_201_CREATED,
             summary="Register a package for monitoring")
async def register_package(payload: PackageCreate, db: AsyncSession = Depends(get_db)):
    repo = PackageRepository(db)
    existing = await repo.get_by_name_and_ecosystem(payload.name, payload.ecosystem)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Package '{payload.name}' ({payload.ecosystem}) is already monitored.",
        )
    return await repo.create(payload)


@router.get("/{package_id}", response_model=PackageRead, summary="Get a package by ID")
async def get_package(package_id: int, db: AsyncSession = Depends(get_db)):
    repo = PackageRepository(db)
    pkg = await repo.get_by_id(package_id)
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Package not found.")
    return pkg


@router.delete("/{package_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Remove a package from monitoring")
async def remove_package(package_id: int, db: AsyncSession = Depends(get_db)):
    repo = PackageRepository(db)
    deleted = await repo.delete(package_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Package not found.")
