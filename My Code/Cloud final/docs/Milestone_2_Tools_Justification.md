2.1 Stack Summary Table

Ingestion & Gateway: Python FastAPI - 
Lightweight, high performance, easy to implement idempotency keys.

Messaging / Stream: AWS SQS via Floci - 
Fully managed, separates vaccine and sensor streams, handles retries automatically.

Processing: Python Custom Worker -
Easy to write validation, deduplication, and routing logic.

Operational Database: AWS DynamoDB via Floci -
Serverless, multi-AZ replication built-in, handles high write throughput.

Analytical Store: S3 Data Lake via Floci - 
Cheap, durable storage for long-term historical data.

Cache: Redis -
In-memory speed for dashboard reads.

Coordination: AWS Load Balancer - 
Distributes traffic across Availability Zones.

Orchestration: Docker Compose - 
Fulfills the exam requirement for a single start command environment.

Monitoring: CloudWatch (via Floci) - 
Tracks queue depth, API latency and triggers alarms.

Security: IAM & TLS - 
Role-based access control, encryption in transit.

CI/CD: GitHub Actions - 
Automated testing and deployment.

Hosting: Local Docker / Floci - 
Simulates AWS locally without paying for real cloud services.


2.2 Critical Decision Comparisons

1.Operational Datastore (DynamoDB vs PostgreSQL)

Consistency: DynamoDB offers tunable consistency while PostgreSQL offers strong ACID compliance.

Throughput: DynamoDB scales horizontally infinitely via partitions while  PostgreSQL scales vertically and requires manual sharding.

Operational Burden: DynamoDB is fully managed hence no servers to patch while  PostgreSQL requires managing replicas, vacuuming, and failover scripts.

Licensing: DynamoDB is proprietary AWS while  PostgreSQL is open-source.

Skills: Both are standard but DynamoDB requires NoSQL data modeling.

Cost: DynamoDB on-demand can be expensive at scale but cheap at our low baseline while  PostgreSQL requires paying for EC2 instances 24/7.

Conclusion: DynamoDB wins because it solves the unplanned downtime failure (multi-AZ by default) and handles the 815 rec/sec campaign burst without manual sharding.



2.Message Queue (AWS SQS vs RabbitMQ)

Consistency: SQS provides at-least-once delivery while RabbitMQ can provide exactly-once but with higher complexity.

Throughput: SQS scales automatically to thousands of messages per second while  RabbitMQ can bottleneck if not clustered correctly.

Operational Burden: SQS is managed (zero maintenance) while RabbitMQ requires managing Erlang clusters and quorum queues.

Licensing: SQS is proprietary while RabbitMQ is open-source.

Skills: Both have Python SDKs, but SQS is native to the AWS ecosystem we are simulating with Floci.

Cost: SQS is extremely cheap while RabbitMQ requires server costs.


Conclusion: SQS wins because it has a native Dead Letter Queue (DLQ) for poison messages and separates the vax and sensor streams easily.




2.3 Traceability Matrix

Sensor traffic blocking vaccination records.
How the Tool solves it: AWS SQS uses two separate queues. If the sensor queue fills up, the vaccine queue is unaffected.

Unplanned downtime and disk space failure.
How the Tool solves it: DynamoDB handles storage scaling automatically and replicates data across 3 Availability Zones without manual disk management.

Duplicate data (retried uploads).
How the Tool solves it: FastAPI Ingestion API enforces the UUID (record_id) and DynamoDB uses conditional writes to reject duplicates.

Retry storms during peak sync hours.
How the Tool solves it: SQS handles message buffering, and the Python Processor uses exponential backoff with jitter when reading from the queue.

Heavy read queries freezing the database.
How the Tool solves it: Redis Cache stores pre-aggregated dashboard summaries, keeping read traffic away from DynamoDB writes.

Split-brain network partitions.
How the Tool solves it: AWS Load Balancer routes traffic only to healthy nodes, and DynamoDB uses majority quorum to prevent split-brain writes.


2.4 Monthly Cost Model 
Budget Ceiling: $8,000 per month.

EC2 Instances (FastAPI & Processors):
- 3 API servers (t3.medium) = $90
- 3 Processor servers (c5.xlarge) = $360
Total Compute: $450

Database (DynamoDB):
- 500,000 writes/day + 4.6M sensor writes/day = ~5.1M writes/day.
- On-Demand pricing: ~$1.25 per million writes = ~$6.40/day.
- Storage: 1.15 TB = ~$287/month.
Total DynamoDB: ~$480

Messaging (SQS):
- 5.1M messages/day = ~153M messages/month.
- $0.40 per million messages = ~$61/month.
Total SQS: $61

Cache (ElastiCache Redis):
- 1 cluster (cache.m5.large) = $125/month.
Total Cache: $125

Storage (S3 Data Lake):
- 500 GB/month added at $0.023/GB = ~$12/month.
Total S3: $12

Monitoring (CloudWatch):
- Logs and metrics = ~$50/month.
Total Monitoring: $50

TOTAL ESTIMATED MONTHLY COST: $1,178

Justification: The total cost of $1,178 is well below the $8,000 per month ceiling. The architecture uses serverless and managed services to ensure we only pay for what we use, avoiding idle server costs.


2.5 Data Protection and Privacy Note

Data Hosting:
Data must be hosted in a region that complies with Uganda's Data Protection and Privacy Act (2019). For this design, we assume hosting in an AWS Africa (Cape Town) region for lower latency and legal compliance. All patient data is synthetic in the prototype.

Encryption:
Data is encrypted in transit using TLS 1.2+ between the tablets, API, and SQS. Data at rest is encrypted using AWS Key Management Service for DynamoDB and S3.

Role-Based Access Control (RBAC):
We enforce at least two roles:
1. District Officer: Can only view dashboards and data for their specific district_id.
2. National Analyst: Can view aggregated data across all 150 districts.

Audit Trail:
All API read requests are logged to CloudWatch. The logs capture the timestamp, user_id, role, and the district_id requested, ensuring a basic audit trail is maintained for sensitive health records.