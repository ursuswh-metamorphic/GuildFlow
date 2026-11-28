// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {ECDSA} from "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import {EIP712} from "@openzeppelin/contracts/utils/cryptography/EIP712.sol";

/// @notice Immutable unanimous agreement commitments. No token custody or settlement authority.
contract AgreementRegistry is EIP712 {
    struct Agreement {
        bytes32 projectId;
        uint256 version;
        bytes32 prevHash;
        bytes32 manifestHash;
        bytes32 termsRoot;
        bytes32 partiesHash;
        uint256 signDeadline;
    }

    struct Version {
        bytes32 manifestHash;
        bytes32 termsRoot;
    }

    struct Parties {
        address client;
        address[] contributors;
        address resolver;
        bytes32 hash;
    }

    bytes32 public constant AGREEMENT_TYPEHASH = keccak256(
        "Agreement(bytes32 projectId,uint256 version,bytes32 prevHash,bytes32 manifestHash,bytes32 termsRoot,bytes32 partiesHash,uint256 signDeadline)"
    );
    mapping(bytes32 => uint256) public activeVersion;
    mapping(bytes32 => mapping(uint256 => Version)) private versions;
    mapping(bytes32 => Parties) private parties;
    mapping(bytes32 => mapping(address => bool)) private contributorsByProject;

    error InvalidParties();
    error UnsupportedContractWallet(address account);
    error InvalidProjectNamespace();
    error InvalidCommitment();
    error InvalidVersion();
    error InvalidPreviousHash();
    error ExpiredSignature();
    error InvalidSignatureCount();
    error InvalidSigner(address expected);

    event AgreementActivated(
        bytes32 indexed projectId,
        uint256 indexed version,
        bytes32 manifestHash,
        bytes32 termsRoot,
        bytes32 partiesHash
    );

    constructor() EIP712("GuildFlow Agreement", "1") {}

    function deriveProjectId(address client, bytes12 nonce) public pure returns (bytes32) {
        return bytes32((uint256(uint160(client)) << 96) | uint96(nonce));
    }

    function agreementDigest(Agreement calldata a) public view returns (bytes32) {
        return _hashTypedDataV4(
            keccak256(
                abi.encode(
                    AGREEMENT_TYPEHASH,
                    a.projectId,
                    a.version,
                    a.prevHash,
                    a.manifestHash,
                    a.termsRoot,
                    a.partiesHash,
                    a.signDeadline
                )
            )
        );
    }

    function activate(
        Agreement calldata a,
        address client,
        address[] calldata contributors,
        address resolver,
        bytes[] calldata signatures
    ) external {
        if (
            client == address(0) || resolver == address(0) || client == resolver
                || contributors.length < 2 || contributors.length > 5
        ) revert InvalidParties();
        if (address(bytes20(a.projectId)) != client) revert InvalidProjectNamespace();
        if (block.timestamp >= a.signDeadline) revert ExpiredSignature();
        if (a.manifestHash == 0 || a.termsRoot == 0) revert InvalidCommitment();
        if (signatures.length != contributors.length + 2) revert InvalidSignatureCount();
        _requireEOA(client);
        _requireEOA(resolver);
        address prior;
        for (uint256 i; i < contributors.length; ++i) {
            address member = contributors[i];
            if (member <= prior || member == client || member == resolver) revert InvalidParties();
            _requireEOA(member);
            prior = member;
        }
        bytes32 partiesHash = keccak256(abi.encode(client, contributors, resolver));
        if (a.partiesHash != partiesHash) revert InvalidParties();
        uint256 previous = activeVersion[a.projectId];
        if (a.version != previous + 1) revert InvalidVersion();
        if (a.prevHash != versions[a.projectId][previous].manifestHash) {
            revert InvalidPreviousHash();
        }
        if (previous != 0 && parties[a.projectId].hash != partiesHash) revert InvalidParties();
        bytes32 digest = agreementDigest(a);
        _requireSigner(digest, signatures[0], client);
        for (uint256 i; i < contributors.length; ++i) {
            _requireSigner(digest, signatures[i + 1], contributors[i]);
        }
        _requireSigner(digest, signatures[signatures.length - 1], resolver);

        if (previous == 0) {
            parties[a.projectId] = Parties(client, contributors, resolver, partiesHash);
            for (uint256 i; i < contributors.length; ++i) {
                contributorsByProject[a.projectId][contributors[i]] = true;
            }
        }
        versions[a.projectId][a.version] = Version(a.manifestHash, a.termsRoot);
        activeVersion[a.projectId] = a.version;
        emit AgreementActivated(a.projectId, a.version, a.manifestHash, a.termsRoot, partiesHash);
    }

    function getVersion(bytes32 projectId, uint256 version)
        external
        view
        returns (bytes32 manifestHash, bytes32 termsRoot)
    {
        Version storage value = versions[projectId][version];
        return (value.manifestHash, value.termsRoot);
    }

    function getParties(bytes32 projectId)
        external
        view
        returns (address client, address[] memory contributors, address resolver)
    {
        Parties storage value = parties[projectId];
        return (value.client, value.contributors, value.resolver);
    }

    function isContributor(bytes32 projectId, address account) external view returns (bool) {
        return contributorsByProject[projectId][account];
    }

    function _requireEOA(address account) private view {
        if (account.code.length != 0) revert UnsupportedContractWallet(account);
    }

    function _requireSigner(bytes32 digest, bytes calldata signature, address expected)
        private
        pure
    {
        if (ECDSA.recover(digest, signature) != expected) revert InvalidSigner(expected);
    }
}
