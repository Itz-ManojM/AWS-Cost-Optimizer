# AWS Cloud Cost Optimization System

![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Boto3](https://img.shields.io/badge/AWS-Boto3-232F3E?style=for-the-badge&logo=amazonaws&logoColor=white)
![EventBridge](https://img.shields.io/badge/AWS-EventBridge-FF9900?style=for-the-badge&logo=amazonaws&logoColor=white)
![CloudWatch](https://img.shields.io/badge/AWS-CloudWatch-FF4F8B?style=for-the-badge&logo=amazonaws&logoColor=white)

A serverless AWS automation solution designed to inspect AWS storage resources, detect unattached EBS volumes, and automatically clean up stale Amazon EBS snapshots to reduce unnecessary cloud costs.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Architecture](#architecture)
- [Technologies Used](#technologies-used)
- [Features Implemented](#features-implemented)
- [Step-by-Step Implementation Guide & Proof of Work](#step-by-step-implementation-guide--proof-of-work)
  - [1. Launch EC2 Instance](#1-launch-ec2-instance)
  - [2. Create EBS Snapshot](#2-create-ebs-snapshot)
  - [3. Create AWS Lambda Function](#3-create-aws-lambda-function)
  - [4. Deploy Automation Code](#4-deploy-automation-code)
  - [5. Configure IAM Execution Role & Policies](#5-configure-iam-execution-role--policies)
  - [6. Test Lambda Execution & Verification](#6-test-lambda-execution--verification)
  - [7. EventBridge Schedule Setup](#7-eventbridge-schedule-setup)
- [Lambda Function Code](#lambda-function-code)
- [CloudWatch Monitoring & Logs](#cloudwatch-monitoring--logs)
- [Project Outcomes & Skills Demonstrated](#project-outcomes--skills-demonstrated)
- [Future Enhancements](#future-enhancements)
- [Repository Structure](#repository-structure)

---

## Project Overview

The **AWS Cloud Cost Optimization System** automates cloud resource hygiene using **AWS Lambda** and **Python (Boto3 SDK)**. 

Over time, cloud environments accumulate orphaned EBS snapshots and unattached EBS storage volumes from terminated EC2 instances. These resources continue to incur monthly storage charges. This project automates the detection of unused volumes and the automatic deletion of stale EBS snapshots whose parent volumes no longer exist or are unattached.

The Lambda execution is automated using **Amazon EventBridge Scheduler** and monitored through **Amazon CloudWatch Logs**.

---

## Problem Statement

AWS environments frequently accumulate unused EBS snapshots and unattached EBS volumes over time. These resources continue to incur storage costs even when they are no longer needed.

Manually identifying and cleaning up these resources can be:
- **Time-consuming**: Requires manual inspection across regions and resources.
- **Error-prone**: Human error when deciding which snapshots are safe to delete.
- **Difficult to enforce regularly**: Requires recurring operational bandwidth.

This serverless solution addresses these issues by providing a fully automated, schedule-driven storage auditing and cleanup pipeline.

---

## Architecture

```text
Amazon EventBridge Scheduler (Trigger)
                 |
                 v
            AWS Lambda (Python 3.14 + Boto3)
                 |
        +--------+--------+
        |                 |
        v                 v
Describe EBS Snapshots   Describe EBS Volumes
        |                 |
        v                 v
Delete Stale Snapshots   Detect Unattached Volumes
        |                 |
        +--------+--------+
                 |
                 v
       Amazon CloudWatch Logs
```

---

## Technologies Used

- **AWS Lambda**: Serverless compute service executing Python code.
- **Amazon EventBridge Scheduler**: Automated scheduled triggering (Cron / Rate).
- **Amazon EC2 & EBS**: Amazon Elastic Block Store snapshot and volume management.
- **Amazon CloudWatch Logs**: Centralized logging, execution monitoring, and auditing.
- **AWS IAM**: Least-privilege IAM policies and execution roles.
- **Python 3.14 & Boto3 SDK**: AWS SDK for Python to interact with EC2/EBS APIs.

---

## Features Implemented

### 1. Serverless Automation
- Built entirely on AWS Lambda without requiring any dedicated management EC2 server.
- Automatically invoked at configured intervals via EventBridge Scheduler.

### 2. Stale Snapshot Detection & Automatic Cleanup
The function checks all account-owned snapshots and automatically deletes them when:
- The associated EBS volume no longer exists (e.g., terminated with instance).
- The associated EBS volume is not attached to any running EC2 instance.
- The snapshot has no associated volume ID.

### 3. Unattached Volume Reporting
- Scans all EBS volumes across the account.
- Identifies and logs details of unattached volumes (Volume ID, Size, State, Availability Zone).
- Automatic deletion for unattached volumes is kept commented for safety.

---

## Step-by-Step Implementation Guide & Proof of Work

### 1. Launch EC2 Instance
First, an EC2 instance (`Ec2-Test`) with an attached EBS volume is created to simulate a production workload.

![Launch EC2 Instance](screenshots/launch-instance-01.png)

---

### 2. Create EBS Snapshot
An EBS snapshot (`Cloud-cost-Optimization`) is created from the instance's EBS volume to establish test storage data.

![Create EBS Snapshot](screenshots/create-snapshot-02.png)

---

### 3. Create AWS Lambda Function
A serverless AWS Lambda function named `cost-opti` is created with the **Python 3.14** runtime.

![Create Lambda Function](screenshots/create-lamda-03.png)

---

### 4. Deploy Automation Code
The Python script using **Boto3** (`lambda_function.py`) is written and deployed in the AWS Lambda Code Editor.

![Deploy Python Code](screenshots/deploy-python-code-04.png)

---

### 5. Configure IAM Execution Role & Policies
To ensure security and least privilege, custom IAM policies are created and attached to the Lambda execution role (`cost-opti-role-vkum002l`).

#### Step 5a: Access Lambda Execution Role
![Access IAM Role](screenshots/create-policy-05.png)

#### Step 5b: Create IAM Policy
Navigate to IAM -> Policies and select **Create policy**.

![Create Policy](screenshots/create-policy-06.png)

#### Step 5c: Specify EC2 Permissions
Grant essential EC2 actions: `ec2:DescribeSnapshots`, `ec2:DeleteSnapshot`, and `ec2:DescribeVolumes`.

![Policy Permissions](screenshots/policy_created-07.png)

#### Step 5d: Review and Save Policy
Save the custom policy as `cost-opti-policy` and attach it to the Lambda execution role.

![Policy Created](screenshots/policy-created-08.png)

---

### 6. Test Lambda Execution & Verification

#### Baseline Test (Active Instance & Volume Attached)
When the EC2 instance and volume exist, the Lambda function scans the snapshot and correctly keeps it intact.
- **Snapshots Found**: 1
- **Snapshots Deleted**: 0

![Baseline Lambda Test](screenshots/test-code-09.png)

#### Stale Snapshot Deletion Test (After EC2 Instance Termination)
After terminating the EC2 instance and deleting its associated volume, re-executing the Lambda function detects the stale snapshot (`snap-00a5e34106c466e02`) and automatically deletes it.
- **Snapshots Found**: 1
- **Snapshot Deleted**: `snap-00a5e34106c466e02` (Volume deleted)
- **Snapshots Deleted Count**: 1

![Stale Snapshot Deleted](screenshots/test-after-ec2-deleted-10.png)

---

### 7. EventBridge Schedule Setup

#### Step 7a: Add Lambda Trigger
Click **Add trigger** in the Lambda function overview.

![Add Trigger](screenshots/add-trigger-11.png)

#### Step 7b: Select EventBridge Source
Select **EventBridge** as the trigger source.

![Select EventBridge](screenshots/event-bridge-12.png)

#### Step 7c: Configure Schedule Rule
Create a new rule named `periodic-deletion` using EventBridge Scheduler.

![EventBridge Rule](screenshots/schedular-12.png)

#### Step 7d: Configure Schedule Window & Pattern
Set the execution schedule pattern and time window for periodic invocation.

![Schedule Pattern](screenshots/schedule-time.png)

---

## Lambda Function Code

```python
import boto3
from botocore.exceptions import ClientError

ec2 = boto3.client('ec2')

def lambda_handler(event, context):

    print("========== AWS Cloud Cost Optimization ==========")

    deleted_snapshots = 0
    unattached_volumes = 0

    # Delete Stale EBS Snapshots
    snapshots = ec2.describe_snapshots(OwnerIds=['self'])['Snapshots']

    print(f"Total Snapshots Found : {len(snapshots)}")

    for snapshot in snapshots:

        snapshot_id = snapshot['SnapshotId']
        volume_id = snapshot.get('VolumeId')

        if not volume_id:
            try:
                ec2.delete_snapshot(SnapshotId=snapshot_id)
                deleted_snapshots += 1
                print(f"Deleted Snapshot : {snapshot_id} (No Volume)")
            except ClientError as e:
                print(f"Error deleting {snapshot_id}: {e}")

            continue

        try:
            volume = ec2.describe_volumes(
                VolumeIds=[volume_id]
            )['Volumes'][0]

            if len(volume['Attachments']) == 0:
                ec2.delete_snapshot(SnapshotId=snapshot_id)
                deleted_snapshots += 1
                print(f"Deleted Snapshot : {snapshot_id} (Volume not attached)")

        except ClientError as e:

            if e.response['Error']['Code'] == 'InvalidVolume.NotFound':
                try:
                    ec2.delete_snapshot(SnapshotId=snapshot_id)
                    deleted_snapshots += 1
                    print(f"Deleted Snapshot : {snapshot_id} (Volume deleted)")
                except ClientError as delete_error:
                    print(delete_error)

    # Find Unattached EBS Volumes
    print("\n========== Unattached EBS Volumes ==========")

    volumes = ec2.describe_volumes()['Volumes']

    for volume in volumes:

        if len(volume['Attachments']) == 0:

            unattached_volumes += 1

            print("-----------------------------------")
            print(f"Volume ID : {volume['VolumeId']}")
            print(f"Size      : {volume['Size']} GB")
            print(f"State     : {volume['State']}")
            print(f"AZ        : {volume['AvailabilityZone']}")

            # Uncomment only if you want automatic deletion
            #
            # ec2.delete_volume(
            #     VolumeId=volume['VolumeId']
            # )
            #
            # print("Volume Deleted")

    # Summary
    print("\n========== Summary ==========")
    print(f"Snapshots Deleted : {deleted_snapshots}")
    print(f"Unused Volumes    : {unattached_volumes}")
    print("Execution Completed")

    return {
        "statusCode": 200,
        "body": {
            "DeletedSnapshots": deleted_snapshots,
            "UnusedVolumes": unattached_volumes
        }
    }
```

---

## CloudWatch Monitoring & Logs

Lambda logs are stored automatically in **Amazon CloudWatch Logs**.

Example log summary output:

```text
START RequestId: 47c2963b-dadd-4784-bdd4-a8263ac491df Version: $LATEST
========== AWS Cloud Cost Optimization ==========
Total Snapshots Found : 1
Deleted Snapshot : snap-00a5e34106c466e02 (Volume deleted)

========== Unattached EBS Volumes ==========

========== Summary ==========
Snapshots Deleted : 1
Unused Volumes    : 0
Execution Completed
END RequestId: 47c2963b-dadd-4784-bdd4-a8263ac491df
REPORT RequestId: 47c2963b-dadd-4784-bdd4-a8263ac491df Duration: 1008.84 ms Billed Duration: 1009 ms Memory Size: 128 MB Max Memory Used: 105 MB
```

---

## Project Outcomes & Skills Demonstrated

- **Automated Cost Reduction**: Eliminated manual effort for auditing unused cloud storage resources.
- **Serverless Architecture**: Built scalable automation without managing underlying EC2 server infrastructure.
- **AWS Boto3 SDK Expertise**: Programmatic management of EC2 volumes and EBS snapshots.
- **Least-Privilege Security**: Applied granular IAM permissions specifically for EC2 describe and snapshot deletion actions.
- **Event-Driven Automation**: Integrated EventBridge Scheduler for hands-free periodic execution.
- **Observability**: Structured CloudWatch logging for operational visibility and debugging.

---

## Future Enhancements

- **S3 Reporting**: Automatically upload daily cost optimization reports to an Amazon S3 bucket.
- **SNS Notifications**: Send email or Slack alerts via Amazon SNS when resources are deleted.
- **Estimated Savings**: Calculate and display monthly cost savings based on snapshot and volume sizes.
- **Multi-Region Support**: Iterate across all AWS regions to scan globally.
- **Automated Volume Deletion**: Implement optional safe-deletion for unattached EBS volumes after a retention grace period.

---

## Repository Structure

```text
AWS-Cost-Optimizer/
│
├── lambda_function.py         # AWS Lambda Python script (Boto3 SDK)
├── README.md                  # Detailed documentation & setup guide
└── screenshots/               # Step-by-step implementation screenshots
    ├── launch-instance-01.png
    ├── create-snapshot-02.png
    ├── create-lamda-03.png
    ├── deploy-python-code-04.png
    ├── create-policy-05.png
    ├── create-policy-06.png
    ├── policy_created-07.png
    ├── policy-created-08.png
    ├── test-code-09.png
    ├── test-after-ec2-deleted-10.png
    ├── add-trigger-11.png
    ├── event-bridge-12.png
    ├── schedular-12.png
    └── schedule-time.png
```
