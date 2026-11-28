// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {ProtocolCodec} from "../src/ProtocolCodec.sol";

/// @dev Local test harness only, not an escrow or deployed application registry.
contract ProtocolHarness {
    function evidenceLeaf(bytes32 recordHash) external pure returns (bytes32) {
        return ProtocolCodec.evidenceLeaf(recordHash);
    }

    function termsLeaf(ProtocolCodec.Terms memory t) external pure returns (bytes32) {
        return ProtocolCodec.termsLeaf(t);
    }
}
