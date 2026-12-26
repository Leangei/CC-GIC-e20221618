# Cloud Lab 3 Challenge Submission — Secure S3 Bucket

- **Student name:** MENG LEANGEI
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5789707=MENG_LEANGEI_2
- **Bucket name:** `clab-datastore-mengleangei-5789707`
- **Date completed:** 2026-12-26

---

## 1. Bucket

![Bucket list](images/01-bucket.png)

The bucket is in US East (N. Virginia) `us-east-1`.

## 2. Object ownership

![Object Ownership](images/02-object-ownership.png)

Object Ownership is set to **Bucket owner preferred**, so ACLs are enabled. The ACL gives access only to the bucket owner. **Everyone (public access)** has no permissions there, so public access comes only from the bucket policy.

## 3. Public access policy

![Bucket policy](images/03a-bucket-policy.png)

![Public object loaded in the browser](images/03b-public-object.png)

`public/index.html` opens in the browser without signing in.

![Private object denied](images/03c-private-object.png)

`private.txt` is outside `public/`, so S3 returns `AccessDenied`.

My policy is in [bucket-policy.json](bucket-policy.json). Explain which line limits public access to the `public/` folder:

```json
"Resource": "arn:aws:s3:::clab-datastore-mengleangei-5789707/public/*"
```

The `Resource` line does this. The policy applies only to objects whose key starts with `public/`. If it ended in `/*` instead of `/public/*`, every object in the bucket would be public. The `Action` line also limits the access to `s3:GetObject`, so visitors can read these objects but cannot list, upload or delete anything.

## 4. Versioning

![Versioning enabled](images/04-versioning.png)

## 5. Lifecycle rule

![Lifecycle rule](images/05-lifecycle.png)

The rule `noncurrent-to-standard-ia` is enabled for the entire bucket. It moves noncurrent versions to Standard-IA 30 days after they become noncurrent. Current versions are not affected.

---

## Questions

**1. You turned off parts of Block Public Access for this bucket. Why was that needed, and why is it still safe for the objects outside `public/`?**

Block Public Access overrides the bucket policy. While its bucket policy settings are on, S3 rejects a new policy that allows `"Principal": "*"`, and it blocks public access through an existing one. I had to turn those settings off for my policy to work.

Turning them off does not make anything public by itself. S3 objects are private by default, and a request is denied unless something allows it. My policy allows only `public/*`, and the bucket ACL gives nothing to Everyone, so no rule allows public access to the other objects. My test shows this: `private.txt` returned `AccessDenied`.

**2. What is a noncurrent version? Give an example from your own test.**

When versioning is enabled and I upload an object with the same key again, S3 does not overwrite the old one. The new upload becomes the **current version**, and the old one is kept as a **noncurrent version** with its own version ID. A normal request returns the current version, but I can still get or restore the old one by its version ID. Deleting an object without giving a version ID also makes its last version noncurrent, because S3 only adds a delete marker on top.

Example from my test: TODO

**3. Why move noncurrent versions to S3 Standard-IA instead of deleting them?**

Old versions are a backup: if someone overwrites or deletes a file by mistake, I can restore it. Deleting them would remove that protection. They are rarely read, so Standard-IA suits them: storage costs less per GB than S3 Standard, and they can still be read immediately when needed. The trade-off is a fee for each retrieval, which matters little for data that is almost never read.

## AI note (optional)

## Clean up

- [ ] All object versions deleted and the bucket deleted.
