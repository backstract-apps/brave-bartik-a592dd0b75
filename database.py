

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-457083041e4d4f9199dd07eee949c854-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzY3NTUxMzQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWRhZWRiLWM2MDEtN2QzMS1iZWY0LTM2NDg4NGMxNmVlYiJdfSwicnciOnsibnMiOlsiMDE5ZGFlZGItYzYwMS03ZDMxLWJlZjQtMzY0ODg0YzE2ZWViIl19fSwicmlkIjoiNzkxYTc0NzctYTRmMy00MTVkLWI3ZWQtZTY3NjJhNGM3OGExIn0.rdd0x-FnHCxzMt2EpvyDCj77gpnxUh_TGhsXm-qu3BW84nC09AWsePOFHk-GHriek3-h6KmDVbjWQAeSADtfDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

