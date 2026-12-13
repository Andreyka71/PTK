from contextlib import contextmanager
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base
from src.config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

@contextmanager
def transaction():
    db = SessionLocal()
    try:
        yield db
        db.commit() 
    except Exception:
        db.rollback() 
        raise
    finally:
        db.close()

class Workshop(Base):
    __tablename__ = "workshops"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    max_capacity_tons = Column(Float)

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    type = Column(String)

class Plan(Base):
    __tablename__ = "plans"
    id = Column(Integer, primary_key=True, index=True)
    period_start = Column(Date)
    period_end = Column(Date)
    workshop_id = Column(Integer, ForeignKey("workshops.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    planned_volume_tons = Column(Float)
    status = Column(String, default="draft")

# --- ОПЕРАЦИИ ---
def get_all_workshops(tx):
    return tx.query(Workshop).all()

def get_all_products(tx):
    return tx.query(Product).all()

def get_all_plans(tx):
    return tx.query(Plan).all()

def get_workshop_by_id(tx, workshop_id: int):
    return tx.query(Workshop).filter(Workshop.id == workshop_id).first()

def get_current_workshop_load(tx, workshop_id: int) -> float:
    loads = tx.query(Plan).filter(
        Plan.workshop_id == workshop_id,
        Plan.status != "rejected"
    ).with_entities(Plan.planned_volume_tons).all()
    return sum([l[0] for l in loads]) if loads else 0.0

def save_plans(tx, plans_data: list):
    db_plans = [Plan(**p) for p in plans_data]
    tx.add_all(db_plans)
    return db_plans

def get_plan_by_id(tx, plan_id: int):
    # Ищет план по его ID
    return tx.query(Plan).filter(Plan.id == plan_id).first()

def update_plan(tx, db_plan, update_data: dict):
    # Перебирает переданные поля и обновляет их в объекте базы данных
    for key, value in update_data.items():
        setattr(db_plan, key, value)
    return db_plan

def delete_plan(tx, db_plan):
    # Помечает объект на удаление из БД
    tx.delete(db_plan)