1.1 Data Model

Table: Vaccinations
Partition Key: facility_id (Spreads the load. If we used district_id, one big district would cause a hot partition).
Sort Key: record_id (UUID v4. Used for idempotency/deduplication).
Attributes: child_id, district_id, vaccine_code, dose_no, administered_at (server time), device_ts (tablet time), payload.
Index (GSI): district_id + administered_at (Allows dashboards to query by district quickly).

Table: Sensor Readings
Partition Key: sensor_id
Sort Key: ts
Attributes: facility_id, temp_c. 
Note: Kept in a separate table so the 53 readings/sec don't slow down vaccination writes.

---

1.2 Capacity Estimate (k=20)

Why k=20: My laptop has 8GB RAM (below the 16GB standard). k=20 prevents Docker from crashing. 

National Load (Calculated)
- Vaccinations: 500,000 / 86,400 sec = 6 rec/sec (6 KB/sec)
- Sensors: 4,608,000 / 86,400 sec = 53 rec/sec (6.3 KB/sec)
- Campaign Peak: 815 rec/sec (for 15 mins)

Test Load at k=20 (Calculated)
- Vax baseline: 611 / 20 = 30.5 rec/sec
- Vax peak: 815 / 20 = 40.7 rec/sec
- Sensors: 53 / 20 = 2.65 rec/sec
- E1 Test Volume: 30.5 rec/sec * 600 sec = 18,300 records (18.3 MB)

Storage (Calculated)
- Daily: 500 MB (vax) + 552 MB (sensors) = ~1 GB/day
- Yearly: 383 GB. With 3x replication = 1.15 TB/year. 
- Disk IOPS at test scale: ~33 writes/sec.

---

1.5 Failure-Scenario Table

1. Unplanned Downtime
- Detect: CloudWatch alarms on DB storage; health checks fail.
- Tolerate: Multi-AZ replication means AZ-B takes over instantly.
- Recover: Automated failover to replica; rolling/blue-green deployments.
- Verify: RPO=0 check; system comes back online in < 30 mins (RTO).

2. Network & Clock Faults
- Detect: Heartbeat timeouts; network partition detected by load balancer.
- Tolerate: Leader election (quorum) ensures only one side accepts writes; server overrides device_ts with administered_at.
- Recover: Node reconnects, syncs data, and catches up on missed messages.
- Verify: Logs show no conflicting records; timestamps are monotonic.

3. System Overload
- Detect: Queue depth spikes; latency p95 > 500ms; CPU > 80%.
- Tolerate: Separate queues for Vax/Sensors; backpressure; exponential backoff + jitter on clients; autoscaling.
- Recover: Load shedding drops sensor data if necessary to protect vax data.
- Verify: Dashboard shows queue drains, latency returns to normal.

4. Duplicates & Hotspots
- Detect: DynamoDB throttling alarms; duplicate record_id found in dedup check.
- Tolerate: Idempotency keys reject duplicates; composite partition key (facility_id) spreads writes.
- Recover: Client retries safely without creating duplicate rows.
- Verify: Database query verifies 0 duplicate record_ids.

5. Read/Write Interference
- Detect: API write latency spikes while read queries run.
- Tolerate: Read replicas (GSI) isolate dashboard queries from write path; Redis cache serves summary data.
- Recover: Read traffic routed away from primary DB nodes.
- Verify: Write latency p95 stays < 500ms during dashboard surge.


1.6 Acknowledgement Point and Disaster Recovery Summary

Acknowledgement Point:
A record is acknowledged only after the Ingestion API durably writes the batch to the SQS Queue. 
Why: If the API acknowledged before the queue, a crash would lose the record (violating RPO=0). Once in the replicated queue, it is safe even if the API server dies.

Disaster Recovery (DR) Summary:
- Single Zone Failure: RPO = 0 (No data loss), RTO < 30 minutes (handled by Multi-AZ auto-failover).
- Region Failure: RPO < 5 minutes, RTO < 4 hours (handled by DynamoDB Global Tables replicating to the DR region).

---

1.7 Written Justification (Supporting Evidence)

Availability Calculation:
- Target is 99.95% for ingestion (approx. 4.38 hours downtime per year).
- We deploy the Ingestion API across 3 Availability Zones (AZs) behind a load balancer. If one AZ fails, the other two handle the traffic.
- Calculated availability: If each AZ has 99.9% uptime, running them in parallel gives us 1 - (0.1^3) = 99.9999% availability. This easily meets the 99.95% target.

CAP and Consistency Model:
- We use DynamoDB with leader-based replication. 
- We choose AP (Availability and Partition Tolerance) during network partitions. Writes are accepted by the majority quorum to prevent split-brain.
- For the deduplication table, we use strong consistency to guarantee we catch duplicates. For dashboard reads, we use eventual consistency to keep the system fast.

Delivery Semantics and Idempotency:
- The pipeline uses at-least-once delivery. 
- Because SQS guarantees delivery but can occasionally duplicate messages, the Processor enforces exactly-once processing using the record_id (UUID) as an idempotency key. 
- Before writing to the database, it checks a Deduplication table. If the record_id exists, it is dropped. This guarantees zero logical duplicates.

Clock Synchronization:
- Tablets often have clock drift. 
- To fix this, the API server ignores the device_ts and generates a server-side administered_at timestamp. We use logical timestamps (Lamport clocks) when resolving concurrent edits for the same child.

Backpressure and System Overload:
- To prevent the retry storm that killed the previous pilot, clients use exponential backoff with jitter.
- If the queues get too deep, the system applies backpressure by throttling API requests, and the autoscaler spins up more Processor nodes to drain the queue.