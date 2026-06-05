# CI/CD Pipeline with Docker and GitHub Actions

Automated pipeline that runs tests, builds a Docker image, and pushes to AWS ECR on every push to main.

## Pipeline Flow
push to main -> GitHub Actions -> pytest -> Docker build -> Push to AWS ECR

## Stack
- Python 3.12 + Flask + Gunicorn
- Docker
- GitHub Actions
- AWS ECR
- AWS DynamoDB

## AAuthor

Arpit Sehrawat — @TechnoDream956

Bennett University

AI • Cloud • Backend • Full-Stack Development

