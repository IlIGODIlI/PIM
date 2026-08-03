from app.core.database import engine, Base
import app.traffic.models
import app.main

Base.metadata.create_all(bind=engine)
print("Created missing traffic tables")
