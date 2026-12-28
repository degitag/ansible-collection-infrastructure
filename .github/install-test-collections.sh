#!/usr/bin/env bash
# Use the official Ansible distribution for collection files only. Keep the
# controller selected by the test matrix and validate the repository constraints.
set -euo pipefail
dest="${ANSIBLE_COLLECTIONS_PATH:?}"
mkdir -p "$dest"
wheels=$(mktemp -d)
trap 'rm -rf "$wheels"' EXIT

python -m pip download --only-binary=:all: --no-deps --require-hashes -d "$wheels" -r /dev/stdin <<'EOF'
ansible==14.2.0 --hash=sha256:67f4c5c38f570ca9d87360964aaaea62f1a5eb2501e886b3dec1d67c9290618e
EOF
unzip -qo "$wheels"/ansible-14.2.0-*.whl -d "$dest" \
  'ansible_collections/ansible/posix/*' \
  'ansible_collections/community/general/*' \
  'ansible_collections/community/library_inventory_filtering_v1/*' \
  'ansible_collections/community/crypto/*' \
  'ansible_collections/community/docker/*'

ansible-galaxy collection install --offline -r requirements.yml
