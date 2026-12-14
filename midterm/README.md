# Midterm Practical Exam — Variant 10 (Warm-Standby Failover with an Elastic IP and EBS)

- **Student name:** Meng Leangei
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5623115=MENG_LEANGEI
- **Elastic IP address:** 3.89.12.38
- **Date completed:** 2026-12-04

## 1. Custom VPC
<img src="images/01-ha-vpc-subnet.png" alt="ha-vpc subnet and route table" width="800">

## 2. Data Volume on the Primary
<img src="images/02-primary-volume-mounted.png" alt="site-data mounted by UUID on web-primary" width="800">

## 3. Elastic IP on the Primary
<img src="images/03-eip-on-primary.png" alt="site-eip on web-primary" width="800">

<img src="images/04-notices-from-primary.png" alt="Notices served by web-primary" width="800">

## 4. Failover
<img src="images/05-volume-moved.png" alt="Primary stopped, volume on web-standby" width="800">

<img src="images/06-eip-on-standby.png" alt="site-eip on web-standby" width="800">

<img src="images/07-notices-from-standby.png" alt="Same notices served by web-standby" width="800">

## 5. Reboot Test
<img src="images/08-standby-after-reboot.png" alt="Volume mounted after reboot" width="800">

## 6. README Question
**Why us-east-1a, and what if the whole Availability Zone were lost (1–3 sentences):**

An EBS volume lives in one Availability Zone and can only be attached to an EC2 instance in that same AZ, so `web-standby` had to be in us-east-1a (where `site-data` was created) for the volume to be detached from `web-primary` and attached to it. If the whole us-east-1a AZ were lost, I would recover the notices from an EBS snapshot of `site-data` (snapshots are stored in S3 across the Region), creating a new volume from that snapshot in another AZ such as us-east-1b and attaching it to a standby server there, then moving the Elastic IP to it.

## Clean-Up Confirmation
- [ ] `site-eip` released, `web-standby`, `web-primary`, `site-data`, `site-sg`, `ha-igw`, and `ha-vpc` deleted.
