import os

from dotenv import load_dotenv
import psycopg

load_dotenv(override=True)
url = os.environ["DATABASE_URL"]

with psycopg.connect(url) as conn:
  row = conn.execute("select count(*) from chunks").fetchone()
  print(row)