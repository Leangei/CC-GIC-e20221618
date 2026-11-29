# Cloud Lab 5 Submission — AWS Database Lab

- **Student name:** MENG LEANGEI
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5623115=MENG_LEANGEI
- **Date completed:** 2026-11-22

---

## 1. Security Group Rules

`aws-database-options-security-group` (`sg-0f490359a336945f0`) in `vpc-0aae89aaba2607b12`, with 3 inbound rules (SSH port 22, Custom TCP ports 8000 and 5173) and 1 outbound rule.

![Security group rules](images/01-security-group.png)

## 2. EC2 Instance Running

`aws-database-options-lab-instance` (`i-027c0001f09936504`, `t2.micro`, us-east-1a) in the **Running** state, with public IP `18.234.103.133`.

![EC2 instance running](images/02-ec2-running.png)

## 3. S3 Bucket

The `leangei-bucket` bucket with **Block all public access** turned **Off** and its bucket policy section.

![S3 bucket permissions](images/03-s3-bucket.png)

## 4. RDS DB Instance

`aws-dbo-sql`: a MySQL Community `db.t4g.small` instance in us-east-1a with the status **Available**.

![RDS DB instance](images/04-rds-sql.png)

From the EC2 instance, I connected to RDS and created the `educative_db` database and the `user_post` table (`id` primary key, `username`).

![RDS educative_db and user_post table](images/11-rds-schema.png)

## 5. Aurora DB Status

The `aws-dbo-aurora` regional cluster is **Available**, with `aws-dbo-aurora-instance-1` as its writer instance.

![Aurora DB status](images/05-aurora-cluster.png)

From the EC2 instance, I connected to Aurora and checked the `users` table in `educative_db` (`email` primary key, `username`, `password`).

![Aurora users table](images/12-aurora-connect.png)

## 6. DynamoDB Table

The `posts` table is **Active**, with partition key `post_id` (String) and on-demand capacity.

![DynamoDB table](images/06-dynamodb-table.png)

## 7. Application Configuration and Testing

The EC2 terminal shows `axiosConfig.js` with the backend `baseURL` set to `http://18.234.103.133:8000`.

![Application configuration in the terminal](images/07-app-start.png)

The application's sign-in page running in the browser at `http://3.95.22.246:5173`.

> **Note:** I reran the application on a new EC2 instance, so its public IP (`3.95.22.246`) differs from the `18.234.103.133` shown in the earlier screenshots.

![Application in the browser](images/08-app-browser.png)

## 8. Final Infrastructure

The resources created in this lab: EC2 instance, security group, RDS and Aurora databases, DynamoDB table and S3 bucket.

![Final infrastructure](images/09-final-infrastructure.png)

## 9. Signup and Sample Post

After signing up and logging in, the home page at `http://3.95.22.246:5173/home` shows the sample posts ("My post – Hello everyone").

![Signup and sample post](images/10-signup-post.png)

## Errors and troubleshooting (optional)

- In MySQL, `SHOW TABLES;` failed with `ERROR 1046 (3D000): No database selected`. I fixed this by running `USE educative_db;` first.
- A typo (`decribe users;`) caused `ERROR 1064 (42000)`. Running `describe users;` with the correct spelling worked (see screenshot 12).

---

## Questions

1. **Signup writes to the Aurora writer endpoint and login reads from the reader endpoint. With no Aurora Replica, which instance answers the reader endpoint, and why does the application still work?**

   The writer (primary) instance, `aws-dbo-aurora-instance-1`, answers it. Aurora's reader endpoint balances connections across the cluster's Aurora Replicas. When a cluster has no replicas, the reader endpoint connects to the primary instance instead. The primary can serve both reads and writes, so login queries still succeed and they see users that signup just wrote.

2. **What does each table store, and how does `/get_posts` join them?**

   The RDS `user_post` table stores the relationship between a post and its author: `id` (the post ID) and `username`. The DynamoDB `posts` table stores the post itself (content and the S3 image reference), keyed by `post_id`. `/get_posts` selects rows from `user_post`, then for each row looks up the DynamoDB item whose `post_id` equals the RDS `id`. It merges the two into one post with author, content and image. This is an application-side join on the shared post ID.

3. **The post ID is the username followed by `%H:%M:%S`. What happens with two posts in the same second, or at the same time on two different days?**

   Both cases generate the same post ID. In DynamoDB, the second `PutItem` with the same `post_id` silently overwrites the first post's content. In RDS, `id` is the primary key of `user_post`, so the second insert fails with a duplicate-key error (or the request errors out). Either way, the earlier post is lost or the new post cannot be saved. Adding the date plus a unique suffix (or using a UUID) would prevent this.

4. **Why does the post content go into DynamoDB instead of a SQL table?**

   Post content is unstructured, varies in size and is always fetched by one key (`post_id`). It has no joins or relational constraints. A key-value/NoSQL store like DynamoDB fits this access pattern well, needs no fixed schema and scales automatically with on-demand capacity as the number of posts grows. The relational data (users and post ownership) stays in SQL.

5. **Name one risk of storing plaintext passwords, and one of a publicly readable S3 bucket.**

   - **Plaintext passwords:** anyone who gets access to the `users` table (a leaked backup, SQL injection, an over-privileged admin) can read every password at once. Because people reuse passwords, this also compromises their accounts on other sites. Passwords should be stored as salted hashes (bcrypt/Argon2).
   - **Public S3 reads:** anyone who knows or guesses an object URL can download every uploaded image, including private ones. Public objects can also be scraped or hotlinked, which raises data-transfer costs. Pre-signed URLs or CloudFront with restricted access are safer.

## Clean up

- [ ] EC2 instance terminated and `aws-database-options-security-group` deleted.
- [ ] RDS instance `aws-dbo-sql` and Aurora cluster `aws-dbo-aurora` deleted.
- [ ] S3 bucket emptied and deleted.
- [ ] DynamoDB table `posts` deleted.
