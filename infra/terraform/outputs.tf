output "vpc_id" {
  value = aws_vpc.main.id
}

output "s3_bucket" {
  value = aws_s3_bucket.datasets.bucket
}

output "ecr_repository_url" {
  value = aws_ecr_repository.foundry.repository_url
}

output "eks_cluster_endpoint" {
  value = aws_eks_cluster.foundry.endpoint
}

output "gpu_instance_id" {
  value = aws_instance.gpu_training.id
}
