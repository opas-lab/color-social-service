import json
from config import CFG
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class Database:
    _instance = None

    @staticmethod
    def get_instance():
        """Static access method."""
        if Database._instance is not None:
            return Database._instance

        return Database()

    def __init__(self):
        """Virtually private constructor."""
        if Database._instance is not None:
            raise Exception("This class is a singleton!")

        self.engine = create_engine(
            CFG.db.uri,
            json_serializer = lambda x: json.dumps(x, ensure_ascii = False, indent = 2),
            pool_size = 100,  # 连接池默认保持的连接数（基础并发能力）
            max_overflow = 140,  # 超出pool_size的临时连接数（峰值并发扩展）
            pool_timeout = 30,  # 获取连接的超时时间（避免无限等待）
            pool_recycle = 600,  # 连接存活时间（秒），需小于数据库idle超时
            pool_pre_ping = True,  # 每次获取连接前检测有效性（防死连接）
            pool_use_lifo = True  # 用LIFO策略复用连接（提高效率）
        )
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,  # commit 后不失效实例，便于接口返回后转 dict
        )
        Database._instance = self

    def get_session(self):
        session = self.create_session()
        try:
            yield session
        finally:
            session.close()

    def create_session(self):
        """供非接口场景手动获取 Session（返回 Session 实例）"""
        return self.SessionLocal()  # 直接返回新的 Session 实例


database = Database.get_instance()

# create in local db, then export DDL for server use
if CFG.db.create_all:
    # DO NOT delete below import statements because create_all creates tables according to them
    from entities.friend import Friend
    from entities.online import Online

    print("Creating database...")
    Base.metadata.create_all(database.engine)
    print("Creating database done!")
