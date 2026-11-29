// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {AgreementRegistry} from "./AgreementRegistry.sol";

/// @notice Scoped integrity commitments, not attestations of authorship or quality.
contract EvidenceRegistry {
    AgreementRegistry public immutable agreementRegistry;
    address public immutable anchorOperator;

    struct Anchor {
        bool recorded;
        address submitter;
        uint256 timestamp;
    }
    mapping(bytes32 => Anchor) private anchors;

    error InvalidConfiguration();
    error InvalidScope();
    error Unauthorized();
    event EvidenceAnchored(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed contributor,
        bytes32 root,
        address submitter
    );

    constructor(AgreementRegistry registry, address operator) {
        if (address(registry).code.length == 0) revert InvalidConfiguration();
        agreementRegistry = registry;
        anchorOperator = operator; // Zero disables the optional operator, never self-anchoring.
    }

    function anchor(bytes32 projectId, bytes32 milestoneId, address contributor, bytes32 root)
        external
    {
        if (
            milestoneId == 0 || root == 0 || agreementRegistry.activeVersion(projectId) == 0
                || !agreementRegistry.isContributor(projectId, contributor)
        ) revert InvalidScope();
        if (msg.sender != contributor && msg.sender != anchorOperator) revert Unauthorized();
        bytes32 key = keccak256(abi.encode(projectId, milestoneId, contributor, root));
        if (anchors[key].recorded) return;
        anchors[key] = Anchor(true, msg.sender, block.timestamp);
        emit EvidenceAnchored(projectId, milestoneId, contributor, root, msg.sender);
    }

    function isAnchored(bytes32 projectId, bytes32 milestoneId, address contributor, bytes32 root)
        public
        view
        returns (bool)
    {
        return anchors[keccak256(abi.encode(projectId, milestoneId, contributor, root))].recorded;
    }

    function getAnchor(bytes32 projectId, bytes32 milestoneId, address contributor, bytes32 root)
        external
        view
        returns (Anchor memory)
    {
        return anchors[keccak256(abi.encode(projectId, milestoneId, contributor, root))];
    }
}
