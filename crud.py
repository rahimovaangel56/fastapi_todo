from databases import Database
import models
import schemas
from sqlalchemy import insert, select, update, delete, and_
from typing import List, Optional

class TaskRepository:
    def __init__(self, database: Database):
        self.database = database

    async def get_all(self, completed: Optional[bool] = None, skip: int = 0, limit: int = 100) -> List[dict]:
        """Получить все задачи с фильтрацией и пагинацией"""
        query = select(models.tasks)
        
        if completed is not None:
            query = query.where(models.tasks.c.is_completed == completed)
        
        query = query.offset(skip).limit(limit)
        
        tasks = await self.database.fetch_all(query)
        
        result = []
        for task in tasks:
            task_dict = dict(task)
            task_dict['categories'] = await self.get_task_categories(task['id'])
            result.append(task_dict)
        
        return result

    async def get_by_id(self, task_id: int) -> Optional[dict]:
        """Получить задачу по ID с категориями"""
        query = select(models.tasks).where(models.tasks.c.id == task_id)
        task = await self.database.fetch_one(query)
        
        if task:
            task_dict = dict(task)
            task_dict['categories'] = await self.get_task_categories(task_id)
            return task_dict
        return None

    async def get_task_categories(self, task_id: int) -> List[dict]:
        """Получить категории задачи"""
        query = select(models.categories).select_from(
            models.task_categories.join(
                models.categories, 
                models.task_categories.c.category_id == models.categories.c.id
            )
        ).where(models.task_categories.c.task_id == task_id)
        
        return await self.database.fetch_all(query)

    async def create(self, task: schemas.TaskCreate) -> int:
        """Создать новую задачу с категориями"""
        query = insert(models.tasks).values(
            title=task.title,
            description=task.description
        )
        task_id = await self.database.execute(query)
        
        if task.category_ids:
            for category_id in task.category_ids:
                await self.add_category_to_task(task_id, category_id)
        
        return task_id

    async def update(self, task_id: int, task: schemas.TaskUpdate) -> bool:
        """Обновить задачу и категории"""
        values = {k: v for k, v in task.dict(exclude={'category_ids'}).items() if v is not None}
        
        if values:
            query = update(models.tasks).where(
                models.tasks.c.id == task_id
            ).values(**values)
            await self.database.execute(query)
        
        if task.category_ids is not None:
            delete_query = delete(models.task_categories).where(
                models.task_categories.c.task_id == task_id
            )
            await self.database.execute(delete_query)
            
            for category_id in task.category_ids:
                await self.add_category_to_task(task_id, category_id)
        
        return True

    async def delete(self, task_id: int) -> bool:
        """Удалить задачу"""
        delete_categories = delete(models.task_categories).where(
            models.task_categories.c.task_id == task_id
        )
        await self.database.execute(delete_categories)
        
        query = delete(models.tasks).where(models.tasks.c.id == task_id)
        result = await self.database.execute(query)
        return result > 0

    async def add_category_to_task(self, task_id: int, category_id: int):
        """Добавить категорию к задаче"""
        query = insert(models.task_categories).values(
            task_id=task_id,
            category_id=category_id
        )
        await self.database.execute(query)


class CategoryRepository:
    def __init__(self, database: Database):
        self.database = database

    async def get_all(self) -> List[dict]:
        """Получить все категории"""
        query = select(models.categories)
        return await self.database.fetch_all(query)

    async def get_by_id(self, category_id: int) -> Optional[dict]:
        """Получить категорию по ID"""
        query = select(models.categories).where(models.categories.c.id == category_id)
        return await self.database.fetch_one(query)

    async def create(self, category: schemas.CategoryCreate) -> int:
        """Создать категорию"""
        query = insert(models.categories).values(
            name=category.name,
            description=category.description
        )
        return await self.database.execute(query)

    async def update(self, category_id: int, category: schemas.CategoryUpdate) -> bool:
        """Обновить категорию"""
        values = {k: v for k, v in category.dict().items() if v is not None}
        if not values:
            return False
        
        query = update(models.categories).where(
            models.categories.c.id == category_id
        ).values(**values)
        result = await self.database.execute(query)
        return result > 0

    async def delete(self, category_id: int) -> bool:
        """Удалить категорию"""
        delete_links = delete(models.task_categories).where(
            models.task_categories.c.category_id == category_id
        )
        await self.database.execute(delete_links)
        
        query = delete(models.categories).where(models.categories.c.id == category_id)
        result = await self.database.execute(query)
        return result > 0