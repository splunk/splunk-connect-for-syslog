# install requirements in venv
FROM python:3.15@sha256:df4a11766eb1fc814c2c6ee97f40f2b1344721187b8ba625cd4339577823c1c3 AS venv_builder

RUN pip install --require-hashes --only-binary :all: \
    ansible~=6.1.0 --no-cache-dir \
    && pip install --require-hashes --only-binary :all: \
    pywinrm>=0.4.2 --no-cache-dir \
    && pip install --require-hashes --only-binary :all: \
    ansible-lint>=6.0.0 --no-cache-dir

WORKDIR /opt
COPY ./ansible .
COPY ./charts .

RUN apt update -y \
    && apt install --only-binary :all: \
    --no-install-recommends -y build-essential parallel \
    && apt install --only-binary :all: \
    --no-install-recommends -y sshpass \
    && apt clean

ENV ANSIBLE_CONFIG /opt/ansible.cfg
ENV ANSIBLE_HOST_KEY_CHECKING False
