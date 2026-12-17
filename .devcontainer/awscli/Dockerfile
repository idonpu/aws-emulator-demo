FROM public.ecr.aws/amazonlinux/amazonlinux:2023
RUN dnf install -y awscli-2 shadow-utils less tar gzip git python3-pip socat \
    && pip3 install --no-cache-dir boto3 \
    && dnf clean all \
    && useradd -m -u 1000 -s /bin/bash developer
USER developer