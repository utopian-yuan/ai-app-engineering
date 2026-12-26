from alembic import context
from api.store import database, metadata

with database().begin() as conn:
    context.configure(connection=conn, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()
