# Cloud Lab 6 Submission — S3 Events with AWS Lambda

- **Student name:** MENG LEANGEI
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5789707=MENG_LEANGEI_2
- **Bucket name:** my-bucket-253122351072
- **Date completed:** 2026-12-14

---

## Files sorted by type

![Uploaded file moved into its type folder](images/01-s3-organized.png)

Which files did you upload, and which folders did the function create?

I uploaded two image files, `tp.jpg` and `Meng_Leangei.JPG`, to the root of the bucket `my-bucket-253122351072`. Each upload triggered the Lambda function `educative-lambda-function`. The function read the file extension, made it lowercase and moved the file into a folder named after it. It created the **`jpg/`** folder, which now holds both `jpg/tp.jpg` and `jpg/Meng_Leangei.JPG`. The original copies in the bucket root were deleted, so the root only shows the `jpg/` folder.

## CloudWatch logs

![CloudWatch log events](images/02-cloudwatch-logs.png)

The log stream in `/aws/lambda/educative-lambda-function` shows one invocation (Request ID `c309c0de-e535-47ed-81f1-3ffa9557e74f`) on the Python 3.12 runtime:

- `Moved Meng_Leangei.JPG to jpg/Meng_Leangei.JPG`: the function moved the upload into its type folder.
- `We have 2 jpg file(s).`: the function counted the files in each type folder.
- `REPORT ... Duration: 556.69 ms Billed Duration: 1078 ms Memory Size: 128 MB Max Memory Used: 92 MB`: Lambda's summary of the run. The billed duration includes the cold-start `INIT_START` time.

## Function code

My function code is in [lambda_function.py](lambda_function.py).

How it works:

1. It reads the bucket name and the object key from the S3 event (`event['Records'][0]`) and decodes the key with `unquote_plus`, so names with spaces or special characters work.
2. It takes the file extension in lowercase (`.JPG` becomes `jpg`). It skips files with no extension and files whose key already contains `/`. That second check stops an endless loop, because the copy into `jpg/` is itself a new object.
3. It calls `copy_object` to copy the file to `<extension>/<filename>`, then `delete_object` to remove the original, which is how a "move" is done in S3.
4. It calls `list_objects_v2` with `Delimiter='/'` to find every type folder, counts the files in each one and prints the totals to CloudWatch.

---

## Questions

**1. Describe, step by step, what happens from the moment you click Upload until the log line appears in CloudWatch. Name each AWS service involved.**

1. **Amazon S3**: the browser sends the file to the bucket with an HTTP `PUT` request, and S3 stores the new object.
2. **S3 Event Notifications**: the bucket has an event notification for `s3:ObjectCreated:Put`. S3 builds an event record in JSON (bucket name, object key, size, etc.) and sends it to the target.
3. **AWS Lambda**: Lambda receives the event and runs `educative-lambda-function` asynchronously. If no warm environment is available, it first starts one (a cold start, shown as `INIT_START`) on the Python 3.12 runtime. It then calls `lambda_handler(event, context)`.
4. **AWS IAM / STS**: the function runs with the temporary credentials of the execution role `LabRole`. boto3 uses them to sign its calls.
5. **Amazon S3 again**: the function calls `CopyObject` to copy the file into the `jpg/` folder, `DeleteObject` to delete the original and `ListObjectsV2` to count the files.
6. **Amazon CloudWatch Logs**: Lambda sends everything the function `print`s, plus the `START`, `END` and `REPORT` lines, to the log group `/aws/lambda/educative-lambda-function`. The lines appear there as log events within a few seconds.

**2. Why was the trigger limited to PUT events? What would happen with All object create events?**

The function writes to the same bucket that triggers it. Uploading through the console is a `PUT`, but the function's own `copy_object` call is a **Copy** event (`s3:ObjectCreated:Copy`). With only `PUT` events selected, the copy into `jpg/` does not trigger the function again.

With **All object create events** (`s3:ObjectCreated:*`), every copy the function makes would trigger a new run. That can become a **recursive loop**: the function runs again and again, writes more objects and runs up Lambda and S3 charges. My code also skips keys that contain `/` as a second safeguard, but limiting the trigger to `PUT` stops the loop where it starts. AWS warns about this when you configure a trigger whose input and output bucket are the same.

**3. The function uses LabRole. Which two permissions does this role need for the function to work?**

1. **Amazon S3 access to the bucket**: `s3:GetObject` (to read the source of the copy), `s3:PutObject` (to write the new object), `s3:DeleteObject` (to remove the original) and `s3:ListBucket` (for `list_objects_v2`).
2. **CloudWatch Logs write access**: `logs:CreateLogGroup`, `logs:CreateLogStream` and `logs:PutLogEvents`, so the function's output reaches CloudWatch. This is the same set of permissions as the `AWSLambdaBasicExecutionRole` policy.

S3 itself also needs permission to invoke the function (`lambda:InvokeFunction`). That permission goes in the function's **resource-based policy**, not in `LabRole`, and the console adds it automatically when you add the S3 trigger.

**4. You never started or stopped a server in this lab. Who runs your code, and what do you pay for?**

**AWS runs the code.** Lambda is a **serverless** service: AWS provides, patches and scales the servers and the Python runtime. It creates an execution environment when an event arrives and removes it when it has been idle for a while. I only supplied the code, the memory size and the trigger.

I pay only for what the function actually uses:

- **Number of requests** (invocations), and
- **Compute time**, measured in GB-seconds: billed duration multiplied by allocated memory. My run was billed for 1078 ms at 128 MB.

Nothing is charged while the function is idle. The Lambda free tier (1 million requests and 400,000 GB-seconds per month) easily covers this lab. Storing the files and making the S3 requests are charged separately by **Amazon S3**, and storing log data by **CloudWatch Logs**.

## Problems and how I solved them (optional)

- **Upper-case extensions:** `Meng_Leangei.JPG` has an upper-case extension. Using `.lower()` on the extension puts both `.jpg` and `.JPG` files in the same `jpg/` folder instead of creating a separate `JPG/` folder.
- **Risk of a recursive loop:** besides limiting the trigger to `PUT`, I added a check that skips any key already inside a folder (`'/' in s3_key`), so the function never processes its own output.
- **File names with spaces:** S3 URL-encodes keys in the event (a space becomes `+`), so I used `unquote_plus` to decode the key before copying.

## AI note (optional)

An AI tool suggested decoding the object key with `urllib.parse.unquote_plus`, because S3 event keys are URL-encoded. To check it, I read the S3 event message structure in the AWS documentation, which says the key is URL-encoded. I also confirmed that the copy worked and that the `Moved ...` line in CloudWatch showed the correct decoded name.

## Clean up

- [ ] Lambda function deleted.
- [ ] S3 bucket emptied and deleted.
