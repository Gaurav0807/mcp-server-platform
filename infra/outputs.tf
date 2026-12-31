output "state_bucket" {
  value = aws_s3_bucket.state.bucket
}

output "repository_url" {
  value = aws_ecr_repository.server.repository_url
}