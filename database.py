

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f329ae9aa1de4e22a3d7f25ce25d242a-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzU3MTIzMTcsInAiOnsicm9hIjp7Im5zIjpbIjAxOWQ3MGIzLThkMDEtNzRkMy1hZWU4LTU0OGZjNjFkZDY1NiJdfSwicnciOnsibnMiOlsiMDE5ZDcwYjMtOGQwMS03NGQzLWFlZTgtNTQ4ZmM2MWRkNjU2Il19fSwicmlkIjoiZjRmYjdiZWMtN2I3Yi00MTJkLWFmMzgtYWJhYTk2MTlhMmYyIn0.aO8WXvMEn13kynd8wF9cSklKjl5cYVbmq_qEmGpX7onN80X3mHyZ_qRbWxm7RErInmvOQEfTbsY5VdupN-nPBg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

