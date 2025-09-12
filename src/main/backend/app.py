import os
from uvicorn.logging import logging
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from starlette.routing import Route, Mount
from database import Database

class Container:
    def __init__(self):
        self.services = {}
        self.providers = {}
    
    def register(self, name, callback):
        self.services[name] = {
            "callback": callback,
            "singleton": False,
        }
    
    def singleton(self, name, callback):
        self.services[name] = {
            "callback": callback,
            "singleton": True,
        }
    
    def get(self, name):
        if name in self.providers:
            return self.providers[name]
        
        instance = None
        
        if name in self.services:
            res = self.services[name]
            instance = res["callback"]()
            if res["singleton"]:
                self.providers[name] = instance
        
        return instance
    
    def init(self):
        for name, item in self.services.items():
            if item["singleton"]:
                self.get(name)
    
    async def start(self):
        for name, item in self.services.items():
            if item["singleton"]:
                provider = self.get(name)
                if hasattr(provider, "start"):
                    await provider.start()
    
    def print(self, message, end="\n", flush=True):
        print(message, end=end, flush=flush)
    
    def log(self, message):
        logger = self.get("logger")
        logger.info(message)
    
    def exception(self, message):
        logger = self.get("logger")
        logger.exception(message)


class Web:
    def __init__(self, app):
        self.app = app
        self.fastapi = app.get("fastapi")
        self.fastapi.add_exception_handler(404, self.not_found_page)
        self.fastapi.add_api_route("/", self.index_page, methods=["GET"])
        self.fastapi.add_api_route("/robots.txt", self.static("public/robots.txt"), methods=["GET"])
        self.fastapi.mount("/assets", StaticFiles(directory=self.app.public_path("assets")))
        self.fastapi.mount("/dist", StaticFiles(directory=self.app.public_path("dist")))
    
    async def __call__(self, scope, receive, send):
        return await self.fastapi(scope, receive, send)
    
    def static(self, file_name):
        async def response(request):
            return FileResponse(self.app.path(file_name))
        return response
    
    async def not_found_page(self, request, exception):
        return FileResponse(self.app.path("main/frontend/index.html"), status_code=404)
    
    async def index_page(self, request):
        return FileResponse(self.app.path("main/frontend/index.html"))


class App(Container):
    def __init__(self):
        
        Container.__init__(self)
        
        # Base app path
        self.base_path = "/app"
        self.cloud_env = os.getenv("CLOUD_ENV")
        self.debug_ai = False
        
        # Register singleton
        self.singleton("fastapi", lambda: FastAPI())
        
        # Register database
        def create_database():
            database = Database()
            database.host = os.getenv("DB_HOST")
            database.port = int(os.getenv("DB_PORT", 5432))
            database.user = os.getenv("DB_USER")
            database.password = os.getenv("DB_PASSWORD")
            database.database = os.getenv("DB_NAME")
            database.init()
            return database
        self.singleton("database", create_database)
        
        # Register logger
        self.singleton("logger", lambda: logging.getLogger("uvicorn"))
        
        # Register api
        #self.singleton("agent_api", lambda: AgentApi(self))
        
        # Register singleton
        self.singleton("web", lambda: Web(self))
    
    def path(self, *args):
        args = [self.base_path] + list(args)
        return os.path.join(*args)
    
    def public_path(self, *args):
        args = ["public"] + list(args)
        return self.path(*args)
    
    def print_routes(self):
        
        """
        Print starlette routes
        """
        
        def list_routes(routes, prefix=""):
            urls = []
            for route in routes:
                if isinstance(route, Route):
                    urls.append(f"{prefix}{route.path}")
                elif isinstance(route, Mount):
                    urls.extend(list_routes(route.routes, prefix + route.path))
            return urls
        
        for url in list_routes(self.get("starlette").routes):
            print(url)
