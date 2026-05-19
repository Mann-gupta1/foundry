variable "instance_type" {
  default = "g5.xlarge"
}

variable "use_spot" {
  default = true
}

resource "aws_instance" "gpu_training" {
  ami                    = "ami-0c55b159cbfafe1f0" # placeholder — replace per region
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.gpu.id]
  instance_market_options {
    market_type = var.use_spot ? "spot" : "on-demand"
  }
  tags = { Name = "${var.project}-gpu" }
}
