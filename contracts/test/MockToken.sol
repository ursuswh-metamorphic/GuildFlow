// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

/// @dev Synthetic token exclusively for local Anvil. Never represents official Aevum tUSD8.
contract MockToken is ERC20 {
    constructor() ERC20("GuildFlow local mock", "MOCK") {
        require(block.chainid == 31337 || block.chainid == 1337, "LOCAL_ONLY");
        _mint(msg.sender, 300_000_000);
    }

    function decimals() public pure override returns (uint8) {
        return 6;
    }
}
