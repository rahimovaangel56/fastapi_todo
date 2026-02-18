from sqlalchemy import Table, Column, Integer, String, Boolean, DateTime, MetaData, ForeignKey
import datetime

metadata = MetaData()

tasks = Table(
    "tasks",
    metadata,
    Column("id", Integer, primary_key=True, index=True),
    Column("title", String(100), nullable=False),
    Column("description", String(500), nullable=True),
    Column("is_completed", Boolean, default=False),
    Column("created_at", DateTime, default=datetime.datetime.utcnow)
)

categories = Table(
    "categories",
    metadata,
    Column("id", Integer, primary_key=True, index=True),
    Column("name", String(50), nullable=False, unique=True),
    Column("description", String(200), nullable=True)
)

task_categories = Table(
    "task_categories",
    metadata,
    Column("task_id", Integer, ForeignKey("tasks.id"), primary_key=True),
    Column("category_id", Integer, ForeignKey("categories.id"), primary_key=True)
)