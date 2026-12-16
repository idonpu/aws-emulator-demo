import boto3

s3 = boto3.client("s3")

s3.create_bucket(
    Bucket="test-bucket"
)
print([b["Name"] for b in s3.list_buckets()["Buckets"]])