# Cloud Lab 8 Submission — Cost Estimation

- **Student name:** MENG LEANGEI
- **Student ID:** e20221618
- **Date completed:** 2026-12-26
- **Public estimate link:** <paste the full link from the Share dialog here>
- **CSV export:** [estimate.csv](estimate.csv)

---

## 1. Services added

![My Estimate with three services](images/01-services-added.png)

My estimate has three services in **US West (Oregon)**: Elastic Load Balancing (Application Load Balancer), Amazon EC2 and Amazon RDS for MySQL.

## 2. Load balancer configuration

![Elastic Load Balancing configuration](images/02-load-balancer.png)

One **Application Load Balancer** in an AWS Region (US West, Oregon).

## 3. EC2 configuration

![EC2 configuration](images/03-ec2.png)

- Tenancy: Shared Instances, Operating system: Linux
- Instance type: **t4g.small**, Pricing strategy: On-Demand
- Workload: **Daily spike traffic**, Monday to Friday, baseline 1 instance, peak 2 instances, peak lasts 8 h 30 min
- Data transfer: 50 GB/month inbound, 200 GB/month outbound to the Internet

## 4. Cost summary

![Estimate summary](images/04-summary.png)

| Service | Monthly cost (USD) | 12-month cost (USD) |
|---|---:|---:|
| Elastic Load Balancing | 51.47 | 617.64 |
| Amazon EC2 | 29.86 | 358.35 |
| Amazon RDS for MySQL | 285.07 | 3,420.84 |
| **Total** | **366.40** | **4,396.80** |

Upfront cost: 0.00 USD.

## 5. CSV export

![CSV export](images/05-csv-export.png)

## 6. Shared link

![Share dialog](images/06-share-link.png)

---

## Questions

**1. Which service costs the most in your estimate? Give one reason from its configuration.**

Amazon RDS for MySQL costs the most: 285.07 USD per month, about 78% of the total. It uses a **db.m6g.large** instance at 100% utilization in a **Multi-AZ** deployment. Multi-AZ runs a second standby instance in another Availability Zone, so I pay for two database instances and two copies of the 100 GB gp2 storage.

**2. Change the RDS deployment from Multi-AZ to Single-AZ (do not save it in your shared estimate). How does the RDS cost change, and what do you lose by choosing Single-AZ?**

With Single-AZ the RDS cost drops to about half (about 142.54 USD per month), because only one instance and one copy of the storage are billed. What I lose is high availability. There is no standby in a second Availability Zone, so if the instance or its AZ fails, or during maintenance, the database is down until it is restored or rebooted. Multi-AZ fails over automatically to the standby, usually in one to two minutes.

**3. The EC2 workload uses Daily spike traffic (1 instance, 2 at peak). Why is this cheaper than running 2 instances all the time?**

On-Demand EC2 is billed per hour of use. With daily spike traffic only one instance runs most of the time. The second instance runs only during the 8.5-hour peak on weekdays (about 8.5 × 5 × 4.35 ≈ 185 hours per month instead of 730). Running 2 instances all the time would pay for 1,460 instance-hours every month, including nights and weekends when the second instance is not needed.

**4. Why is it useful to estimate the cost of an architecture before deploying it?**

- I know the monthly and yearly cost before spending money, so I can check that it fits the budget.
- I can compare options (Multi-AZ vs Single-AZ, instance sizes, On-Demand vs Reserved or Savings Plans, regions) and see which part of the design costs the most.
- I can balance cost against availability and performance before I commit, instead of finding a surprise on the bill.
- The shared estimate link and the CSV export give the team and managers a clear record for planning and approval.

## AI note (optional)

An AI tool said that Multi-AZ roughly doubles the RDS cost compared with Single-AZ. I checked this in the AWS Pricing Calculator by switching the deployment option to Single-AZ without saving the estimate.
