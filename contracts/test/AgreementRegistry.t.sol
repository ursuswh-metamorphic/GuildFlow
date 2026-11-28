// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {AgreementRegistry} from "../src/AgreementRegistry.sol";

interface VmRegistry {
    function addr(uint256 key) external pure returns (address);
    function sign(uint256 key, bytes32 digest) external pure returns (uint8, bytes32, bytes32);
    function warp(uint256 timestamp) external;
    function chainId(uint256 id) external;
    function etch(address target, bytes calldata code) external;
    function expectRevert() external;
    function expectRevert(bytes4 selector) external;
    function expectRevert(bytes calldata data) external;
}

contract AgreementRegistryTest {
    VmRegistry constant vm = VmRegistry(address(uint160(uint256(keccak256("hevm cheat code")))));
    uint256 constant N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141;
    AgreementRegistry registry;
    address client;
    address resolver;
    address[] members;
    uint256[] memberKeys;

    function setUp() public {
        registry = new AgreementRegistry();
        client = vm.addr(101);
        resolver = vm.addr(404);
        members = new address[](2);
        memberKeys = new uint256[](2);
        members[0] = vm.addr(202);
        members[1] = vm.addr(303);
        memberKeys[0] = 202;
        memberKeys[1] = 303;
        if (members[0] > members[1]) {
            (members[0], members[1]) = (members[1], members[0]);
            (memberKeys[0], memberKeys[1]) = (memberKeys[1], memberKeys[0]);
        }
    }

    function agreement() internal view returns (AgreementRegistry.Agreement memory) {
        return AgreementRegistry.Agreement(
            registry.deriveProjectId(client, bytes12(uint96(123))),
            1,
            bytes32(0),
            keccak256("manifest one"),
            keccak256("terms one"),
            keccak256(abi.encode(client, members, resolver)),
            block.timestamp + 1 days
        );
    }

    function signature(bytes32 digest, uint256 key) internal pure returns (bytes memory) {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, digest);
        return abi.encodePacked(r, s, v);
    }

    function signatures(AgreementRegistry.Agreement memory a)
        internal
        view
        returns (bytes[] memory s)
    {
        bytes32 digest = registry.agreementDigest(a);
        s = new bytes[](4);
        s[0] = signature(digest, 101);
        s[1] = signature(digest, memberKeys[0]);
        s[2] = signature(digest, memberKeys[1]);
        s[3] = signature(digest, 404);
    }

    function activate(AgreementRegistry.Agreement memory a) internal {
        registry.activate(a, client, members, resolver, signatures(a));
    }

    function testUnanimousActivationAndImmutableVersionHistory() public {
        AgreementRegistry.Agreement memory a = agreement();
        activate(a);
        require(registry.activeVersion(a.projectId) == 1);
        (address c, address[] memory m, address r) = registry.getParties(a.projectId);
        require(c == client && r == resolver && m.length == 2 && m[0] == members[0]);
        require(registry.isContributor(a.projectId, members[1]));
        require(!registry.isContributor(a.projectId, client));
        bytes32 original = a.manifestHash;
        a.prevHash = original;
        a.version = 2;
        a.manifestHash = keccak256("new manifest");
        activate(a);
        (bytes32 oldHash,) = registry.getVersion(a.projectId, 1);
        require(oldHash == original && registry.activeVersion(a.projectId) == 2);
    }

    function testRejectReplayAndSkippedVersion() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory signed = signatures(a);
        registry.activate(a, client, members, resolver, signed);
        vm.expectRevert(AgreementRegistry.InvalidVersion.selector);
        registry.activate(a, client, members, resolver, signed);
        a.version = 3;
        bytes[] memory skipped = signatures(a);
        vm.expectRevert(AgreementRegistry.InvalidVersion.selector);
        registry.activate(a, client, members, resolver, skipped);
    }

    function testPreviousHashIsManifestHashNotTypedDigest() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes32 wrong = registry.agreementDigest(a);
        activate(a);
        a.version = 2;
        a.prevHash = wrong;
        bytes[] memory s = signatures(a);
        vm.expectRevert(AgreementRegistry.InvalidPreviousHash.selector);
        registry.activate(a, client, members, resolver, s);
    }

    function testExpiryBoundary() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory signed = signatures(a);
        vm.warp(a.signDeadline);
        vm.expectRevert(AgreementRegistry.ExpiredSignature.selector);
        registry.activate(a, client, members, resolver, signed);
        vm.warp(a.signDeadline + 1);
        vm.expectRevert(AgreementRegistry.ExpiredSignature.selector);
        registry.activate(a, client, members, resolver, signed);
        vm.warp(a.signDeadline - 1);
        registry.activate(a, client, members, resolver, signed);
    }

    function testMissingResolverAndDuplicateSignature() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        bytes[] memory short = new bytes[](3);
        short[0] = s[0];
        short[1] = s[1];
        short[2] = s[2];
        vm.expectRevert(AgreementRegistry.InvalidSignatureCount.selector);
        registry.activate(a, client, members, resolver, short);
        s[3] = s[1];
        vm.expectRevert(abi.encodeWithSelector(AgreementRegistry.InvalidSigner.selector, resolver));
        registry.activate(a, client, members, resolver, s);
        require(registry.activeVersion(a.projectId) == 0);
        activate(a);
    }

    function testChangedCommitmentCannotUseOldSignatures() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        a.termsRoot = keccak256("tampered root");
        vm.expectRevert(abi.encodeWithSelector(AgreementRegistry.InvalidSigner.selector, client));
        registry.activate(a, client, members, resolver, s);
    }

    function testWrongRegistryDomain() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        AgreementRegistry other = new AgreementRegistry();
        vm.expectRevert(abi.encodeWithSelector(AgreementRegistry.InvalidSigner.selector, client));
        other.activate(a, client, members, resolver, s);
    }

    function testWrongChainDomain() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        vm.chainId(block.chainid + 1);
        vm.expectRevert(abi.encodeWithSelector(AgreementRegistry.InvalidSigner.selector, client));
        registry.activate(a, client, members, resolver, s);
    }

    function testWrongProjectReplay() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        a.projectId = registry.deriveProjectId(client, bytes12(uint96(456)));
        vm.expectRevert(abi.encodeWithSelector(AgreementRegistry.InvalidSigner.selector, client));
        registry.activate(a, client, members, resolver, s);
    }

    function testHighSAndMalformedSignature() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        (uint8 v, bytes32 r, bytes32 lowS) = vm.sign(101, registry.agreementDigest(a));
        s[0] = abi.encodePacked(r, bytes32(N - uint256(lowS)), uint8(v == 27 ? 28 : 27));
        vm.expectRevert();
        registry.activate(a, client, members, resolver, s);
        s[0] = hex"1234";
        vm.expectRevert();
        registry.activate(a, client, members, resolver, s);
    }

    function testDuplicateUnsortedAndZeroParties() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        address[] memory wrong = new address[](2);
        wrong[0] = members[1];
        wrong[1] = members[0];
        vm.expectRevert(AgreementRegistry.InvalidParties.selector);
        registry.activate(a, client, wrong, resolver, s);
        wrong[0] = members[0];
        wrong[1] = members[0];
        vm.expectRevert(AgreementRegistry.InvalidParties.selector);
        registry.activate(a, client, wrong, resolver, s);
        vm.expectRevert(AgreementRegistry.InvalidParties.selector);
        registry.activate(a, client, members, address(0), s);
    }

    function testPartySetCannotChangeAfterFirstActivation() public {
        AgreementRegistry.Agreement memory a = agreement();
        activate(a);
        a.version = 2;
        a.prevHash = a.manifestHash;
        address otherResolver = vm.addr(505);
        a.partiesHash = keccak256(abi.encode(client, members, otherResolver));
        bytes[] memory s = signatures(a);
        vm.expectRevert(AgreementRegistry.InvalidParties.selector);
        registry.activate(a, client, members, otherResolver, s);
    }

    function testAllContractWalletRolesAreRejected() public {
        AgreementRegistry.Agreement memory a = agreement();
        bytes[] memory s = signatures(a);
        vm.etch(client, hex"60006000f3");
        vm.expectRevert(
            abi.encodeWithSelector(AgreementRegistry.UnsupportedContractWallet.selector, client)
        );
        registry.activate(a, client, members, resolver, s);
        vm.etch(client, hex"");
        vm.etch(resolver, hex"60006000f3");
        vm.expectRevert(
            abi.encodeWithSelector(AgreementRegistry.UnsupportedContractWallet.selector, resolver)
        );
        registry.activate(a, client, members, resolver, s);
        vm.etch(resolver, hex"");
        vm.etch(members[0], hex"60006000f3");
        vm.expectRevert(
            abi.encodeWithSelector(AgreementRegistry.UnsupportedContractWallet.selector, members[0])
        );
        registry.activate(a, client, members, resolver, s);
    }

    function testAttackerCannotSquatAnotherClientsProjectId() public {
        AgreementRegistry.Agreement memory a = agreement();
        address attacker = vm.addr(777);
        address[] memory evil = new address[](2);
        uint256 k1 = 888;
        uint256 k2 = 999;
        if (vm.addr(k1) > vm.addr(k2)) (k1, k2) = (k2, k1);
        evil[0] = vm.addr(k1);
        evil[1] = vm.addr(k2);
        address evilResolver = vm.addr(1001);
        a.partiesHash = keccak256(abi.encode(attacker, evil, evilResolver));
        bytes32 digest = registry.agreementDigest(a);
        bytes[] memory s = new bytes[](4);
        s[0] = signature(digest, 777);
        s[1] = signature(digest, k1);
        s[2] = signature(digest, k2);
        s[3] = signature(digest, 1001);
        vm.expectRevert(AgreementRegistry.InvalidProjectNamespace.selector);
        registry.activate(a, attacker, evil, evilResolver, s);
        require(registry.activeVersion(a.projectId) == 0);
    }

    function testFuzzVersionLinkAndReplay(bytes12 nonce, bytes32 first, bytes32 second) public {
        if (first == 0 || second == 0 || first == second) return;
        AgreementRegistry.Agreement memory a = agreement();
        a.projectId = registry.deriveProjectId(client, nonce);
        a.manifestHash = first;
        bytes[] memory original = signatures(a);
        registry.activate(a, client, members, resolver, original);
        a.version = 2;
        a.prevHash = first;
        a.manifestHash = second;
        activate(a);
        (bytes32 h,) = registry.getVersion(a.projectId, 1);
        require(h == first && registry.activeVersion(a.projectId) == 2);
        a.version = 1;
        a.prevHash = 0;
        a.manifestHash = first;
        vm.expectRevert(AgreementRegistry.InvalidVersion.selector);
        registry.activate(a, client, members, resolver, original);
    }
}
