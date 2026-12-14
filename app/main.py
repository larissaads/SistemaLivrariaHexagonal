from app.infrastructure.container.container import Container
from app.infrastructure.fast_api import create_app

container = Container()
container.config.database_url.from_env("DATABASE_URL", "sqlite:///./library.db")

application = create_app(container)
