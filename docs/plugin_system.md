pip install grain-datalake-gcs
pip install grain-datalake-s3
pip install grain-datalake-avro
           │
           │  (each writes entry_points into site-packages metadata)
           ▼
PluginRegistry._ensure_loaded()
  → reads "grain_datalake.listers" group  →  {"gs": GCSFileLister, "s3": S3FileLister}
  → reads "grain_datalake.readers" group  →  {".parquet": ..., ".avro": AvroReader}
           │
           ▼
DataLakeDataSource("gs://bucket/path/")
  → lister auto-selected by "gs" scheme
  → readers auto-selected by file extension
  → works with any combination of installed plugins