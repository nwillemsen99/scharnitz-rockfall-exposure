import duckdb

db = duckdb.connect()
db.execute("INSTALL spatial")
db.execute("LOAD spatial")
db.execute("INSTALL httpfs")
db.execute("LOAD httpfs")

print("DuckDB spatial and remote file access are ready.")

db.execute("SET s3_region='us-west-2'")

db.execute("""
COPY(
    SELECT id, geometry
    FROM read_parquet(
        's3://overturemaps-us-west-2/release/2026-10-21.0/theme=buildings/type=building/*'
    )
    WHERE bbox.xmin < 11.280
      AND bbox.xmax > 11.225
      AND bbox.ymin < 47.405
      AND bbox.ymax > 47.360
) TO 'data/raw/overture_buildings_bbox.parquet' (FORMAT PARQUET)
""")

print("Saved bulding candidates")