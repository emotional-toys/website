#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
image="ghcr.io/foundry-rs/foundry@sha256:477ed6a2574fcec250633915433201994a92dc7476697cda02adf684d9b42092"
node="emotional-toys-anvil"
rpc_url="http://127.0.0.1:8545"
deployer="0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"

if (( EUID == 0 )); then
    echo "Run this script as your regular user for rootless Podman." >&2
    exit 1
fi

container_options=(
    --cap-drop=all --security-opt=no-new-privileges
    --user 0:0 --cpus 1 --pids-limit 128
)
forge_options=(
    --volume "$project_dir:/workspace" --workdir /workspace
    --volume emotional-toys-foundry:/forge-home --env HOME=/forge-home
    --entrypoint forge
)

command_name="${1:-}"
if (( $# > 0 )); then
    shift
fi

case "$command_name" in
    start)
        if podman container exists "$node"; then
            if [[ "$(podman inspect --format '{{.State.Running}}' "$node")" != true ]]; then
                podman start "$node"
            fi
        else
            podman run --detach "${container_options[@]}" --read-only --name "$node" \
                --publish 127.0.0.1:8545:8545 \
                --volume emotional-toys-anvil:/state --entrypoint anvil "$image" \
                --host 0.0.0.0 --port 8545 --chain-id 31337 --accounts 3 \
                --state /state/anvil.json --state-interval 10 --silent
        fi
        ;;
    stop)
        podman stop --ignore "$node"
        ;;
    status)
        podman ps --all --filter "name=^$node$"
        ;;
    deps)
        podman run --rm "${container_options[@]}" "${forge_options[@]}" "$image" \
            install OpenZeppelin/openzeppelin-contracts@c64a1edb67b6e3f4a15cca8909c9482ad33a02b0 --no-git
        ;;
    forge)
        podman run --rm "${container_options[@]}" "${forge_options[@]}" "$image" "$@"
        ;;
    deploy)
        podman run --rm "${container_options[@]}" "${forge_options[@]}" \
            --network "container:$node" "$image" create src/DotToken.sol:DotToken \
            --rpc-url "$rpc_url" --unlocked --from "$deployer" --broadcast
        ;;
    cast)
        podman run --rm "${container_options[@]}" --network "container:$node" \
            --env "ETH_RPC_URL=$rpc_url" --entrypoint cast "$image" "$@"
        ;;
    *)
        echo "Usage: $0 {start|stop|status|deps|forge|deploy|cast}" >&2
        exit 2
        ;;
esac
