import os
from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker


class Database:
    def __init__(self):
        self.host = ""
        self.port = ""
        self.user = ""
        self.password = ""
        self.database = ""
    
    def init(self):
        self.database_url = (
            f"postgresql+psycopg://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"
        )
        self.engine = create_async_engine(self.database_url, echo=True, future=True)
        self.async_session_maker = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
    
    def get_session(self):
        async def _get_session():
            async with self.async_session_maker() as session:
                yield session
        return _get_session

    async def create_database(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
