# Cloud Lab 9 Submission — Amazon ECS

- **Student name:** MENG LEANGEI
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5789707=MENG_LEANGEI_2
- **Build environment used:** EC2 instance
- **Date completed:** 2026-12-26

---

## 1. Image in ECR

![ECR repository with the latest image](images/01-ecr-image.png)

The private repository `ecs-container-repo` in `us-east-1` holds the image tagged `latest` (52.72 MB), pushed on 26 December 2026.

## 2. Target group health

![Two healthy targets](images/02-target-health.png)

`ecs-target-group` uses target type **IP** on HTTP port 5000 and is attached to `ecs-demo-alb`. Both targets are **Healthy**: `172.31.82.76` in `us-east-1a` and `172.31.25.170` in `us-east-1b`.

## 3. ECS service

![ecs-demo-service with 2 running tasks](images/03-ecs-service.png)

The cluster `ecs-demo-cluster` is **Active**. The service `ecs-demo-service` is a Replica service on Fargate with **2/2 tasks running**.

## 4. Load balancer

![ecs-demo-alb details](images/04-load-balancer.png)

`ecs-demo-alb` is an internet-facing Application Load Balancer, **Active**, in two subnets (`us-east-1a` and `us-east-1b`).
DNS name: `ecs-demo-alb-230239220.us-east-1.elb.amazonaws.com`

## 5–6. Application in two Availability Zones

![Zone us-east-1a](images/05-app-zone-a.png)

![Zone us-east-1b](images/06-app-zone-b.png)

When I open the load balancer's DNS name and refresh, the ALB sends requests to the tasks in both `us-east-1a` and `us-east-1b`.

Note: both of my screenshots happened to capture the task in `us-east-1b`, and I had already cleaned up the resources before I noticed. The target group screenshot in section 2 shows that the service did run one healthy task in each zone (`172.31.82.76` in `us-east-1a` and `172.31.25.170` in `us-east-1b`).

## Application files

- [app/app.py](app/app.py)
- [app/Dockerfile](app/Dockerfile)

---

## Questions

**1. Put these in the order they happen and say what each does: `docker push`, `docker build`, `docker login`, `docker tag`.**

1. `docker build`: builds an image from the `Dockerfile` and the app files, for example `docker build -t ecs-container-repo .`
2. `docker tag`: gives the local image a second name that points to the ECR repository URI, for example `<account>.dkr.ecr.us-east-1.amazonaws.com/ecs-container-repo:latest`, so Docker knows where to push it.
3. `docker login`: logs Docker in to the ECR registry with a temporary password from `aws ecr get-login-password`.
4. `docker push`: uploads the tagged image to the ECR repository.

(`docker login` can also be run first. It only has to happen before `docker push`.)

**2. What is the difference between the ECR repository, the ECS task definition, a task and the ECS service?**

- **ECR repository:** a private registry that stores the container image (`ecs-container-repo:latest`).
- **Task definition:** a blueprint (JSON) that says how to run the container: which image, CPU and memory, port mappings (5000), launch type (Fargate), network mode and IAM roles.
- **Task:** one running copy of a task definition, i.e. the actual container running on Fargate with its own private IP.
- **Service:** keeps the desired number of tasks (2) running all the time, replaces tasks that stop, spreads them over subnets and AZs, and registers them in the load balancer's target group.

**3. `ecs-task-sg` allows port 5000 only from `alb-sg`. What would happen if you opened `http://<task-public-IP>:5000` directly in your browser? Why is this rule safer than allowing port 5000 from anywhere?**

The request would time out. My browser's traffic does not come from `alb-sg`, so the security group drops it and the page never loads. The rule is safer because the only way to reach the app is through the load balancer. Nobody can skip the ALB and attack a container directly, and the tasks keep the ALB's health checks, traffic spreading and any future HTTPS or WAF rules. Only port 80 on the ALB is open to the Internet.

**4. Why must the target group use the target type IP addresses for Fargate tasks?**

Fargate tasks use the `awsvpc` network mode. Each task gets its own elastic network interface and private IP address, and there is no EC2 instance that I manage. The target type **Instance** registers EC2 instance IDs, which Fargate tasks don't have. The ALB must send traffic straight to each task's IP on port 5000, so the target type has to be **IP addresses**.

**5. Stop one of the two tasks in the console (optional). What does the service do, and why?**

The service notices that only 1 task is running while the desired count is 2. It starts a new task automatically, and the new task registers in the target group and becomes healthy. Meanwhile the ALB sends all traffic to the remaining healthy task, so the site stays up. This happens because the ECS service scheduler always keeps the running count equal to the desired count (self-healing).

## Problems and how I solved them (optional)

## AI note (optional)

## Clean up

- [x] ECS service and cluster deleted.
- [x] Load balancer and target group deleted.
- [x] Cloud9 environment (or EC2 build instance) deleted.
- [x] ECR repository deleted.
- [x] Security groups `ecs-task-sg` and `alb-sg` deleted.
