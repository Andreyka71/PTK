from fastapi import HTTPException
from src import schemas, repository

def get_workshops():
    with repository.transaction() as tx:
        workshops = repository.get_all_workshops(tx)
        return [schemas.WorkshopResponse.model_validate(w) for w in workshops]

def get_products():
    with repository.transaction() as tx:
        products = repository.get_all_products(tx)
        return [schemas.ProductResponse.model_validate(p) for p in products]

def get_plans():
    with repository.transaction() as tx:
        plans = repository.get_all_plans(tx)
        return [schemas.PlanResponse.model_validate(p) for p in plans]

def create_plans_batch_transaction(batch: schemas.PlanBatchCreate):
    with repository.transaction() as tx:
        workshop_volumes_in_request = {}

        for plan in batch.plans:
            workshop = repository.get_workshop_by_id(tx, plan.workshop_id)
            if not workshop:
                raise HTTPException(status_code=404, detail=f"Цех ID {plan.workshop_id} не найден")

            current_db_load = repository.get_current_workshop_load(tx, plan.workshop_id)
            new_volume = workshop_volumes_in_request.get(plan.workshop_id, 0) + plan.planned_volume_tons
            workshop_volumes_in_request[plan.workshop_id] = new_volume

            if current_db_load + new_volume > workshop.max_capacity_tons:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Превышение! Цех '{workshop.name}' (лимит {workshop.max_capacity_tons} т). Суммарно запрошено: {current_db_load + new_volume} т."
                )
        plans_to_save = [p.model_dump() for p in batch.plans]
        saved_plans = repository.save_plans(tx, plans_to_save)
        tx.flush()
        return [schemas.PlanResponse.model_validate(p) for p in saved_plans]

def get_plan_service(plan_id: int):
    with repository.transaction() as tx:
        plan = repository.get_plan_by_id(tx, plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="План не найден")
        return plan

def update_plan_service(plan_id: int, update_data: schemas.PlanUpdate):
    with repository.transaction() as tx:
        plan = repository.get_plan_by_id(tx, plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="План не найден")

        if update_data.planned_volume_tons is not None:
            workshop = repository.get_workshop_by_id(tx, plan.workshop_id)
            current_load = repository.get_current_workshop_load(tx, plan.workshop_id)
            current_load_without_this_plan = current_load - plan.planned_volume_tons
            new_total = current_load_without_this_plan + update_data.planned_volume_tons
            
            if new_total > workshop.max_capacity_tons:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Превышение! С учетом нового объема цех '{workshop.name}' будет загружен на {new_total} т. (лимит {workshop.max_capacity_tons} т.)"
                )

        update_dict = update_data.model_dump(exclude_unset=True)
        updated_plan = repository.update_plan(tx, plan, update_dict)
        
        return updated_plan

def delete_plan_service(plan_id: int):
    with repository.transaction() as tx:
        plan = repository.get_plan_by_id(tx, plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="План не найден")
            
        if plan.status != "draft":
            raise HTTPException(
                status_code=400, 
                detail=f"Нельзя удалить план в статусе '{plan.status}'. Удаление разрешено только для 'draft'."
            )
            
        repository.delete_plan(tx, plan)
        return {"message": f"План с ID {plan_id} успешно удален"}