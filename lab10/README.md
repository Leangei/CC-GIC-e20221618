# Cloud Lab 10 Submission — Infrastructure as Code

- **Student name:** MENG LEANGEI
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5789707=MENG_LEANGEI_2
- **Where I ran Terraform:** AWS CloudShell (Linux) in `us-east-1`, Terraform version: TODO
- **Date completed:** 2026-12-26

---

## Part 10.1 — AWS CloudFormation

### Stack created

![Stack resources](images/01-cf-resources.png)

The stack `cf-lab-stack` is **CREATE_COMPLETE** with two resources: `Instance` (`i-01f23150907ea88df`) and `SecurityGroup`.

![Stack outputs](images/02-cf-outputs.png)

The output `InstanceEndpoint` gives the URL of the web server.

![First instance in the browser](images/03-cf-browser.png)

Note: I took this screenshot after the stack update, so its address (`ec2-44-203-73-204`) matches the updated outputs below and not the first outputs (`ec2-3-86-167-119`). It is the same instance. Question 1 explains why the address changed.

### Stack updated

![Resources after the update](images/04-cf-updated-resources.png)

The stack is **UPDATE_COMPLETE** and now has four resources. `SecondInstance` (`i-0aed75a461ebc6b92`) and `SecondSecurityGroup` are new.

![Outputs after the update](images/05-cf-updated-outputs.png)

![Second instance in the browser](images/06-cf-second-browser.png)

Templates: [original](cloudformation/CloudFormation_Lab_Template.yaml) · [updated](cloudformation/CloudFormation_Lab_Updated_Template.yaml)

---

## Part 10.2 — Terraform

### S3 bucket, object and policy

![terraform apply: bucket](images/07-tf-s3-apply.png)

This apply added the ownership controls, the public access block and the `public-read` ACL to the bucket `my-bucket-mengleangei-5789707`.

![terraform apply: index.html](images/08-tf-object-apply.png)

![index.html in the bucket](images/09-tf-s3-ls.png)

![Bucket policy](images/10-tf-bucket-policy.png)

The policy allows everyone (`Principal: "*"`) to run `s3:GetObject` on the bucket's objects.

### Lambda function and function URL

![terraform apply: Lambda](images/11-tf-lambda-apply.png)

The function uses the existing `LabRole`, because the Learner Lab does not allow creating IAM roles.

![function_url output](images/12-tf-function-url.png)

![Function URL in the browser](images/13-tf-function-url-browser.png)

The Lambda function reads `index.html` from the S3 bucket and returns it as a web page.

### EC2 instance

![Security group port 3000](images/14-tf-security-group.png)

![public_ip output](images/15-tf-public-ip.png)

![React app](images/16-tf-react-app.png)

The React app runs at `http://54.234.157.255:3000`, the address from the `public_ip` output.

My Terraform code: [main.tf](terraform/main.tf) · [lambda.py](terraform/lambda.py) · [index.html](terraform/index.html)

---

## Questions

**1. In the CloudFormation Changeset preview of the update, which resources were added, and was the first instance changed or replaced? How can you tell?**

`SecondInstance` and `SecondSecurityGroup` were added. The first instance was **changed, not replaced**: the updated template has a different `UserData` for it.

I can tell because its physical ID is `i-01f23150907ea88df` both before and after the update, and its status is `UPDATE_COMPLETE`. A replaced instance would have a new ID. Its public DNS name did change, from `ec2-3-86-167-119` to `ec2-44-203-73-204`, because CloudFormation stops and starts the instance to change its user data, and it gets a new public IP when it starts.

The page still shows the old text without the host name, because user data scripts run only on the first boot by default.

**2. To remove everything in Part 10.1 you deleted one stack. What is the advantage compared with deleting each resource in the console?**

CloudFormation knows every resource that belongs to the stack, so one action deletes them all in the right order. For example, it terminates an instance before it deletes the security group the instance uses. By hand, I would have to find each resource and work out the order myself, and I could forget one that keeps costing money.

**3. Why did you run `terraform init` again before creating the Lambda function?**

The Lambda code uses `data "archive_file"` to zip `lambda.py`. This comes from a new provider, `hashicorp/archive`, while the first `init` had only downloaded the `aws` provider. `terraform init` downloads the providers that the code needs, so without running it again, `plan` and `apply` stop with an error about the missing provider.

**4. What is stored in `terraform.tfstate`, and why must it not be committed to Git?**

It stores, in JSON, the link between the resources in my code and the real resources in AWS: their IDs, ARNs, all their attributes, and the outputs. Terraform compares it with the code and with AWS to decide what to create, change or destroy.

It must not be committed for two reasons:

- It can contain secrets, such as passwords, in plain text, and they would stay in the Git history.
- It changes with every apply. An old copy or a merge conflict could make Terraform work from wrong information. Teams use a remote backend with locking instead, for example S3.

**5. The `aws_s3_bucket_acl` block has a `depends_on`. What would go wrong without it?**

The ACL block refers only to the bucket, so Terraform would not know that it also needs the ownership controls and the public access block. It could create all three at the same time, and the ACL could come first. New buckets have ACLs disabled and block public access by default, so the apply could fail with `AccessControlListNotSupported` or `AccessDenied`. It might also work on some runs and fail on others, depending on the timing. In my apply output, the ACL was created only after the other two were complete.

**6. Compare CloudFormation and Terraform: name one thing they have in common and one difference you noticed in this lab.**

- **In common:** both are declarative. I describe the resources I want in a file, and the tool works out what to do. Both also show the changes before making them (the change set preview and `terraform plan`/`apply`).
- **Difference:** CloudFormation is an AWS service that keeps track of the stack for me, so I only uploaded a YAML template in the console. Terraform is a separate command-line tool that uses HCL, needs `terraform init` to download providers, and keeps its state in a file that I must look after. With other providers, it can also manage resources outside AWS.

## Problems and how I solved them (optional)

When I applied `index.html`, the plan also showed `aws_s3_bucket_public_access_block` changing from `true` to `false`, although I had already set it to `false` in the previous apply. The setting had been changed outside Terraform. Terraform detected the difference (drift), and the same apply set it back to match my code.

## AI note (optional)

## Clean up

- [x] Stack `cf-lab-stack` deleted.
- [x] `terraform destroy` finished with *Destroy complete*.
