// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;
import {AgreementRegistry} from "../src/AgreementRegistry.sol";

interface VmGolden {
    function readFile(string calldata) external view returns (string memory);
    function parseJsonBytes32(string calldata, string calldata) external pure returns (bytes32);
    function parseJsonAddress(string calldata, string calldata) external pure returns (address);
    function parseJsonAddressArray(string calldata, string calldata)
        external
        pure
        returns (address[] memory);
    function parseJsonBytes(string calldata, string calldata) external pure returns (bytes memory);
    function toString(uint256) external pure returns (string memory);
    function etch(address, bytes calldata) external;
    function chainId(uint256) external;
    function warp(uint256) external;
}

contract AgreementGoldenTest {
    VmGolden constant vm = VmGolden(address(uint160(uint256(keccak256("hevm cheat code")))));

    function testSharedViemPythonSolidityDigestAndAllFiveSignatures() public {
        string memory json = vm.readFile("../packages/shared/fixtures/agreement-v1.json");
        AgreementRegistry implementation = new AgreementRegistry();
        address target = vm.parseJsonAddress(json, ".manifest.registry");
        vm.etch(target, address(implementation).code);
        vm.chainId(31337);
        vm.warp(1_796_000_000);
        AgreementRegistry registry = AgreementRegistry(target);
        AgreementRegistry.Agreement memory a = AgreementRegistry.Agreement(
            vm.parseJsonBytes32(json, ".manifest.projectId"),
            1,
            bytes32(0),
            vm.parseJsonBytes32(json, ".manifestHash"),
            vm.parseJsonBytes32(json, ".termsRoot"),
            vm.parseJsonBytes32(json, ".partiesHash"),
            1_800_000_000
        );
        require(
            registry.agreementDigest(a) == vm.parseJsonBytes32(json, ".typedDigest"),
            "DIGEST_MISMATCH"
        );
        address client = vm.parseJsonAddress(json, ".manifest.client");
        address resolver = vm.parseJsonAddress(json, ".manifest.resolver");
        address[] memory contributors = vm.parseJsonAddressArray(json, ".manifest.contributors");
        bytes[] memory signatures = new bytes[](contributors.length + 2);
        for (uint256 i; i < signatures.length; ++i) {
            signatures[i] =
                vm.parseJsonBytes(json, string.concat(".orderedSignatures[", vm.toString(i), "]"));
        }
        registry.activate(a, client, contributors, resolver, signatures);
        require(registry.activeVersion(a.projectId) == 1);
    }
}
