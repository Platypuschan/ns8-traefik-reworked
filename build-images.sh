#!/bin/bash

set -e
images=()
repobase="${REPOBASE:-ghcr.io/platypuschan}"

reponame="traefik-reworked"
container=$(buildah from scratch)

buildah add "${container}" imageroot /imageroot
buildah add "${container}" ui /ui
# Traefik runtime: tag and OCI index digest (all supported platforms) are kept
# in sync by Renovate. The module label references the digest only.
TRAEFIK_IMAGE="docker.io/traefik:v3.8.0@sha256:00c9734983e74ae35a1fc18eaee9e9da13f3dde95c4e45b3b8c3b60e0dbd2d17"
buildah config --entrypoint=/ \
    --label="org.nethserver.images=${TRAEFIK_IMAGE%%:*}@${TRAEFIK_IMAGE##*@}" \
    --label="org.nethserver.flags=core_module" \
    --label="org.opencontainers.image.source=https://github.com/Platypuschan/ns8-traefik-reworked" \
    --label="org.nethserver.min-core=3.17.0-0" \
    "${container}"
buildah commit "${container}" "${repobase}/${reponame}"
images+=("${repobase}/${reponame}")

#
# Setup CI when pushing to Github. 
# Warning! docker::// protocol expects lowercase letters (,,)
#
if [[ -n "${GITHUB_OUTPUT}" ]]; then
    # Set output value for Github Actions
    printf "images=%s\n" "${images[*],,}" >> "${GITHUB_OUTPUT}"
    printf " - %s:${IMAGETAG:-latest}\n" "${images[@],,}" >> $GITHUB_STEP_SUMMARY
else
    # Just print info for manual push
    printf "Publish the images with:\n\n"
    for image in "${images[@],,}"; do printf "  buildah push %s docker://%s:%s\n" "${image}" "${image}" "${IMAGETAG:-latest}" ; done
    printf "\n"
fi
