variable "aws_region_override" {
  description = "Optional override for aws_region declared in main.tf"
  type        = string
  default     = ""
}

variable "spot_price_limit" {
  description = "Maximum price per hour for spot GPU instances (USD)"
  type        = number
  default     = 1.50
}

variable "node_pool_min_size" {
  description = "Minimum GPU nodes in the EKS node group"
  type        = number
  default     = 0
}

variable "node_pool_max_size" {
  description = "Maximum GPU nodes in the EKS node group"
  type        = number
  default     = 4
}

variable "enable_mig" {
  description = "Enable Multi-Instance GPU partitioning on A100/H100"
  type        = bool
  default     = false
}

variable "kubernetes_version" {
  description = "EKS Kubernetes version"
  type        = string
  default     = "1.29"
}

variable "tags" {
  description = "Common tags applied to every resource"
  type        = map(string)
  default = {
    project = "foundry"
    managed = "terraform"
  }
}
