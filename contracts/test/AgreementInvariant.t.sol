// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;
import {AgreementRegistry} from "../src/AgreementRegistry.sol";

interface VmInvariant {
    function addr(uint256) external pure returns (address);
    function sign(uint256, bytes32) external pure returns (uint8, bytes32, bytes32);
}

contract AgreementHandler {
    VmInvariant constant vm = VmInvariant(address(uint160(uint256(keccak256("hevm cheat code")))));
    AgreementRegistry public registry;
    bytes32 public projectId;
    uint256 public successes;
    uint256 public unexpected;
    mapping(uint256 => bytes32) public expectedHash;
    address public client;
    address public resolver;
    address[] private contributors;
    uint256[] private keys;
    AgreementRegistry.Agreement private last;

    constructor(AgreementRegistry target) {
        registry = target;
        client = vm.addr(101);
        resolver = vm.addr(404);
        contributors = new address[](2);
        keys = new uint256[](2);
        keys[0] = 202;
        keys[1] = 303;
        if (vm.addr(keys[0]) > vm.addr(keys[1])) (keys[0], keys[1]) = (keys[1], keys[0]);
        contributors[0] = vm.addr(keys[0]);
        contributors[1] = vm.addr(keys[1]);
        projectId = target.deriveProjectId(client, bytes12(uint96(999)));
    }

    function next(bytes32 manifest) private view returns (AgreementRegistry.Agreement memory) {
        uint256 version = registry.activeVersion(projectId);
        (bytes32 previous,) = registry.getVersion(projectId, version);
        return AgreementRegistry.Agreement(
            projectId,
            version + 1,
            previous,
            manifest == 0 ? keccak256("nonzero synthetic manifest") : manifest,
            keccak256("signed terms root"),
            keccak256(abi.encode(client, contributors, resolver)),
            block.timestamp + 1 days
        );
    }

    function signed(AgreementRegistry.Agreement memory a) private view returns (bytes[] memory s) {
        bytes32 digest = registry.agreementDigest(a);
        s = new bytes[](4);
        s[0] = sign(101, digest);
        s[1] = sign(keys[0], digest);
        s[2] = sign(keys[1], digest);
        s[3] = sign(404, digest);
    }

    function sign(uint256 key, bytes32 digest) private pure returns (bytes memory) {
        (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, digest);
        return abi.encodePacked(r, s, v);
    }

    function validActivation(bytes32 manifest) external {
        AgreementRegistry.Agreement memory a = next(manifest);
        try registry.activate(a, client, contributors, resolver, signed(a)) {
            ++successes;
            expectedHash[a.version] = a.manifestHash;
            last = a;
        } catch {
            ++unexpected;
        }
    }

    function wrongSigner(bytes32 manifest, uint8 index) external {
        AgreementRegistry.Agreement memory a = next(manifest);
        bytes[] memory s = signed(a);
        s[index % 4] = sign(909, registry.agreementDigest(a));
        try registry.activate(a, client, contributors, resolver, s) {
            ++unexpected;
        } catch {
            return;
        }
    }

    function replayLast() external {
        if (successes == 0) return;
        AgreementRegistry.Agreement memory a = last;
        try registry.activate(a, client, contributors, resolver, signed(a)) {
            ++unexpected;
        } catch {
            return;
        }
    }
}

contract AgreementInvariantTest {
    AgreementRegistry registry;
    AgreementHandler handler;

    function setUp() public {
        registry = new AgreementRegistry();
        handler = new AgreementHandler(registry);
    }

    function targetContracts() public view returns (address[] memory targets) {
        targets = new address[](1);
        targets[0] = address(handler);
    }

    function invariantOnlyUnanimousNextVersionsActivate() public view {
        require(handler.unexpected() == 0, "UNEXPECTED_AUTHORIZATION_RESULT");
        require(registry.activeVersion(handler.projectId()) == handler.successes(), "VERSION_COUNT");
    }

    function invariantHistoryAndPartiesStayPinned() public view {
        uint256 count = handler.successes();
        for (uint256 version = 1; version <= count; ++version) {
            (bytes32 manifest, bytes32 root) = registry.getVersion(handler.projectId(), version);
            require(manifest == handler.expectedHash(version), "HISTORY_REWRITTEN");
            require(root == keccak256("signed terms root"), "TERMS_REWRITTEN");
        }
        if (count > 0) {
            (address client, address[] memory contributors, address resolver) =
                registry.getParties(handler.projectId());
            require(
                client == handler.client() && resolver == handler.resolver()
                    && contributors.length == 2
            );
            require(registry.isContributor(handler.projectId(), contributors[0]));
            require(!registry.isContributor(handler.projectId(), client));
        }
    }
}
