
import os
import boto3
from urllib.parse import unquote_plus

s3 = boto3.client('s3')


def lambda_handler(event, context):

    # Get bucket and uploaded file information
    s3_bucket = event['Records'][0]['s3']['bucket']['name']

    s3_key = unquote_plus(
        event['Records'][0]['s3']['object']['key']
    )

    # Get file extension
    file_type = os.path.splitext(s3_key)[1][1:].lower()

    if not file_type:
        print("File has no extension. Skipping.")
        return

    # Avoid processing files already inside type folders
    if '/' in s3_key:
        print("File is already inside a folder. Skipping.")
        return

    # Create destination key
    new_s3_key = file_type + '/' + os.path.basename(s3_key)

    # Copy file into its type folder
    s3.copy_object(
        Bucket=s3_bucket,
        CopySource={
            'Bucket': s3_bucket,
            'Key': s3_key
        },
        Key=new_s3_key
    )

    # Delete original file
    s3.delete_object(
        Bucket=s3_bucket,
        Key=s3_key
    )

    print("Moved {} to {}".format(s3_key, new_s3_key))

    # Find all file-type folders
    response = s3.list_objects_v2(
        Bucket=s3_bucket,
        Delimiter='/'
    )

    folder_names = response.get('CommonPrefixes', [])

    # Count files in each folder
    for folder in folder_names:

        folder_name = folder['Prefix'].strip('/')

        result = s3.list_objects_v2(
            Bucket=s3_bucket,
            Prefix=folder['Prefix']
        )

        files = result.get('Contents', [])

        num_files = sum(
            1 for obj in files
            if not obj['Key'].endswith('/')
        )

        print(
            'We have {} {} file(s).'.format(
                num_files, folder_name
            )
        )

    return {
        'status': 'success',
        'moved_file': new_s3_key
    }
