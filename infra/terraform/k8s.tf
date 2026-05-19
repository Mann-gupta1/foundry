resource "aws_eks_cluster" "foundry" {
  name     = "${var.project}-eks"
  role_arn = aws_iam_role.eks.arn
  version  = "1.29"

  vpc_config {
    subnet_ids = [aws_subnet.public.id]
  }
}

resource "aws_iam_role" "eks" {
  name = "${var.project}-eks-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = { Service = "eks.amazonaws.com" }
    }]
  })
}

resource "aws_eks_node_group" "gpu" {
  cluster_name    = aws_eks_cluster.foundry.name
  node_group_name = "gpu-pool"
  node_role_arn   = aws_iam_role.eks.arn
  subnet_ids      = [aws_subnet.public.id]
  instance_types  = ["g5.xlarge"]
  scaling_config {
    desired_size = 1
    max_size     = 2
    min_size     = 0
  }
}
