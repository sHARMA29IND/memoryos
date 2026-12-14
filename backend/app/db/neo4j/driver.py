from functools import lru_cache

from neo4j import AsyncDriver, AsyncGraphDatabase

from app.core.config import get_settings


@lru_cache
def get_neo4j_driver() -> AsyncDriver:
    settings = get_settings()
    return AsyncGraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password),
        max_connection_pool_size=50,
    )


async def ensure_constraints() -> None:
    driver = get_neo4j_driver()
    async with driver.session() as session:
        await session.run(
            "CREATE CONSTRAINT memory_id IF NOT EXISTS "
            "FOR (m:Memory) REQUIRE m.id IS UNIQUE"
        )
        await session.run(
            "DROP CONSTRAINT entity_name IF EXISTS"
        )
        await session.run(
            "CREATE INDEX entity_name_org IF NOT EXISTS "
            "FOR (e:Entity) ON (e.name, e.org_id)"
        )
        await session.run(
            "CREATE CONSTRAINT concept_name IF NOT EXISTS "
            "FOR (c:Concept) REQUIRE c.name IS UNIQUE"
        )
