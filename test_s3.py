import boto3

s3 = boto3.client("s3")

bucket_name = "test-bucket"

# 作成
s3.create_bucket(
    Bucket=bucket_name
)
print([b["Name"] for b in s3.list_buckets()["Buckets"]])

# 削除
s3.delete_bucket(
    Bucket=bucket_name
)
print([b["Name"] for b in s3.list_buckets()["Buckets"]])