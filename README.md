# VoiceDesk: AI-Powered Customer Support Platform

AWS internship capstone project #2. Customers raise support tickets; the platform will also accept audio, detect sentiment and send automated replies.

## Progress

| Day | Work | Status |
|---|---|---|
| 1 | VPC, subnets, internet gateway, route tables, security groups | Done |
| 2 | RDS MySQL, NAT gateway, ticket app on EC2 | Done |
| 3 | EFS, Application Load Balancer, Auto Scaling | Done |
| Next | S3, Lambda, Transcribe, Comprehend, Polly | Pending |
| Next | SNS, CloudWatch alarms, final testing | Pending |

## Architecture (built so far)

Region: Mumbai (`ap-south-1`)

```
User -> Application Load Balancer (public subnets)
     -> EC2 Auto Scaling group (private app subnets) -> EFS
     -> RDS MySQL (private DB subnets)
```

| Subnet | Zone | CIDR |
|---|---|---|
| public-a / public-b | 1a / 1b | 10.0.1.0/24, 10.0.2.0/24 |
| app-a / app-b | 1a / 1b | 10.0.11.0/24, 10.0.12.0/24 |
| db-a / db-b | 1a / 1b | 10.0.21.0/24, 10.0.22.0/24 |

VPC CIDR: `10.0.0.0/16`

### Security groups

| Group | Allows | From |
|---|---|---|
| alb-sg | HTTP 80 | Internet |
| app-sg | HTTP 80 | alb-sg |
| db-sg | MySQL 3306 | app-sg |
| efs-sg | NFS 2049 | app-sg |

## How the parts communicate

1. The browser sends an HTTP request to the load balancer.
2. The load balancer forwards it to a healthy EC2 server (health check: `/health`).
3. The app reads the database address and password from Systems Manager Parameter Store, using its IAM role.
4. The app saves and reads tickets in RDS over an encrypted connection.
5. Private servers reach the internet for downloads through the NAT gateway.

## Why these choices

- **Private subnets:** app servers and the database have no public IP.
- **Two zones:** the app tier keeps running if one zone fails.
- **Auto Scaling:** 2 to 3 servers, scaling on average CPU (target 50%).
- **Session Manager:** server access without SSH keys or an open port 22.
- **EFS:** tested by writing a file on one server and reading it on the other.

## Current limitations

- RDS runs in a single zone to save credits.
- There is one NAT gateway, in `public-a`.
- The site uses HTTP, not HTTPS.

## Screenshots

### Network
![VPC resource map](screenshots/day-1%20vpc-resource-map.png)
![Security groups](screenshots/day1-security-groups.png)

### Database and app
![Ticket saved in RDS](screenshots/day2-ticket-saved-in-rds.png)

### Load balancing and storage
![Healthy targets](screenshots/day3-healthy-targets.png)
![VoiceDesk live](screenshots/day-3-voicedesk-live.png)
![EFS shared](screenshots/day3-efs-shared.png)
