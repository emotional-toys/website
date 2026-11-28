// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {ERC721} from "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import {Base64} from "@openzeppelin/contracts/utils/Base64.sol";

/// @notice A single claimable collectible for the Supertoys prototype.
contract DotToken is ERC721 {
    uint256 public constant TOKEN_ID = 1;
    bool public claimed;

    error AlreadyClaimed();

    constructor() ERC721("Supertoys Dot", "DOT") {}

    function claim() external {
        if (claimed) revert AlreadyClaimed();
        claimed = true;
        _safeMint(msg.sender, TOKEN_ID);
    }

    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        _requireOwned(tokenId);
        return string.concat(
            "data:application/json;base64,",
            Base64.encode(
                bytes(
                    '{"name":"Dot","description":"Dot is a Supertoys companion study.",'
                    '"image":"https://emotional.toys/assets/dot.jpg"}'
                )
            )
        );
    }
}
