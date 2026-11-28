// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {ProtocolCodec} from "../src/ProtocolCodec.sol";
import {MerkleProof} from "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";

interface Vm {
    function readFile(string calldata path) external view returns (string memory);
    function parseJsonBytes32(string calldata json, string calldata key)
        external
        pure
        returns (bytes32);
    function parseJsonBytes32Array(string calldata json, string calldata key)
        external
        pure
        returns (bytes32[] memory);
}

contract ProtocolCodecTest {
    Vm constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));

    function testEvidenceGoldenAndOddTree() public view {
        string memory json = vm.readFile("../packages/shared/fixtures/hash-v1.json");
        bytes32 digest = vm.parseJsonBytes32(json, ".evidence[0].recordHash");
        bytes32 leaf = ProtocolCodec.evidenceLeaf(digest);
        require(leaf == vm.parseJsonBytes32(json, ".evidence[0].leaf"), "LEAF_MISMATCH");
        bytes32 root = vm.parseJsonBytes32(json, ".evidenceRoot");
        bytes32[] memory proof = vm.parseJsonBytes32Array(json, ".evidence[0].proof");
        require(MerkleProof.verify(proof, root, leaf), "PROOF_MISMATCH");
        require(!MerkleProof.verify(proof, root, bytes32(uint256(leaf) ^ 1)), "TAMPER_ACCEPTED");
    }

    function testTermsGolden() public view {
        string memory json = vm.readFile("../packages/shared/fixtures/hash-v1.json");
        address[] memory payees = new address[](3);
        payees[0] = address(0x11);
        payees[1] = address(0x22);
        payees[2] = address(0x33);
        uint256[] memory amounts = new uint256[](3);
        amounts[0] = 72_000_000;
        amounts[1] = 63_000_000;
        amounts[2] = 45_000_000;
        uint16[] memory fallbackBps = new uint16[](3);
        fallbackBps[0] = 5000;
        fallbackBps[1] = 5000;
        fallbackBps[2] = 5000;
        ProtocolCodec.Terms memory t = ProtocolCodec.Terms(
            bytes32(uint256(1)),
            1,
            bytes32(uint256(2)),
            address(0x44),
            180_000_000,
            1_800_000_000,
            120,
            60,
            180,
            payees,
            amounts,
            fallbackBps
        );
        require(
            ProtocolCodec.termsLeaf(t) == vm.parseJsonBytes32(json, ".termsLeaf"), "TERMS_MISMATCH"
        );
        t.version = 2;
        require(
            ProtocolCodec.termsLeaf(t) != vm.parseJsonBytes32(json, ".termsLeaf"), "VERSION_UNBOUND"
        );
    }

    function testSingleLeafGolden() public view {
        string memory json = vm.readFile("../packages/shared/fixtures/hash-v1.json");
        bytes32 digest = vm.parseJsonBytes32(json, ".evidence[0].recordHash");
        bytes32 root = vm.parseJsonBytes32(json, ".singleEvidenceRoot");
        require(MerkleProof.verify(new bytes32[](0), root, ProtocolCodec.evidenceLeaf(digest)));
    }

    function testFuzzWrongRecordCannotVerifyFrozenProof(bytes32 digest) public view {
        string memory json = vm.readFile("../packages/shared/fixtures/hash-v1.json");
        bytes32 original = vm.parseJsonBytes32(json, ".evidence[0].recordHash");
        if (digest == original) return;
        bytes32 root = vm.parseJsonBytes32(json, ".evidenceRoot");
        bytes32[] memory proof = vm.parseJsonBytes32Array(json, ".evidence[0].proof");
        require(
            !MerkleProof.verify(proof, root, ProtocolCodec.evidenceLeaf(digest)), "TAMPER_ACCEPTED"
        );
    }
}
