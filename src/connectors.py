from fastapi import APIRouter
from typing import List
from src import schemas, services

router = APIRouter()

@router.get("/workshops", response_model=List[schemas.WorkshopResponse])
def get_workshops():
    return services.get_workshops()

@router.get("/products", response_model=List[schemas.ProductResponse])
def get_products():
    return services.get_products()

@router.get("/plans", response_model=List[schemas.PlanResponse])
def get_plans():
    return services.get_plans()

@router.post("/plans/batch", response_model=List[schemas.PlanResponse], status_code=201)
def create_plans_batch(batch: schemas.PlanBatchCreate):
    return services.create_plans_batch_transaction(batch)

@router.get("/plans/{plan_id}", response_model=schemas.PlanResponse)
def get_plan(plan_id: int):
    return services.get_plan_service(plan_id)

@router.patch("/plans/{plan_id}", response_model=schemas.PlanResponse)
def update_plan(plan_id: int, update_data: schemas.PlanUpdate):
    return services.update_plan_service(plan_id, update_data)

@router.delete("/plans/{plan_id}", response_model=schemas.MessageResponse, status_code=200)
def delete_plan(plan_id: int):
    return services.delete_plan_service(plan_id)