// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

/// @dev Local commitment target only. No funding/settlement interface, no payable function.
contract LocalEscrowPlaceholder {
    constructor() {
        require(block.chainid == 31337, "LOCAL_ONLY");
    }
}
