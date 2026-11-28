// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

/// @notice Commitment encoding from specs 05-07. No signature validation or financial authority.
library ProtocolCodec {
    struct Terms {
        bytes32 projectId;
        uint256 version;
        bytes32 milestoneId;
        address token;
        uint256 budget;
        uint64 submissionDeadline;
        uint32 reviewSeconds;
        uint32 challengeSeconds;
        uint32 resolutionSeconds;
        address[] payees;
        uint256[] amounts;
        uint16[] fallbackPayeeBps;
    }

    function evidenceLeaf(bytes32 recordHash) internal pure returns (bytes32) {
        return keccak256(bytes.concat(keccak256(abi.encode(recordHash))));
    }

    function termsLeaf(Terms memory t) internal pure returns (bytes32) {
        return keccak256(
            bytes.concat(
                keccak256(
                    abi.encode(
                        t.projectId,
                        t.version,
                        t.milestoneId,
                        t.token,
                        t.budget,
                        t.submissionDeadline,
                        t.reviewSeconds,
                        t.challengeSeconds,
                        t.resolutionSeconds,
                        t.payees,
                        t.amounts,
                        t.fallbackPayeeBps
                    )
                )
            )
        );
    }
}
