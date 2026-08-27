# watopnet against a KERI 1.x stack.
#
# Upstream asks for keri from git master, which is the 2.x line. This pins the 1.x one the
# branch is written for; kericompat adapts the differences either way.
#
# The config baked in below is a placeholder with no witnesses, which is enough to start but
# not to be answered: a witness forwards a reply only for an AID it witnesses. Mount your own
# over it, see KERI-1X-STATUS.md.
#
#   docker build -f docker/Dockerfile -t watopnet:keri1x .
#   docker run -v ./my-watopnet.json:/watopnet/scripts/keri/cf/watopnet.json watopnet:keri1x
FROM python:3.14-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
      gcc git libsodium23 libsodium-dev libffi-dev curl \
    && rm -rf /var/lib/apt/lists/*

COPY . /src/watopnet
RUN pip install --no-cache-dir "keri==1.2.12" \
    && pip install --no-cache-dir --no-deps /src/watopnet

WORKDIR /watopnet
COPY docker/watopnet.json scripts/keri/cf/watopnet.json

EXPOSE 7631 7632
ENTRYPOINT ["watopnet", "start"]
CMD ["--config-dir", "scripts", "--host", "0.0.0.0", "--http", "7632", \
     "--boothost", "0.0.0.0", "--bootport", "7631"]
