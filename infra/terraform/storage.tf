resource "aws_s3_bucket" "datasets" {
  bucket = "${var.project}-datasets-${random_id.bucket.hex}"
}

resource "random_id" "bucket" {
  byte_length = 4
}

resource "aws_ecr_repository" "foundry" {
  name                 = var.project
  image_tag_mutability = "MUTABLE"
}
