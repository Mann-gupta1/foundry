"""Pulumi equivalent of the Terraform stack (coded, not applied).

Run:
    pip install pulumi pulumi-aws
    pulumi stack init foundry-dev
    pulumi preview
"""

from __future__ import annotations

import pulumi
import pulumi_aws as aws

config = pulumi.Config()
region = config.get("region") or "us-east-1"
project = config.get("project") or "foundry"
use_spot = config.get_bool("use_spot")
instance_type = config.get("instance_type") or "g5.xlarge"

vpc = aws.ec2.Vpc(
    f"{project}-vpc",
    cidr_block="10.0.0.0/16",
    enable_dns_hostnames=True,
    enable_dns_support=True,
    tags={"Name": f"{project}-vpc", "project": project},
)

subnet = aws.ec2.Subnet(
    f"{project}-public",
    vpc_id=vpc.id,
    cidr_block="10.0.1.0/24",
    map_public_ip_on_launch=True,
    availability_zone=f"{region}a",
)

gpu_sg = aws.ec2.SecurityGroup(
    f"{project}-gpu-sg",
    vpc_id=vpc.id,
    description="GPU training and inference",
    ingress=[
        {"protocol": "tcp", "from_port": 22, "to_port": 22, "cidr_blocks": ["0.0.0.0/0"]},
    ],
    egress=[
        {"protocol": "-1", "from_port": 0, "to_port": 0, "cidr_blocks": ["0.0.0.0/0"]},
    ],
)

datasets_bucket = aws.s3.Bucket(f"{project}-datasets")
ecr = aws.ecr.Repository(project, image_tag_mutability="MUTABLE")

gpu_instance = aws.ec2.Instance(
    f"{project}-gpu",
    instance_type=instance_type,
    subnet_id=subnet.id,
    vpc_security_group_ids=[gpu_sg.id],
    ami="ami-0c55b159cbfafe1f0",
    instance_market_options=(
        {"market_type": "spot"} if use_spot else {"market_type": "on-demand"}
    ),
    tags={"Name": f"{project}-gpu", "project": project},
)

pulumi.export("vpc_id", vpc.id)
pulumi.export("s3_bucket", datasets_bucket.bucket)
pulumi.export("ecr_repository_url", ecr.repository_url)
pulumi.export("gpu_instance_id", gpu_instance.id)
