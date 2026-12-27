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
TRAEFIK_IMAGE="docker.io/traefik:v3.8.3@sha256:1b619d8d1a5b81c0669c88bb131d09e8fbf578f5105e6d4bc516121ef7db0a09"
# The released module references the hardened runtime (runtime/Containerfile: this
# image plus the Alpine security updates) that CI publishes; CI passes its digest
# reference as RUNTIME_IMAGE. A local build must say which runtime it wants:
#   RUNTIME_IMAGE=ghcr.io/...@sha256:<digest>   the published hardened runtime (e.g. from runtime-cache / a release)
#   LOCAL_UPSTREAM_RUNTIME=1                    the unpatched upstream image; marked as such in the label
# Anything else stops here, so a local image never silently differs from a released one.
runtime_marker=""
if [[ -n "${RUNTIME_IMAGE:-}" ]]; then
    [[ "${RUNTIME_IMAGE}" =~ ^[a-z0-9./_-]+@sha256:[0-9a-f]{64}$ ]] || { echo "RUNTIME_IMAGE must be a digest reference, got '${RUNTIME_IMAGE}'" >&2; exit 2; }
elif [[ "${LOCAL_UPSTREAM_RUNTIME:-}" == 1 ]]; then
    RUNTIME_IMAGE="${TRAEFIK_IMAGE%%:*}@${TRAEFIK_IMAGE##*@}"
    runtime_marker="local-upstream-runtime"
    echo "WARNING: building with the unpatched upstream runtime ${RUNTIME_IMAGE}; this is not the released hardened runtime." >&2
else
    echo "Set RUNTIME_IMAGE to the published hardened runtime digest reference, or LOCAL_UPSTREAM_RUNTIME=1 for an explicitly unpatched local build." >&2
    exit 2
fi
buildah config --entrypoint=/ \
    --label="org.nethserver.images=${RUNTIME_IMAGE}" \
    --label="org.nethserver.flags=core_module" \
    --label="org.opencontainers.image.source=https://github.com/Platypuschan/ns8-traefik-reworked" \
    --label="org.nethserver.min-core=3.17.0-0" \
    ${runtime_marker:+--label="org.nethserver.ns8.build-runtime=${runtime_marker}"} \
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
