import os
import duckdb
import boto3
import streamlit as st


def _setting(name, default=""):
    try:
        value = st.secrets.get(name, os.environ.get(name, default))
    except Exception:
        value = os.environ.get(name, default)
    if value is None or value == "":
        return default
    return value


def _s3_config():
    bucket = _setting("TAIFEX_S3_BUCKET")
    region = _setting("TAIFEX_S3_REGION", "ap-southeast-2")
    key_id = _setting("AWS_ACCESS_KEY_ID")
    secret = _setting("AWS_SECRET_ACCESS_KEY")
    return bucket, region, key_id, secret


def _quote(value):
    return str(value).replace("'", "''")


def connect_s3():
    bucket, region, key_id, secret = _s3_config()
    if not bucket:
        st.error("TAIFEX_S3_BUCKET is not set. Data is read from S3 only.")
        st.stop()
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute("INSTALL aws; LOAD aws;")
    if key_id and secret:
        con.execute(f"SET s3_access_key_id = '{_quote(key_id)}';")
        con.execute(f"SET s3_secret_access_key = '{_quote(secret)}';")
    con.execute(f"SET s3_region = '{_quote(region)}';")
    return con, bucket


def load_parquet_from_s3(s3_glob, union_by_name=False):
    con, bucket = connect_s3()
    path = f"s3://{bucket}/{s3_glob}"
    union = "true" if union_by_name else "false"
    try:
        return con.execute(
            f"SELECT * FROM read_parquet('{_quote(path)}', hive_partitioning=true, union_by_name={union})"
        ).df()
    except Exception as e:
        st.error(f"Failed to load data from S3: {e}")
        st.stop()


def read_s3_text(key):
    bucket, region, key_id, secret = _s3_config()
    if not bucket:
        return "N/A"
    try:
        client = boto3.client(
            "s3",
            region_name=region,
            aws_access_key_id=key_id or None,
            aws_secret_access_key=secret or None,
        )
        text = client.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8").strip()
        return text or "N/A"
    except Exception:
        return "N/A"
