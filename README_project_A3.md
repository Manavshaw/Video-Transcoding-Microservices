# Cloud Video Transcoder Microservices Platform

This project is the next stage of the same cloud computing coursework. It builds on the earlier video transcoder API and redesigns the solution as a larger cloud system with multiple services, background processing, queue-based communication, and automatic scaling.

The focus in this version was not only to make the application work, but to make it scale better and behave more like a distributed cloud platform.

## Project task

The assignment required the application to evolve from a single service into a microservices-based system. It had to support service separation, load distribution, auto scaling, and stronger fault handling.

In this project, I extended the previous solution by adding:

- separate services for API, worker, and analytics
- queue-based processing with Amazon SQS
- a dead letter queue for failed jobs
- AWS Lambda for event-driven orchestration
- ECS-based deployment for container orchestration
- Application Load Balancer for traffic distribution
- HTTPS with ACM and Route 53
- auto scaling for worker services

## What I implemented

I split the application into multiple services with clear responsibilities.

### API service
The API service handles incoming client requests. It is responsible for authentication, uploads, downloads, and the user-facing parts of the system.

### Worker service
The worker service handles transcoding jobs in the background. This service is separate from the API so CPU-heavy processing does not block user requests.

### Analytics service
The analytics service is used for reporting and read-only functionality.

### Lambda trigger
A Lambda function reacts to new uploads and sends messages into the processing flow.

This separation made the system easier to scale and easier to reason about.

## System flow

A typical processing flow looks like this:

1. A user uploads a video through the API.
2. The file is stored in S3.
3. A Lambda function reacts to the upload event.
4. The Lambda function places a job on SQS.
5. A worker service reads the message and processes the video.
6. The output is stored back in S3.
7. Metadata and service state are updated for later access.

## Architecture features

### Microservices
The application is split into separate services instead of running everything in one process. This improves maintainability and makes it possible to scale parts of the system independently.

### Load distribution
Traffic to the API is distributed through an Application Load Balancer. Background jobs are distributed through SQS, where each job is handled by one worker.

### Auto scaling
The worker service can scale based on load. This is important because transcoding is CPU-heavy and demand can change quickly.

### Dead letter queue
Failed jobs are moved to a dead letter queue after repeated processing attempts. This stops broken messages from blocking the main queue and makes failures easier to inspect.

### HTTPS
The deployed system uses HTTPS with an ACM certificate and Route 53 DNS configuration.

## AWS services used

- **Amazon ECS (Fargate)** for running containerised services
- **Amazon S3** for storing uploaded and processed videos
- **Amazon SQS** for background job messaging
- **Dead Letter Queue** for failed message handling
- **AWS Lambda** for event-driven job triggering
- **Application Load Balancer** for distributing incoming traffic
- **Amazon CloudWatch** for metrics and scaling visibility
- **AWS Certificate Manager** for HTTPS certificates
- **Amazon Route 53** for DNS

## Project structure

```text
video-transcoder-api-A3/
├── app.py
├── analytics_service.py
├── cache.py
├── db.py
├── Dockerfile
├── Dockerfile-api
├── Dockerfile-analytics
├── Dockerfile-worker
├── lambda_trigger.py
├── processing.py
├── requirements.txt
├── roles.py
├── security.py
├── utils.py
├── worker_service.py
└── routes/
    ├── admin.py
    ├── auth.py
    ├── download.py
    ├── transcode.py
    ├── upload.py
    └── video_routes.py
```

## Main components

- `app.py` contains the main API application.
- `worker_service.py` handles background transcoding jobs.
- `analytics_service.py` provides analytics-related functionality.
- `lambda_trigger.py` reacts to upload events and pushes work to the queue.
- `processing.py` contains the core video processing logic.
- `db.py`, `security.py`, `roles.py`, and `utils.py` support shared backend logic.
- the `routes/` folder contains the API endpoints.
- the separate Dockerfiles support service-specific container builds.

## Why this version is different

Compared with the earlier project, this version is built around separation of concerns and cloud orchestration.

The main improvements are:

- the transcoding work is no longer tied to the API process
- services can scale separately
- failures are handled more safely
- the platform is better suited for higher load
- deployment is closer to a real cloud architecture

## Technical focus

This project gave me practical experience with:

- microservices design
- ECS and Fargate deployment
- asynchronous message-based workflows
- Lambda event handling
- load balancing in AWS
- queue-driven worker scaling
- dead letter queue design
- distributed cloud application structure

## Repository description

Distributed video transcoder built with FastAPI, Docker, ECS, SQS, Lambda, and AWS load balancing. Includes separate API, worker, and analytics services with auto scaling and fault handling.

## Notes

This repository represents the third stage of the coursework. It builds directly on the earlier cloud services project and adds a more complete cloud architecture with multiple services and automated processing.
