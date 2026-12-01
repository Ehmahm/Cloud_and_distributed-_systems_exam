# National Immunisation Data Hub (NIDH) Pipeline

**Student:** Emmanuel Magomu (M24B38/011)
**Course:** DSC3219 Cloud and Distributed Systems

## Overview
This repository contains a fully functional, containerized data pipeline for the National Immunisation Data Hub. It ingests synthetic vaccination records and sensor data, buffers them using AWS SQS, processes them, and stores them in an AWS DynamoDB database. It uses **Floci** to emulate AWS services locally.

## Prerequisites
Before running this project, ensure you have:
1. **Docker Desktop** installed and running.
2. **Python 3.9+** installed (to run the data generator).
3. **AWS CLI** installed (to provision the SQS queue and DynamoDB table).


## Demonstration Video
Due to GitHub file size limits, the 5-minute demonstration video can be viewed here: 
**https://drive.google.com/file/d/19KCWar4-gOTp15o95TtIsFVyGKCwpkDT/view?usp=sharing**

## Single Start Command
To build and start the entire pipeline (API, Processor, and Floci emulator), run this single command in the root directory:

```bash
docker compose up -d --build