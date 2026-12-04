# Midterm Practical Exam — Variant 10 (Warm-Standby Failover with an Elastic IP and EBS)

- **Student name:** Meng Leangei
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5623115=MENG_LEANGEI
- **Elastic IP address:** 3.89.12.38
- **Date completed:** 2026-12-04

## 1. Custom VPC
![ha-vpc subnet and route table](images/01-ha-vpc-subnet.png)

## 2. Data Volume on the Primary
![site-data mounted by UUID on web-primary](images/02-primary-volume-mounted.png)

## 3. Elastic IP on the Primary
![site-eip on web-primary](images/03-eip-on-primary.png)
![Notices served by web-primary](images/04-notices-from-primary.png)

## 4. Failover
![Primary stopped, volume on web-standby](images/05-volume-moved.png)
![site-eip on web-standby](images/06-eip-on-standby.png)
![Same notices served by web-standby](images/07-notices-from-standby.png)

## 5. Reboot Test
![Volume mounted after reboot](images/08-standby-after-reboot.png)

## 6. README Question
**Why us-east-1a, and what if the whole Availability Zone were lost (1–3 sentences):**

An EBS volume lives in one Availability Zone and can only be attached to an EC2 instance in that same AZ, so `web-standby` had to be in us-east-1a (where `site-data` was created) for the volume to be detached from `web-primary` and attached to it. If the whole us-east-1a AZ were lost, I would recover the notices from an EBS snapshot of `site-data` (snapshots are stored in S3 across the Region), creating a new volume from that snapshot in another AZ such as us-east-1b and attaching it to a standby server there, then moving the Elastic IP to it.

## Clean-Up Confirmation
- [ ] `site-eip` released, `web-standby`, `web-primary`, `site-data`, `site-sg`, `ha-igw`, and `ha-vpc` deleted.
