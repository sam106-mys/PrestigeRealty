from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import DATABASE_URL


connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _is_sqlite() -> bool:
    return DATABASE_URL.startswith("sqlite")


def _is_mysql() -> bool:
    return "mysql" in DATABASE_URL


def _migrate_users(connection, inspector, table_names: set[str]) -> None:
    if "users" not in table_names:
        return

    user_columns = {column["name"] for column in inspector.get_columns("users")}
    if "active" in user_columns:
        return

    if _is_mysql():
        connection.execute(text("ALTER TABLE users ADD COLUMN active BOOLEAN NOT NULL DEFAULT TRUE"))
    else:
        connection.execute(text("ALTER TABLE users ADD COLUMN active BOOLEAN"))
        connection.execute(text("UPDATE users SET active = 1 WHERE active IS NULL"))


def _migrate_properties(connection, inspector, table_names: set[str]) -> None:
    if "properties" not in table_names:
        return

    property_columns = {column["name"] for column in inspector.get_columns("properties")}
    if "updated_at" not in property_columns:
        connection.execute(text("ALTER TABLE properties ADD COLUMN updated_at DATETIME"))
        connection.execute(text("UPDATE properties SET updated_at = created_at WHERE updated_at IS NULL"))


def _migrate_property_images(connection, inspector, table_names: set[str]) -> None:
    if "property_images" not in table_names:
        return

    image_columns = {column["name"] for column in inspector.get_columns("property_images")}
    legacy_image_columns = {"image_url", "alt_text", "primary_image", "sort_order"}

    if legacy_image_columns.intersection(image_columns):
        if _is_mysql():
            connection.execute(
                text(
                    """
                    CREATE TABLE property_images_new (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        property_id INT NOT NULL,
                        url VARCHAR(500) NOT NULL,
                        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        CONSTRAINT fk_property_images_property FOREIGN KEY (property_id)
                            REFERENCES properties(id) ON DELETE CASCADE
                    )
                    """
                )
            )
        else:
            connection.execute(
                text(
                    """
                    CREATE TABLE property_images_new (
                        id INTEGER PRIMARY KEY,
                        property_id INTEGER NOT NULL,
                        url VARCHAR(500) NOT NULL,
                        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
                    )
                    """
                )
            )
        connection.execute(
            text(
                """
                INSERT INTO property_images_new (id, property_id, url, created_at)
                SELECT id,
                       property_id,
                       COALESCE(url, image_url),
                       COALESCE(created_at, CURRENT_TIMESTAMP)
                FROM property_images
                WHERE COALESCE(url, image_url) IS NOT NULL
                """
            )
        )
        connection.execute(text("DROP TABLE property_images"))
        if _is_mysql():
            connection.execute(text("RENAME TABLE property_images_new TO property_images"))
        else:
            connection.execute(text("ALTER TABLE property_images_new RENAME TO property_images"))
        return

    if "url" not in image_columns:
        connection.execute(text("ALTER TABLE property_images ADD COLUMN url VARCHAR(500)"))
        if "image_url" in image_columns:
            connection.execute(text("UPDATE property_images SET url = image_url WHERE url IS NULL"))
    if "created_at" not in image_columns:
        connection.execute(text("ALTER TABLE property_images ADD COLUMN created_at DATETIME"))
        connection.execute(
            text("UPDATE property_images SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
        )


def _migrate_analytics_events(connection, inspector, table_names: set[str]) -> None:
    if "analytics_events" not in table_names:
        return

    analytics_columns = {column["name"] for column in inspector.get_columns("analytics_events")}
    if "event_type" not in analytics_columns:
        connection.execute(text("ALTER TABLE analytics_events ADD COLUMN event_type VARCHAR(80)"))
    if "type" in analytics_columns:
        connection.execute(
            text("UPDATE analytics_events SET event_type = type WHERE event_type IS NULL AND type IS NOT NULL")
        )
    if "created_at" not in analytics_columns:
        connection.execute(text("ALTER TABLE analytics_events ADD COLUMN created_at DATETIME"))
    if "occurred_at" in analytics_columns:
        connection.execute(
            text(
                "UPDATE analytics_events SET created_at = occurred_at "
                "WHERE created_at IS NULL AND occurred_at IS NOT NULL"
            )
        )
    connection.execute(
        text("UPDATE analytics_events SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
    )


def _migrate_saved_properties(connection, inspector, table_names: set[str]) -> None:
    if "saved_properties" not in table_names:
        return

    saved_columns = {column["name"] for column in inspector.get_columns("saved_properties")}
    if "id" not in saved_columns:
        if _is_mysql():
            connection.execute(
                text(
                    """
                    CREATE TABLE saved_properties_new (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id INT NOT NULL,
                        property_id INT NOT NULL,
                        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE KEY uq_saved_user_property (user_id, property_id),
                        CONSTRAINT fk_saved_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                        CONSTRAINT fk_saved_property FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
                    )
                    """
                )
            )
        else:
            connection.execute(
                text(
                    """
                    CREATE TABLE saved_properties_new (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        property_id INTEGER NOT NULL,
                        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE (user_id, property_id),
                        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                        FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
                    )
                    """
                )
            )
        created_at_expr = "COALESCE(created_at, CURRENT_TIMESTAMP)" if "created_at" in saved_columns else "CURRENT_TIMESTAMP"
        connection.execute(
            text(
                f"""
                INSERT INTO saved_properties_new (user_id, property_id, created_at)
                SELECT user_id, property_id, {created_at_expr}
                FROM saved_properties
                """
            )
        )
        connection.execute(text("DROP TABLE saved_properties"))
        if _is_mysql():
            connection.execute(text("RENAME TABLE saved_properties_new TO saved_properties"))
        else:
            connection.execute(text("ALTER TABLE saved_properties_new RENAME TO saved_properties"))
        return

    if "created_at" not in saved_columns:
        connection.execute(text("ALTER TABLE saved_properties ADD COLUMN created_at DATETIME"))
        connection.execute(
            text("UPDATE saved_properties SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
        )


def ensure_schema_compatibility() -> None:
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())
    if "properties" not in table_names:
        return

    with engine.begin() as connection:
        _migrate_users(connection, inspector, table_names)
        _migrate_properties(connection, inspector, table_names)
        _migrate_property_images(connection, inspector, table_names)
        _migrate_analytics_events(connection, inspector, table_names)
        _migrate_saved_properties(connection, inspector, table_names)


def ensure_sqlite_compatibility() -> None:
    ensure_schema_compatibility()
