import boto3

# Read index.html from the S3 bucket and return it as a web page
s3 = boto3.client("s3")


BUCKET = "my-bucket-mengleangei-5789707"
KEY = "index.html"


def lambda_handler(event, context):
    page = s3.get_object(Bucket=BUCKET, Key=KEY)["Body"].read().decode("utf-8")
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "text/html"},
        "body": page,
    }
