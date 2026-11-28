# Supertoys animal-token prototype

This project runs a private Ethereum development chain in rootless Podman. It includes a single ERC-721 collectible for Dot, with the existing Supertoys image and embedded metadata. The first account to call `claim()` receives token ID `1`.

## Tech stack

| Layer | Technology |
| --- | --- |
| Host | Raspberry Pi OS based on Debian 13, running on native Linux ARM64 |
| Container | Rootless Podman with the official Foundry 1.10.1 image pinned by digest |
| Development chain | Anvil with Ethereum JSON-RPC and persistent local chain state |
| Contract and tooling | Solidity 0.8.30, OpenZeppelin Contracts 5.4.0, Forge for builds and deployment, and Cast for calls and transactions |
| Remote access | An SSH port forward over Tailscale to the Pi's loopback interface |

## Run on the Pi

Run these commands as your regular user from this directory.

```bash
./dev.sh start
./dev.sh deps
./dev.sh forge build
./dev.sh deploy
```

Copy the `Deployed to` address. Redeploying creates a fresh contract on the same development chain.

```bash
contract=0xYOUR_DEPLOYED_CONTRACT_ADDRESS
claimant=0x70997970C51812dc3A010C7d01b50e0d17dc79C8

./dev.sh cast chain-id
./dev.sh cast send "$contract" 'claim()' --from "$claimant" --unlocked
./dev.sh cast call "$contract" 'ownerOf(uint256)(address)' 1
./dev.sh cast call "$contract" 'tokenURI(uint256)(string)' 1
```

The node uses chain ID `31337`. The container starts on demand, has a one-CPU quota and a 128-process limit, and publishes RPC only to `127.0.0.1:8545` on the Pi. The Pi currently boots with memory cgroups disabled, so there is no container memory cap. `./dev.sh stop` stops Anvil. Chain state is stored in the rootless Podman volume `emotional-toys-anvil` across stops and starts.

## Verified deployment

| Setting | Value |
| --- | --- |
| Container | `emotional-toys-anvil` |
| RPC on the Pi | `http://127.0.0.1:8545` |
| Chain ID | `31337` |
| Dot contract | `0x5FbDB2315678afecb367f032d93F642f64180aa3` |
| ERC-721 token ID | `1` |

The setup check verified a successful claim, ownership, metadata, rejection of a second claim, and contract persistence across a container restart. The test claim was rolled back, so this deployment started with Dot unclaimed. The address above belongs to the existing state volume. If you deploy a fresh copy or replace the volume, use the address printed by `./dev.sh deploy`.

## Connect from another machine

Open an SSH tunnel from a computer signed in to the same tailnet. Keep the command running while you use the client.

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8545:127.0.0.1:8545 your-user@your-pi-tailscale-ip
```

### Foundry Cast for read-only inspection

In a second terminal on that computer, use [Foundry Cast](https://www.getfoundry.sh/cast/index.html) to check whether Dot has been claimed. Once it has, the last two commands show its owner and metadata.

```bash
export ETH_RPC_URL=http://127.0.0.1:8545
contract=0x5FbDB2315678afecb367f032d93F642f64180aa3

cast chain-id
cast call "$contract" 'claimed()(bool)'
cast call "$contract" 'ownerOf(uint256)(address)' 1
cast call "$contract" 'tokenURI(uint256)(string)' 1
```

The ownership and metadata calls revert until someone claims Dot. Read-only calls require no wallet or test funds.

### MetaMask Extension for wallet display

Use a disposable MetaMask browser profile. Add a custom network with the name **Supertoys Dev**, RPC URL `http://127.0.0.1:8545`, chain ID `31337`, and currency symbol `ETH`. After your selected test account owns Dot, open **NFTs → Import NFT**, select the custom network, and enter the contract address and token ID `1`. Wallet display on this deployment has yet to be tested. [MetaMask custom networks](https://support.metamask.io/networks-and-sidechains/managing-networks/) · [Manual NFT import](https://support.metamask.io/nfts/nft-tokens-in-your-metamask-wallet/)

Anvil’s pre-funded accounts have public development keys. Use a disposable wallet profile and test funds. Keep the RPC private and use this prototype for local development.
